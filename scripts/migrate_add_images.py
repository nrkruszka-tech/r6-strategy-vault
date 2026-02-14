#!/usr/bin/env python3
import argparse
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "db" / "r6_strats.sqlite3"


def main() -> None:
    parser = argparse.ArgumentParser(description="Add map/site image tables to existing DB")
    parser.add_argument("--db", default=str(DB_PATH), help="Path to SQLite DB")
    args = parser.parse_args()

    db_path = Path(args.db)
    if not db_path.exists():
        raise SystemExit(f"Database not found: {db_path}")

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS map_floor_images (
              id INTEGER PRIMARY KEY,
              map_id INTEGER NOT NULL REFERENCES maps(id) ON DELETE CASCADE,
              floor TEXT NOT NULL,
              label TEXT,
              image_url TEXT,
              image_path TEXT,
              source_url TEXT,
              UNIQUE(map_id, floor, image_url, image_path)
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS site_images (
              id INTEGER PRIMARY KEY,
              site_id INTEGER NOT NULL REFERENCES sites(id) ON DELETE CASCADE,
              label TEXT,
              image_url TEXT,
              image_path TEXT,
              source_url TEXT,
              UNIQUE(site_id, image_url, image_path)
            )
            """
        )

        conn.execute("CREATE INDEX IF NOT EXISTS idx_map_floor_images_map_floor ON map_floor_images(map_id, floor)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_site_images_site ON site_images(site_id)")
        conn.commit()

    print(f"Image migration complete: {db_path}")


if __name__ == "__main__":
    main()
