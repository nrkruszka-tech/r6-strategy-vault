#!/usr/bin/env python3
import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "db" / "r6_strats.sqlite3"
PACK_PATH = ROOT / "data" / "champion_ranked_pack.json"


def get_or_create_map(conn, name):
    row = conn.execute("SELECT id FROM maps WHERE name = ?", (name,)).fetchone()
    if row:
        return row[0]
    conn.execute("INSERT INTO maps(name, active_pool) VALUES (?, 1)", (name,))
    return conn.execute("SELECT id FROM maps WHERE name = ?", (name,)).fetchone()[0]


def get_or_create_site(conn, map_id, name):
    row = conn.execute("SELECT id FROM sites WHERE map_id = ? AND name = ?", (map_id, name)).fetchone()
    if row:
        return row[0]
    conn.execute("INSERT INTO sites(map_id, name, floor) VALUES (?, ?, NULL)", (map_id, name))
    return conn.execute("SELECT id FROM sites WHERE map_id = ? AND name = ?", (map_id, name)).fetchone()[0]


def upsert_operator(conn, name, side):
    conn.execute(
        "INSERT INTO operators(name, side) VALUES (?, ?) ON CONFLICT(name) DO UPDATE SET side = excluded.side",
        (name, side),
    )
    return conn.execute("SELECT id FROM operators WHERE name = ?", (name,)).fetchone()[0]


def upsert_tag(conn, name):
    conn.execute("INSERT INTO tags(name) VALUES (?) ON CONFLICT(name) DO NOTHING", (name,))
    return conn.execute("SELECT id FROM tags WHERE name = ?", (name,)).fetchone()[0]


def import_pack(db_path: Path, pack_path: Path):
    payload = json.loads(pack_path.read_text(encoding="utf-8"))
    now = datetime.now(timezone.utc).isoformat()
    today = datetime.now(timezone.utc).date().isoformat()

    inserted = 0
    skipped = 0

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")

        for s in payload.get("strategies", []):
            exists = conn.execute("SELECT id FROM strategies WHERE title = ?", (s["title"],)).fetchone()
            if exists:
                skipped += 1
                continue

            map_id = get_or_create_map(conn, s["map"])
            site_id = get_or_create_site(conn, map_id, s["site"])

            cur = conn.execute(
                """
                INSERT INTO strategies(
                  title, map_id, site_id, side, objective, setup, execution, adaptation, patch_version,
                  confidence_score, last_verified_date, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    s["title"],
                    map_id,
                    site_id,
                    s["side"],
                    s["objective"],
                    s["setup"],
                    s["execution"],
                    s.get("adaptation"),
                    s.get("patch_version"),
                    s.get("confidence_score", 0.7),
                    s.get("last_verified_date", today),
                    now,
                    now,
                ),
            )
            strategy_id = cur.lastrowid

            op_id_by_name = {}
            for op_name in s.get("operators", []):
                op_id = upsert_operator(conn, op_name, s["side"])
                op_id_by_name[op_name] = op_id
                conn.execute(
                    "INSERT OR IGNORE INTO strategy_operators(strategy_id, operator_id) VALUES (?, ?)",
                    (strategy_id, op_id),
                )

            for plan in s.get("operator_plans", []):
                op_name = plan.get("operator")
                if not op_name:
                    continue
                op_id = op_id_by_name.get(op_name)
                if not op_id:
                    op_id = upsert_operator(conn, op_name, s["side"])
                    conn.execute(
                        "INSERT OR IGNORE INTO strategy_operators(strategy_id, operator_id) VALUES (?, ?)",
                        (strategy_id, op_id),
                    )
                conn.execute(
                    """
                    INSERT INTO strategy_operator_plans(strategy_id, operator_id, position, responsibility)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(strategy_id, operator_id) DO UPDATE SET
                      position = excluded.position,
                      responsibility = excluded.responsibility
                    """,
                    (
                        strategy_id,
                        op_id,
                        plan.get("position", "Unspecified"),
                        plan.get("responsibility", "Unspecified"),
                    ),
                )

            for tag_name in s.get("tags", []):
                tag_id = upsert_tag(conn, tag_name)
                conn.execute(
                    "INSERT OR IGNORE INTO strategy_tags(strategy_id, tag_id) VALUES (?, ?)",
                    (strategy_id, tag_id),
                )

            for src in s.get("sources", []):
                conn.execute(
                    """
                    INSERT INTO strategy_sources(strategy_id, source_type, title, url, published_at, verified)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        strategy_id,
                        src.get("source_type", "notes"),
                        src["title"],
                        src["url"],
                        src.get("published_at"),
                        int(src.get("verified", 1)),
                    ),
                )

            inserted += 1

        conn.commit()

    return inserted, skipped


def main():
    parser = argparse.ArgumentParser(description="Import champion ranked pack")
    parser.add_argument("--db", default=str(DB_PATH), help="Path to SQLite DB")
    parser.add_argument("--input", default=str(PACK_PATH), help="Path to champion pack JSON")
    args = parser.parse_args()

    inserted, skipped = import_pack(Path(args.db), Path(args.input))
    print(f"Champion strategies imported: {inserted}, skipped(existing): {skipped}")


if __name__ == "__main__":
    main()
