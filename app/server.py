#!/usr/bin/env python3
import json
import sqlite3
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
STATIC_DIR = ROOT / "app" / "static"
DB_PATH = ROOT / "db" / "r6_strats.sqlite3"


class AppHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def _conn(self):
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _send_json(self, payload, status=HTTPStatus.OK):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    @staticmethod
    def _resolve_image_href(image_url, image_path):
        if image_url:
            return image_url
        if image_path:
            return image_path
        return None

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/maps":
            return self.get_maps()
        if parsed.path == "/api/strategies":
            return self.get_strategies(parse_qs(parsed.query))
        if parsed.path == "/api/meta":
            return self.get_meta()
        if parsed.path.startswith("/api/"):
            return self._send_json({"error": "not found"}, status=HTTPStatus.NOT_FOUND)
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/strategies":
            return self.post_strategy()
        if parsed.path == "/api/strategy-notes":
            return self.post_strategy_note()
        self._send_json({"error": "not found"}, status=HTTPStatus.NOT_FOUND)

    def get_maps(self):
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT id, name, active_pool FROM maps ORDER BY name"
            ).fetchall()
        self._send_json([dict(r) for r in rows])

    def get_meta(self):
        with self._conn() as conn:
            sites = conn.execute(
                """
                SELECT s.id, s.name, s.floor, m.name AS map
                FROM sites s
                JOIN maps m ON m.id = s.map_id
                ORDER BY m.name, s.name
                """
            ).fetchall()
            map_floor_images = conn.execute(
                """
                SELECT mfi.id, m.name AS map, mfi.floor, mfi.label, mfi.image_url, mfi.image_path, mfi.source_url
                FROM map_floor_images mfi
                JOIN maps m ON m.id = mfi.map_id
                ORDER BY m.name, mfi.floor, mfi.id
                """
            ).fetchall()
            site_images = conn.execute(
                """
                SELECT si.id, m.name AS map, s.name AS site, s.floor, si.label, si.image_url, si.image_path, si.source_url
                FROM site_images si
                JOIN sites s ON s.id = si.site_id
                JOIN maps m ON m.id = s.map_id
                ORDER BY m.name, s.name, si.id
                """
            ).fetchall()
        self._send_json(
            {
                "sites": [dict(r) for r in sites],
                "map_floor_images": [dict(r) for r in map_floor_images],
                "site_images": [dict(r) for r in site_images],
            }
        )

    def get_strategies(self, params):
        map_name = params.get("map", [None])[0]
        side = params.get("side", [None])[0]
        site_name = params.get("site", [None])[0]
        tag = params.get("tag", [None])[0]
        min_confidence = params.get("min_confidence", [None])[0]
        verified_after = params.get("verified_after", [None])[0]
        verified_only = (params.get("verified_only", ["0"])[0] or "0").lower() in {"1", "true", "yes", "on"}
        sort = (params.get("sort", ["updated_desc"])[0] or "updated_desc").lower()
        stale_days = params.get("stale_days", [None])[0]

        filters = []
        values = []

        if map_name:
            filters.append("m.name = ?")
            values.append(map_name)
        if side in {"attack", "defense"}:
            filters.append("st.side = ?")
            values.append(side)
        if site_name:
            filters.append("si.name = ?")
            values.append(site_name)
        if tag:
            filters.append(
                "EXISTS (SELECT 1 FROM strategy_tags stg JOIN tags t ON t.id = stg.tag_id WHERE stg.strategy_id = st.id AND t.name = ?)"
            )
            values.append(tag)
        if min_confidence:
            try:
                min_value = float(min_confidence)
                filters.append("st.confidence_score IS NOT NULL AND st.confidence_score >= ?")
                values.append(min_value)
            except ValueError:
                pass
        if verified_after:
            filters.append("st.last_verified_date IS NOT NULL AND st.last_verified_date >= ?")
            values.append(verified_after)
        if verified_only:
            filters.append(
                """EXISTS (
                    SELECT 1 FROM strategy_sources ss
                    WHERE ss.strategy_id = st.id AND ss.verified = 1
                )"""
            )
        if stale_days:
            try:
                stale = int(stale_days)
                if stale >= 0:
                    filters.append(
                        "(st.last_verified_date IS NULL OR date(st.last_verified_date) <= date('now', printf('-%d days', ?)))"
                    )
                    values.append(stale)
            except ValueError:
                pass

        where = ""
        if filters:
            where = "WHERE " + " AND ".join(filters)

        order_by = "st.updated_at DESC, st.id DESC"
        if sort == "confidence_desc":
            order_by = "st.confidence_score DESC, st.updated_at DESC, st.id DESC"
        elif sort == "confidence_asc":
            order_by = "st.confidence_score ASC, st.updated_at DESC, st.id DESC"
        elif sort == "verified_desc":
            order_by = "st.last_verified_date DESC, st.updated_at DESC, st.id DESC"
        elif sort == "updated_asc":
            order_by = "st.updated_at ASC, st.id ASC"

        with self._conn() as conn:
            rows = conn.execute(
                f"""
                SELECT
                  st.id,
                  st.map_id,
                  st.site_id,
                  st.title,
                  m.name AS map,
                  si.name AS site,
                  si.floor AS site_floor,
                  st.side,
                  st.objective,
                  st.setup,
                  st.execution,
                  st.adaptation,
                  st.patch_version,
                  st.confidence_score,
                  st.last_verified_date,
                  st.created_at,
                  st.updated_at
                FROM strategies st
                JOIN maps m ON m.id = st.map_id
                LEFT JOIN sites si ON si.id = st.site_id
                {where}
                ORDER BY {order_by}
                """,
                values,
            ).fetchall()

            strategies = []
            for row in rows:
                strategy_id = row["id"]
                operators = conn.execute(
                    """
                    SELECT o.name
                    FROM strategy_operators so
                    JOIN operators o ON o.id = so.operator_id
                    WHERE so.strategy_id = ?
                    ORDER BY o.name
                    """,
                    (strategy_id,),
                ).fetchall()
                operator_plans = conn.execute(
                    """
                    SELECT o.name AS operator, sop.position, sop.responsibility
                    FROM strategy_operator_plans sop
                    JOIN operators o ON o.id = sop.operator_id
                    WHERE sop.strategy_id = ?
                    ORDER BY o.name
                    """,
                    (strategy_id,),
                ).fetchall()
                tags = conn.execute(
                    """
                    SELECT t.name
                    FROM strategy_tags st
                    JOIN tags t ON t.id = st.tag_id
                    WHERE st.strategy_id = ?
                    ORDER BY t.name
                    """,
                    (strategy_id,),
                ).fetchall()
                sources = conn.execute(
                    """
                    SELECT source_type, title, url, published_at, verified
                    FROM strategy_sources
                    WHERE strategy_id = ?
                    ORDER BY id DESC
                    """,
                    (strategy_id,),
                ).fetchall()

                map_floor_images = conn.execute(
                    """
                    SELECT floor, label, image_url, image_path, source_url
                    FROM map_floor_images
                    WHERE map_id = ?
                    ORDER BY floor, id
                    """,
                    (row["map_id"],),
                ).fetchall()
                site_images = []
                if row["site_id"] is not None:
                    site_images = conn.execute(
                        """
                        SELECT label, image_url, image_path, source_url
                        FROM site_images
                        WHERE site_id = ?
                        ORDER BY id
                        """,
                        (row["site_id"],),
                    ).fetchall()

                item = dict(row)
                item["operators"] = [op["name"] for op in operators]
                item["tags"] = [t["name"] for t in tags]
                item["sources"] = [dict(s) for s in sources]
                item["operator_plans"] = [dict(p) for p in operator_plans]
                item["map_floor_images"] = [
                    {
                        **dict(img),
                        "href": self._resolve_image_href(img["image_url"], img["image_path"]),
                    }
                    for img in map_floor_images
                ]
                item["site_images"] = [
                    {
                        **dict(img),
                        "href": self._resolve_image_href(img["image_url"], img["image_path"]),
                    }
                    for img in site_images
                ]
                note_row = conn.execute(
                    "SELECT note, updated_at FROM strategy_notes WHERE strategy_id = ?",
                    (strategy_id,),
                ).fetchone()
                item["note"] = note_row["note"] if note_row else ""
                item["note_updated_at"] = note_row["updated_at"] if note_row else None
                strategies.append(item)

        self._send_json(strategies)

    def _read_json_body(self):
        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length == 0:
            return None
        body = self.rfile.read(content_length)
        return json.loads(body.decode("utf-8"))

    def post_strategy(self):
        try:
            payload = self._read_json_body()
        except json.JSONDecodeError:
            return self._send_json({"error": "Invalid JSON"}, status=HTTPStatus.BAD_REQUEST)

        required = ["title", "map", "side", "objective", "setup", "execution"]
        missing = [field for field in required if not payload or not payload.get(field)]
        if missing:
            return self._send_json(
                {"error": f"Missing fields: {', '.join(missing)}"},
                status=HTTPStatus.BAD_REQUEST,
            )

        if payload["side"] not in {"attack", "defense"}:
            return self._send_json({"error": "Invalid side"}, status=HTTPStatus.BAD_REQUEST)

        confidence = payload.get("confidence_score")
        if confidence is not None:
            try:
                confidence = float(confidence)
            except (TypeError, ValueError):
                return self._send_json({"error": "Invalid confidence_score"}, status=HTTPStatus.BAD_REQUEST)
            if not 0 <= confidence <= 1:
                return self._send_json({"error": "confidence_score must be between 0 and 1"}, status=HTTPStatus.BAD_REQUEST)

        now = datetime.now(timezone.utc).isoformat()

        with self._conn() as conn:
            map_row = conn.execute("SELECT id FROM maps WHERE name = ?", (payload["map"],)).fetchone()
            if not map_row:
                conn.execute("INSERT INTO maps(name, active_pool) VALUES (?, 1)", (payload["map"],))
                map_id = conn.execute("SELECT id FROM maps WHERE name = ?", (payload["map"],)).fetchone()["id"]
            else:
                map_id = map_row["id"]

            site_id = None
            site_name = payload.get("site")
            if site_name:
                site_row = conn.execute(
                    "SELECT id FROM sites WHERE map_id = ? AND name = ?",
                    (map_id, site_name),
                ).fetchone()
                if not site_row:
                    conn.execute(
                        "INSERT INTO sites(map_id, name, floor) VALUES (?, ?, ?)",
                        (map_id, site_name, payload.get("site_floor")),
                    )
                    site_id = conn.execute(
                        "SELECT id FROM sites WHERE map_id = ? AND name = ?",
                        (map_id, site_name),
                    ).fetchone()["id"]
                else:
                    site_id = site_row["id"]

            cur = conn.execute(
                """
                INSERT INTO strategies(
                  title, map_id, site_id, side, objective, setup, execution, adaptation, patch_version,
                  confidence_score, last_verified_date, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["title"],
                    map_id,
                    site_id,
                    payload["side"],
                    payload["objective"],
                    payload["setup"],
                    payload["execution"],
                    payload.get("adaptation"),
                    payload.get("patch_version"),
                    confidence,
                    payload.get("last_verified_date"),
                    now,
                    now,
                ),
            )
            strategy_id = cur.lastrowid

            for op_name in payload.get("operators", []):
                side = payload["side"]
                conn.execute(
                    "INSERT INTO operators(name, side) VALUES (?, ?) ON CONFLICT(name) DO UPDATE SET side = excluded.side",
                    (op_name, side),
                )
                op_id = conn.execute("SELECT id FROM operators WHERE name = ?", (op_name,)).fetchone()["id"]
                conn.execute(
                    "INSERT OR IGNORE INTO strategy_operators(strategy_id, operator_id) VALUES (?, ?)",
                    (strategy_id, op_id),
                )

            for plan in payload.get("operator_plans", []):
                op_name = (plan.get("operator") or "").strip()
                position = (plan.get("position") or "").strip()
                responsibility = (plan.get("responsibility") or "").strip()
                if not op_name or not position or not responsibility:
                    continue
                side = payload["side"]
                conn.execute(
                    "INSERT INTO operators(name, side) VALUES (?, ?) ON CONFLICT(name) DO UPDATE SET side = excluded.side",
                    (op_name, side),
                )
                op_id = conn.execute("SELECT id FROM operators WHERE name = ?", (op_name,)).fetchone()["id"]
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
                    (strategy_id, op_id, position, responsibility),
                )

            for tag_name in payload.get("tags", []):
                conn.execute("INSERT INTO tags(name) VALUES (?) ON CONFLICT(name) DO NOTHING", (tag_name,))
                tag_id = conn.execute("SELECT id FROM tags WHERE name = ?", (tag_name,)).fetchone()["id"]
                conn.execute(
                    "INSERT OR IGNORE INTO strategy_tags(strategy_id, tag_id) VALUES (?, ?)",
                    (strategy_id, tag_id),
                )

            for src in payload.get("sources", []):
                if not src.get("title") or not src.get("url"):
                    continue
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

            for img in payload.get("map_floor_images", []):
                floor = (img.get("floor") or "").strip()
                image_url = (img.get("image_url") or "").strip() or None
                image_path = (img.get("image_path") or "").strip() or None
                if not floor or (not image_url and not image_path):
                    continue
                conn.execute(
                    """
                    INSERT OR IGNORE INTO map_floor_images(map_id, floor, label, image_url, image_path, source_url)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        map_id,
                        floor,
                        img.get("label"),
                        image_url,
                        image_path,
                        img.get("source_url"),
                    ),
                )

            for img in payload.get("site_images", []):
                if site_id is None:
                    continue
                image_url = (img.get("image_url") or "").strip() or None
                image_path = (img.get("image_path") or "").strip() or None
                if not image_url and not image_path:
                    continue
                conn.execute(
                    """
                    INSERT OR IGNORE INTO site_images(site_id, label, image_url, image_path, source_url)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        site_id,
                        img.get("label"),
                        image_url,
                        image_path,
                        img.get("source_url"),
                    ),
                )

            conn.commit()

        self._send_json({"id": strategy_id}, status=HTTPStatus.CREATED)

    def post_strategy_note(self):
        try:
            payload = self._read_json_body()
        except json.JSONDecodeError:
            return self._send_json({"error": "Invalid JSON"}, status=HTTPStatus.BAD_REQUEST)

        if not payload or not payload.get("strategy_id"):
            return self._send_json({"error": "strategy_id is required"}, status=HTTPStatus.BAD_REQUEST)

        try:
            strategy_id = int(payload["strategy_id"])
        except (TypeError, ValueError):
            return self._send_json({"error": "strategy_id must be an integer"}, status=HTTPStatus.BAD_REQUEST)

        note = (payload.get("note") or "").strip()
        now = datetime.now(timezone.utc).isoformat()

        with self._conn() as conn:
            exists = conn.execute("SELECT id FROM strategies WHERE id = ?", (strategy_id,)).fetchone()
            if not exists:
                return self._send_json({"error": "strategy not found"}, status=HTTPStatus.NOT_FOUND)

            conn.execute(
                """
                INSERT INTO strategy_notes(strategy_id, note, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(strategy_id) DO UPDATE SET
                  note = excluded.note,
                  updated_at = excluded.updated_at
                """,
                (strategy_id, note, now),
            )
            conn.commit()

        self._send_json({"strategy_id": strategy_id, "updated_at": now}, status=HTTPStatus.OK)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8080), AppHandler)
    print("Serving on http://127.0.0.1:8080")
    server.serve_forever()


if __name__ == "__main__":
    main()
