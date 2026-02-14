#!/usr/bin/env python3
import argparse
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "db" / "r6_strats.sqlite3"

CLUBHOUSE = {
    "map_floor": {
        "B": "https://staticctf.ubisoft.com/J3yJr34U2pZ2Ieem48Dwy9uqj5PNUQTn/5wjkFj9CCBl7BmPCkpbFm3/d72ae1b4c34a287b9e8bf043dedbe5c7/r6-maps-clubhouse-blueprint-1-thumb.jpg",
        "1F": "https://staticctf.ubisoft.com/J3yJr34U2pZ2Ieem48Dwy9uqj5PNUQTn/18jFWvXALfvb6aVn8yG27D/b373374b942af72998bb835876842a5b/r6-maps-clubhouse-blueprint-2-thumb.jpg",
        "2F": "https://staticctf.ubisoft.com/J3yJr34U2pZ2Ieem48Dwy9uqj5PNUQTn/3kMI0lnE1zpBc9dBqVJPPl/477b3014125648170ef2884fb393660f/r6-maps-clubhouse-blueprint-3-thumb.jpg",
    },
    "site_floor": {
        "CCTV / Cash Room": "2F",
        "Church / Arsenal": "B",
        "Gym / Bedroom": "2F",
        "Bar / Stock Room": "1F",
    },
    "source": "https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/clubhouse",
}

BANK = {
    "map_floor": {
        "B": "https://staticctf.ubisoft.com/J3yJr34U2pZ2Ieem48Dwy9uqj5PNUQTn/4ETzagiRWELkPYbBvuFuTn/140997d88e9841f22fcf837ec30629d2/r6-maps-bank-blueprint-3-thumb.jpg",
        "1F": "https://staticctf.ubisoft.com/J3yJr34U2pZ2Ieem48Dwy9uqj5PNUQTn/346qMOrZ6SIZoLZqvnUsCc/13352717fce8fee61b749093bd37c052/r6-maps-bank-blueprint-1-thumb.jpg",
        "2F": "https://staticctf.ubisoft.com/J3yJr34U2pZ2Ieem48Dwy9uqj5PNUQTn/2uY3a5l4xjmbDQrrtdMNiJ/059ec535d12012610d4fdd014e6eccab/r6-maps-bank-blueprint-2-thumb.jpg",
    },
    "site_floor": {
        "Lockers / CCTV": "B",
        "CEO Office / Executive Lounge": "2F",
        "Open Area / Kitchen": "1F",
        "Archives / Tellers": "1F",
    },
    "source": "https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/bank",
}


def apply_map(conn: sqlite3.Connection, map_name: str, cfg: dict) -> None:
    row = conn.execute("SELECT id FROM maps WHERE name = ?", (map_name,)).fetchone()
    if not row:
        return
    map_id = row[0]

    conn.execute("DELETE FROM map_floor_images WHERE map_id = ?", (map_id,))

    for floor, url in cfg["map_floor"].items():
        conn.execute(
            """
            INSERT INTO map_floor_images(map_id, floor, label, image_url, image_path, source_url)
            VALUES (?, ?, ?, ?, NULL, ?)
            """,
            (map_id, floor, f"{map_name} {floor} Top-Down", url, cfg["source"]),
        )

    for site_name, floor in cfg["site_floor"].items():
        srow = conn.execute(
            "SELECT id FROM sites WHERE map_id = ? AND name = ?",
            (map_id, site_name),
        ).fetchone()
        if not srow:
            continue
        site_id = srow[0]
        conn.execute("DELETE FROM site_images WHERE site_id = ?", (site_id,))
        conn.execute(
            """
            INSERT INTO site_images(site_id, label, image_url, image_path, source_url)
            VALUES (?, ?, ?, NULL, ?)
            """,
            (site_id, f"{map_name} {site_name} Top-Down", cfg["map_floor"][floor], cfg["source"]),
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Replace Clubhouse/Bank images with top-down blueprint views")
    parser.add_argument("--db", default=str(DB_PATH), help="Path to SQLite DB")
    args = parser.parse_args()

    db_path = Path(args.db)
    if not db_path.exists():
        raise SystemExit(f"Database not found: {db_path}")

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        apply_map(conn, "Clubhouse", CLUBHOUSE)
        apply_map(conn, "Bank", BANK)
        conn.commit()

    print(f"Top-down image update complete: {db_path}")


if __name__ == "__main__":
    main()
