# R6 Strategy Vault - Codex Instructions

## Project Overview

This is a Rainbow Six Siege strategy vault — a web app for storing, searching, and organizing competitive R6 strategies by map, site, and side (attack/defense). It runs locally with a Python HTTP server, SQLite database, and vanilla HTML/CSS/JS frontend.

## Architecture

```
Browser (HTML/CSS/JS)  <──HTTP/JSON──>  Python Server (server.py)  <──SQL──>  SQLite (r6_strats.sqlite3)
```

- **Backend**: Python 3 HTTP server using only the standard library (`http.server`). No external Python packages.
- **Database**: SQLite3. Schema defined in `db/schema.sql`. Database file at `db/r6_strats.sqlite3`.
- **Frontend**: Vanilla HTML, CSS, and JavaScript in `app/static/`. No framework, no build step.
- **Data**: JSON seed/import files in `data/`.
- **Scripts**: Python scripts in `scripts/` for database initialization, migrations, and data imports.

## File Structure

```
app/
  server.py              # Python HTTP server + REST API (the only backend file)
  static/
    index.html           # Main HTML page
    styles.css           # All styles
    app.js               # All frontend JavaScript
    images/              # Local image assets (maps/ and sites/ subdirs)
data/
  seed.json              # Base seed data
  phase2_research.json   # Research-backed strategy dataset
  phase3_auto_pack.json  # Auto-import pack (Clubhouse + Bank)
  champion_ranked_pack.json  # Champion ranked strategies
db/
  schema.sql             # Database schema — this is the source of truth
  r6_strats.sqlite3      # SQLite database file (generated, do not edit directly)
scripts/
  init_db.py             # Initialize database from schema.sql
  import_research.py     # Import phase 2 research data
  import_phase3_auto_pack.py
  import_champion_ranked_pack.py
  migrate_*.py           # Database migration scripts (add columns/tables)
  update_topdown_images.py
```

## Code Conventions

### Python (Backend)
- Standard library only. Do NOT add pip dependencies without asking.
- Use parameterized SQL queries (`?` placeholders). NEVER use string interpolation/f-strings for SQL.
- All API endpoints are prefixed with `/api/`.
- API responses are always JSON.
- Use `PRAGMA foreign_keys = ON` when connecting to the database.

### JavaScript (Frontend)
- Vanilla JS only. No framework, no build step, no npm.
- Use `fetch()` for API calls.
- Escape user-generated content with the `esc()` helper before inserting into HTML.
- Follow the existing pattern: fetch data -> build HTML string -> set innerHTML.

### Database
- `db/schema.sql` is the source of truth. Update it when adding/changing tables.
- Create migration scripts in `scripts/` for schema changes (named `migrate_*.py`).
- Migration scripts must be idempotent (safe to run multiple times).
- Use `ON CONFLICT` / `INSERT OR IGNORE` for upsert patterns.
- Add indexes for columns used in WHERE, ORDER BY, or JOIN clauses.

### General
- Use relative paths from the project root. NEVER hardcode absolute paths like `/Users/username/...`.
- Keep the frontend simple — it should work by opening index.html through the Python server with zero build steps.
- The server starts with `python3 app/server.py` and serves on `http://127.0.0.1:8080`.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/maps` | List all maps |
| GET | `/api/meta` | Get sites, map floor images, site images |
| GET | `/api/strategies` | Search/filter strategies (query params: map, side, site, tag, min_confidence, verified_after, verified_only, sort, stale_days) |
| POST | `/api/strategies` | Create a new strategy |
| POST | `/api/strategy-notes` | Add or update notes on a strategy |

## Important Rules

1. **No hardcoded paths.** Use paths relative to the project root.
2. **No external Python packages.** The server runs on stdlib only.
3. **No direct database edits.** Always use migration scripts or the API.
4. **No deleting seed data.** Preserve existing strategies and data packs.
5. **Follow existing patterns.** When adding features:
   - Schema change → update `db/schema.sql` + create `scripts/migrate_*.py`
   - New API endpoint → add handler in `app/server.py` following existing pattern
   - Frontend change → update files in `app/static/`
6. **Test your changes.** After modifications, verify:
   - `python3 scripts/init_db.py --reset` runs without error
   - `python3 app/server.py` starts and serves on port 8080
   - The frontend loads and displays strategies correctly

## R6 Siege Context

- **Maps** have multiple floors (Basement, 1F, 2F, 3F, Roof)
- **Sites** are bomb locations within a map (e.g., "CCTV / Cash Room" on Clubhouse)
- **Strategies** are either "attack" or "defense"
- **Operators** are game characters, each belonging to the attack or defense side
- Each strategy can include: operators, operator plans (position + responsibility), tags, sources, map floor images, site images, and notes
- **Confidence scores** range from 0.0 to 1.0
- The current competitive map pool changes each season
