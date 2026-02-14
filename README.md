# R6 Pro Strategy Vault (MVP + Phase 2)

Lightweight local app + SQLite database for storing and querying Rainbow Six pro-league strategies by map/site and side.

## What it includes

- Normalized SQLite schema (`/Users/nickkruszka/Documents/New project/db/schema.sql`)
- Base seed dataset (`/Users/nickkruszka/Documents/New project/data/seed.json`)
- Phase 2 research dataset (`/Users/nickkruszka/Documents/New project/data/phase2_research.json`)
- DB init script (`/Users/nickkruszka/Documents/New project/scripts/init_db.py`)
- Research import script (`/Users/nickkruszka/Documents/New project/scripts/import_research.py`)
- Local API + static UI (`/Users/nickkruszka/Documents/New project/app/server.py`)

## Quick start

```bash
python3 scripts/init_db.py --reset
python3 scripts/import_research.py
python3 scripts/migrate_add_confidence.py
python3 scripts/migrate_add_images.py
python3 scripts/migrate_add_playbooks.py
python3 scripts/migrate_add_strategy_notes.py
python3 scripts/import_phase3_auto_pack.py
python3 scripts/update_topdown_images.py
python3 scripts/import_champion_ranked_pack.py
python3 app/server.py
```

Open `http://127.0.0.1:8080`.

## API

- `GET /api/maps`
- `GET /api/meta`
- `GET /api/strategies?map=Clubhouse&side=attack&site=CCTV%20/%20Cash%20Room&tag=split-exec`
- `GET /api/strategies?min_confidence=0.70&verified_after=2026-01-01`
- `GET /api/strategies?verified_only=1&sort=confidence_desc`
- `GET /api/strategies?stale_days=30&sort=updated_asc`
- `POST /api/strategies`
- `POST /api/strategy-notes`

## Phase 2 notes

- Phase 2 entries are evidence-backed baselines derived from public pro competition map/site stats and map-pool reporting.
- `strategy_sources.verified = 1` means a public source URL was attached and manually curated in the import file.
- `strategies.confidence_score` is a 0-1 confidence rating.
- `strategies.last_verified_date` is the latest date that entry was manually re-checked.
- Legacy Oregon entries are preserved with historical context; map pool has changed in recent seasons.
- Map and site images are supported through `map_floor_images` and `site_images` tables.

## Map image support

- Put local image files in:
  - `/Users/nickkruszka/Documents/New project/app/static/images/maps/`
  - `/Users/nickkruszka/Documents/New project/app/static/images/sites/`
- In the create form, set:
  - `Map floor key` (example: `2F`)
  - `Map floor image path` (example: `/images/maps/clubhouse/2f.png`)
  - `Site image path` (example: `/images/sites/clubhouse/cctv-cash.png`)
- You can also use remote URLs instead of local paths.
- Strategy cards render map-floor and site images when present.
- Clubhouse/Bank site images are now mapped to official Ubisoft top-down blueprint floors.
- Clicking a site image opens a larger popup viewer with zoom/pan controls.
- Each strategy card includes saved notes under the image area.

## Phase 3 auto-import

- Script: `/Users/nickkruszka/Documents/New project/scripts/import_phase3_auto_pack.py`
- Data pack: `/Users/nickkruszka/Documents/New project/data/phase3_auto_pack.json`
- Current pack adds:
  - Clubhouse: 4 sites x attack/defense (8 strats)
  - Bank: 4 sites x attack/defense (8 strats)
  - Map-floor images (B/1F/2F) + one site reference image per site
- Import is idempotent on strategy title (`skipped(existing)` if already present).

## Champion ranked pack

- Script: `/Users/nickkruszka/Documents/New project/scripts/import_champion_ranked_pack.py`
- Data pack: `/Users/nickkruszka/Documents/New project/data/champion_ranked_pack.json`
- Adds Clubhouse and Bank entries for each primary site on both attack and defense.
- Each strategy includes:
  - lineup (`operators`)
  - per-operator position + responsibility (`operator_plans`)
  - objective/setup/execution/adaptation
  - confidence + verification date + cited source links

## Top-down image updater

- Script: `/Users/nickkruszka/Documents/New project/scripts/update_topdown_images.py`
- Replaces Clubhouse/Bank map + site images with official Ubisoft top-down blueprint thumbnails.

## Presets in UI

- `Best Verified`: `verified_only=1`, `sort=confidence_desc`, `min_confidence=0.7`
- `Recently Verified`: `verified_only=1`, `sort=verified_desc`
- `Needs Re-Verification`: `stale_days=30`, `sort=updated_asc`

## Main public sources used in Phase 2

- `https://siege.gg/competitions/72-south-america-league-2025-stage-2`
- `https://siege.gg/competitions/81-north-america-league-2025-finals`
- `https://siege.gg/competitions/83-apac-league-2025-finals`
- `https://siege.gg/competitions/57-six-invitational-2025-south-america-qualifier`
- `https://siege.gg/competitions/86-pro-league-season-7-finals`
- `https://siege.gg/news/lair-to-replace-oregon-in-siege-competitive-map-pool`

## Notes

- This is structured as a strategy knowledge base, not an automated truth source. Keep validating entries against fresh VODs and patch updates.
- You can rerun imports safely; `import_research.py` skips strategy titles that already exist.
