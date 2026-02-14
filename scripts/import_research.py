#!/usr/bin/env python3
import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "db" / "r6_strats.sqlite3"
DEFAULT_JSON = ROOT / "data" / "phase2_research.json"


def get_or_create_map(conn, name):
    row = conn.execute("SELECT id FROM maps WHERE name = ?", (name,)).fetchone()
    if row:
        return row[0]
    conn.execute("INSERT INTO maps(name, active_pool) VALUES (?, 1)", (name,))
    return conn.execute("SELECT id FROM maps WHERE name = ?", (name,)).fetchone()[0]


def get_or_create_site(conn, map_id, name, floor):
    row = conn.execute("SELECT id FROM sites WHERE map_id = ? AND name = ?", (map_id, name)).fetchone()
    if row:
        if floor:
            conn.execute("UPDATE sites SET floor = COALESCE(floor, ?) WHERE id = ?", (floor, row[0]))
        return row[0]
    conn.execute("INSERT INTO sites(map_id, name, floor) VALUES (?, ?, ?)", (map_id, name, floor))
    return conn.execute("SELECT id FROM sites WHERE map_id = ? AND name = ?", (map_id, name)).fetchone()[0]


def get_or_create_operator(conn, name, side):
    conn.execute(
        "INSERT INTO operators(name, side) VALUES (?, ?) ON CONFLICT(name) DO UPDATE SET side = excluded.side",
        (name, side),
    )
    return conn.execute("SELECT id FROM operators WHERE name = ?", (name,)).fetchone()[0]


def get_or_create_tag(conn, name):
    conn.execute("INSERT INTO tags(name) VALUES (?) ON CONFLICT(name) DO NOTHING", (name,))
    return conn.execute("SELECT id FROM tags WHERE name = ?", (name,)).fetchone()[0]


def import_file(db_path: Path, json_path: Path):
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    now = datetime.now(timezone.utc).isoformat()
    today = datetime.now(timezone.utc).date().isoformat()

    inserted = 0
    skipped = 0

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")

        for item in payload.get("strategies", []):
            exists = conn.execute(
                "SELECT id FROM strategies WHERE title = ?",
                (item["title"],),
            ).fetchone()
            if exists:
                skipped += 1
                continue

            map_id = get_or_create_map(conn, item["map"])
            site_id = get_or_create_site(conn, map_id, item.get("site"), item.get("floor")) if item.get("site") else None

            cur = conn.execute(
                """
                INSERT INTO strategies(
                  title, map_id, site_id, side, objective, setup, execution, adaptation, patch_version,
                  confidence_score, last_verified_date, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["title"],
                    map_id,
                    site_id,
                    item["side"],
                    item["objective"],
                    item["setup"],
                    item["execution"],
                    item.get("adaptation"),
                    item.get("patch_version"),
                    item.get("confidence_score", 0.72 if any(int(s.get("verified", 0)) == 1 for s in item.get("sources", [])) else None),
                    item.get("last_verified_date", today if any(int(s.get("verified", 0)) == 1 for s in item.get("sources", [])) else None),
                    now,
                    now,
                ),
            )
            strategy_id = cur.lastrowid

            for op_name in item.get("operators", []):
                op_id = get_or_create_operator(conn, op_name, item["side"])
                conn.execute(
                    "INSERT OR IGNORE INTO strategy_operators(strategy_id, operator_id) VALUES (?, ?)",
                    (strategy_id, op_id),
                )

            for tag_name in item.get("tags", []):
                tag_id = get_or_create_tag(conn, tag_name)
                conn.execute(
                    "INSERT OR IGNORE INTO strategy_tags(strategy_id, tag_id) VALUES (?, ?)",
                    (strategy_id, tag_id),
                )

            for src in item.get("sources", []):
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
                        int(src.get("verified", 0)),
                    ),
                )

            inserted += 1

        conn.commit()

    return inserted, skipped


def main():
    parser = argparse.ArgumentParser(description="Import phase2 research entries into SQLite DB")
    parser.add_argument("--db", default=str(DB_PATH), help="Path to SQLite database")
    parser.add_argument("--input", default=str(DEFAULT_JSON), help="Path to research JSON")
    args = parser.parse_args()

    inserted, skipped = import_file(Path(args.db), Path(args.input))
    print(f"Imported: {inserted}, skipped(existing): {skipped}")


if __name__ == "__main__":
    main()
