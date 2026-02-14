#!/usr/bin/env python3
import argparse
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "db" / "schema.sql"
SEED_PATH = ROOT / "data" / "seed.json"
DEFAULT_DB_PATH = ROOT / "db" / "r6_strats.sqlite3"


def load_schema(conn: sqlite3.Connection) -> None:
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema)


def upsert_map(conn: sqlite3.Connection, name: str, active_pool: int) -> int:
    conn.execute(
        "INSERT INTO maps(name, active_pool) VALUES (?, ?) ON CONFLICT(name) DO UPDATE SET active_pool=excluded.active_pool",
        (name, active_pool),
    )
    return conn.execute("SELECT id FROM maps WHERE name = ?", (name,)).fetchone()[0]


def upsert_site(conn: sqlite3.Connection, map_id: int, name: str, floor: str) -> int:
    conn.execute(
        "INSERT INTO sites(map_id, name, floor) VALUES (?, ?, ?) ON CONFLICT(map_id, name) DO UPDATE SET floor=excluded.floor",
        (map_id, name, floor),
    )
    return conn.execute("SELECT id FROM sites WHERE map_id = ? AND name = ?", (map_id, name)).fetchone()[0]


def upsert_team(conn: sqlite3.Connection, name: str, region: str) -> int:
    conn.execute(
        "INSERT INTO teams(name, region) VALUES (?, ?) ON CONFLICT(name) DO UPDATE SET region=excluded.region",
        (name, region),
    )
    return conn.execute("SELECT id FROM teams WHERE name = ?", (name,)).fetchone()[0]


def upsert_operator(conn: sqlite3.Connection, name: str, side: str) -> int:
    conn.execute(
        "INSERT INTO operators(name, side) VALUES (?, ?) ON CONFLICT(name) DO UPDATE SET side=excluded.side",
        (name, side),
    )
    return conn.execute("SELECT id FROM operators WHERE name = ?", (name,)).fetchone()[0]


def upsert_tag(conn: sqlite3.Connection, name: str) -> int:
    conn.execute("INSERT INTO tags(name) VALUES (?) ON CONFLICT(name) DO NOTHING", (name,))
    return conn.execute("SELECT id FROM tags WHERE name = ?", (name,)).fetchone()[0]


def seed(conn: sqlite3.Connection, seed_path: Path) -> None:
    payload = json.loads(seed_path.read_text(encoding="utf-8"))

    map_ids = {}
    site_ids = {}
    team_ids = {}
    operator_ids = {}

    for item in payload.get("maps", []):
        map_ids[item["name"]] = upsert_map(conn, item["name"], int(item.get("active_pool", 1)))

    for item in payload.get("sites", []):
        map_id = map_ids[item["map"]]
        key = (item["map"], item["name"])
        site_ids[key] = upsert_site(conn, map_id, item["name"], item.get("floor"))

    for item in payload.get("teams", []):
        team_ids[item["name"]] = upsert_team(conn, item["name"], item.get("region"))

    for item in payload.get("operators", []):
        operator_ids[item["name"]] = upsert_operator(conn, item["name"], item["side"])

    for entry in payload.get("strategies", []):
        map_id = map_ids[entry["map"]]
        site_id = site_ids.get((entry["map"], entry.get("site")))

        cur = conn.execute(
            """
            INSERT INTO strategies(
              title, map_id, site_id, side, objective, setup, execution, adaptation, patch_version, confidence_score, last_verified_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry["title"],
                map_id,
                site_id,
                entry["side"],
                entry["objective"],
                entry["setup"],
                entry["execution"],
                entry.get("adaptation"),
                entry.get("patch_version"),
                entry.get("confidence_score"),
                entry.get("last_verified_date"),
            ),
        )
        strategy_id = cur.lastrowid

        for op_name in entry.get("operators", []):
            op_id = operator_ids[op_name]
            conn.execute(
                "INSERT OR IGNORE INTO strategy_operators(strategy_id, operator_id) VALUES (?, ?)",
                (strategy_id, op_id),
            )

        for team in entry.get("teams", []):
            team_id = team_ids[team["name"]]
            conn.execute(
                """
                INSERT OR IGNORE INTO strategy_teams(strategy_id, team_id, event_name, event_date, round_context)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    strategy_id,
                    team_id,
                    team.get("event_name"),
                    team.get("event_date"),
                    team.get("round_context"),
                ),
            )

        for src in entry.get("sources", []):
            conn.execute(
                """
                INSERT INTO strategy_sources(strategy_id, source_type, title, url, published_at, verified)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    strategy_id,
                    src["source_type"],
                    src["title"],
                    src["url"],
                    src.get("published_at"),
                    int(src.get("verified", 0)),
                ),
            )

        for tag_name in entry.get("tags", []):
            tag_id = upsert_tag(conn, tag_name)
            conn.execute(
                "INSERT OR IGNORE INTO strategy_tags(strategy_id, tag_id) VALUES (?, ?)",
                (strategy_id, tag_id),
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize and optionally seed the R6 strategy database.")
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help="Path to sqlite database file")
    parser.add_argument("--seed", default=str(SEED_PATH), help="Path to seed json file")
    parser.add_argument("--no-seed", action="store_true", help="Create schema only")
    parser.add_argument("--reset", action="store_true", help="Delete existing database before init")
    args = parser.parse_args()

    db_path = Path(args.db)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    if args.reset and db_path.exists():
        db_path.unlink()

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        load_schema(conn)
        if not args.no_seed:
            seed(conn, Path(args.seed))
        conn.commit()

    print(f"Database ready: {db_path}")


if __name__ == "__main__":
    main()
