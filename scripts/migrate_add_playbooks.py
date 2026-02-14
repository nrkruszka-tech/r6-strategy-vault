#!/usr/bin/env python3
import argparse
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "db" / "r6_strats.sqlite3"


def main() -> None:
    parser = argparse.ArgumentParser(description="Add operator playbook table")
    parser.add_argument("--db", default=str(DB_PATH), help="Path to SQLite DB")
    args = parser.parse_args()

    db_path = Path(args.db)
    if not db_path.exists():
        raise SystemExit(f"Database not found: {db_path}")

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS strategy_operator_plans (
              strategy_id INTEGER NOT NULL REFERENCES strategies(id) ON DELETE CASCADE,
              operator_id INTEGER NOT NULL REFERENCES operators(id),
              position TEXT NOT NULL,
              responsibility TEXT NOT NULL,
              PRIMARY KEY(strategy_id, operator_id)
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_strategy_operator_plans_strategy ON strategy_operator_plans(strategy_id)"
        )
        conn.commit()

    print(f"Playbook migration complete: {db_path}")


if __name__ == "__main__":
    main()
