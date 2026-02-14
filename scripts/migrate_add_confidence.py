#!/usr/bin/env python3
import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "db" / "r6_strats.sqlite3"


def has_column(conn: sqlite3.Connection, table: str, column: str) -> bool:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return any(r[1] == column for r in rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Add confidence and verification fields to strategies table")
    parser.add_argument("--db", default=str(DB_PATH), help="Path to SQLite DB")
    args = parser.parse_args()

    db_path = Path(args.db)
    if not db_path.exists():
        raise SystemExit(f"Database not found: {db_path}")

    with sqlite3.connect(db_path) as conn:
        if not has_column(conn, "strategies", "confidence_score"):
            conn.execute("ALTER TABLE strategies ADD COLUMN confidence_score REAL CHECK (confidence_score >= 0 AND confidence_score <= 1)")
        if not has_column(conn, "strategies", "last_verified_date"):
            conn.execute("ALTER TABLE strategies ADD COLUMN last_verified_date TEXT")

        conn.execute("CREATE INDEX IF NOT EXISTS idx_strategies_confidence ON strategies(confidence_score)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_strategies_verified_date ON strategies(last_verified_date)")

        today = datetime.now(timezone.utc).date().isoformat()
        conn.execute(
            """
            UPDATE strategies
            SET confidence_score = COALESCE(confidence_score, 0.72),
                last_verified_date = COALESCE(last_verified_date, ?)
            WHERE EXISTS (
              SELECT 1
              FROM strategy_sources ss
              WHERE ss.strategy_id = strategies.id
                AND ss.verified = 1
            )
            """,
            (today,),
        )

        conn.commit()

    print(f"Migration complete: {db_path}")


if __name__ == "__main__":
    main()
