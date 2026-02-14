#!/usr/bin/env python3
import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "db" / "r6_strats.sqlite3"
PACK_PATH = ROOT / "data" / "phase3_auto_pack.json"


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
    map_floor_images_added = 0
    site_images_added = 0

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")

        map_ids = {}
        site_ids = {}

        for m in payload.get("maps", []):
            map_id = get_or_create_map(conn, m["name"])
            map_ids[m["name"]] = map_id

            for fi in m.get("floor_images", []):
                cur = conn.execute(
                    """
                    INSERT OR IGNORE INTO map_floor_images(map_id, floor, label, image_url, image_path, source_url)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        map_id,
                        fi.get("floor"),
                        fi.get("label"),
                        fi.get("image_url"),
                        fi.get("image_path"),
                        fi.get("source_url"),
                    ),
                )
                map_floor_images_added += int(cur.rowcount > 0)

            for site in m.get("sites", []):
                site_id = get_or_create_site(conn, map_id, site["name"], site.get("floor"))
                site_ids[(m["name"], site["name"])] = site_id

                site_image = site.get("site_image")
                if site_image:
                    cur = conn.execute(
                        """
                        INSERT OR IGNORE INTO site_images(site_id, label, image_url, image_path, source_url)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            site_id,
                            site_image.get("label"),
                            site_image.get("image_url"),
                            site_image.get("image_path"),
                            site_image.get("source_url"),
                        ),
                    )
                    site_images_added += int(cur.rowcount > 0)

        for s in payload.get("strategies", []):
            exists = conn.execute("SELECT id FROM strategies WHERE title = ?", (s["title"],)).fetchone()
            if exists:
                skipped += 1
                continue

            map_id = map_ids.get(s["map"]) or get_or_create_map(conn, s["map"])
            site_id = site_ids.get((s["map"], s["site"])) or get_or_create_site(conn, map_id, s["site"], None)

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

            for op_name in s.get("operators", []):
                op_id = upsert_operator(conn, op_name, s["side"])
                conn.execute(
                    "INSERT OR IGNORE INTO strategy_operators(strategy_id, operator_id) VALUES (?, ?)",
                    (strategy_id, op_id),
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

    return inserted, skipped, map_floor_images_added, site_images_added


def main():
    parser = argparse.ArgumentParser(description="Import Phase 3 auto pack")
    parser.add_argument("--db", default=str(DB_PATH), help="Path to SQLite database")
    parser.add_argument("--input", default=str(PACK_PATH), help="Path to pack JSON")
    args = parser.parse_args()

    inserted, skipped, map_img, site_img = import_pack(Path(args.db), Path(args.input))
    print(f"Imported strategies: {inserted}, skipped(existing): {skipped}")
    print(f"Map floor images added: {map_img}, site images added: {site_img}")


if __name__ == "__main__":
    main()
