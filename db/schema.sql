PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS maps (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  active_pool INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS sites (
  id INTEGER PRIMARY KEY,
  map_id INTEGER NOT NULL REFERENCES maps(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  floor TEXT,
  UNIQUE(map_id, name)
);

CREATE TABLE IF NOT EXISTS map_floor_images (
  id INTEGER PRIMARY KEY,
  map_id INTEGER NOT NULL REFERENCES maps(id) ON DELETE CASCADE,
  floor TEXT NOT NULL,
  label TEXT,
  image_url TEXT,
  image_path TEXT,
  source_url TEXT,
  UNIQUE(map_id, floor, image_url, image_path)
);

CREATE TABLE IF NOT EXISTS site_images (
  id INTEGER PRIMARY KEY,
  site_id INTEGER NOT NULL REFERENCES sites(id) ON DELETE CASCADE,
  label TEXT,
  image_url TEXT,
  image_path TEXT,
  source_url TEXT,
  UNIQUE(site_id, image_url, image_path)
);

CREATE TABLE IF NOT EXISTS teams (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  region TEXT
);

CREATE TABLE IF NOT EXISTS operators (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  side TEXT NOT NULL CHECK (side IN ('attack', 'defense'))
);

CREATE TABLE IF NOT EXISTS strategies (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  map_id INTEGER NOT NULL REFERENCES maps(id),
  site_id INTEGER REFERENCES sites(id),
  side TEXT NOT NULL CHECK (side IN ('attack', 'defense')),
  objective TEXT NOT NULL,
  setup TEXT NOT NULL,
  execution TEXT NOT NULL,
  adaptation TEXT,
  patch_version TEXT,
  confidence_score REAL CHECK (confidence_score >= 0 AND confidence_score <= 1),
  last_verified_date TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS strategy_teams (
  strategy_id INTEGER NOT NULL REFERENCES strategies(id) ON DELETE CASCADE,
  team_id INTEGER NOT NULL REFERENCES teams(id),
  event_name TEXT,
  event_date TEXT,
  round_context TEXT,
  PRIMARY KEY (strategy_id, team_id, event_name, event_date)
);

CREATE TABLE IF NOT EXISTS strategy_operators (
  strategy_id INTEGER NOT NULL REFERENCES strategies(id) ON DELETE CASCADE,
  operator_id INTEGER NOT NULL REFERENCES operators(id),
  role TEXT,
  PRIMARY KEY (strategy_id, operator_id)
);

CREATE TABLE IF NOT EXISTS strategy_operator_plans (
  strategy_id INTEGER NOT NULL REFERENCES strategies(id) ON DELETE CASCADE,
  operator_id INTEGER NOT NULL REFERENCES operators(id),
  position TEXT NOT NULL,
  responsibility TEXT NOT NULL,
  PRIMARY KEY(strategy_id, operator_id)
);

CREATE TABLE IF NOT EXISTS strategy_sources (
  id INTEGER PRIMARY KEY,
  strategy_id INTEGER NOT NULL REFERENCES strategies(id) ON DELETE CASCADE,
  source_type TEXT NOT NULL CHECK (source_type IN ('vod', 'analysis', 'stats', 'notes')),
  title TEXT NOT NULL,
  url TEXT NOT NULL,
  published_at TEXT,
  verified INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS tags (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS strategy_tags (
  strategy_id INTEGER NOT NULL REFERENCES strategies(id) ON DELETE CASCADE,
  tag_id INTEGER NOT NULL REFERENCES tags(id),
  PRIMARY KEY (strategy_id, tag_id)
);

CREATE TABLE IF NOT EXISTS strategy_notes (
  strategy_id INTEGER PRIMARY KEY REFERENCES strategies(id) ON DELETE CASCADE,
  note TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_strategies_map_side ON strategies(map_id, side);
CREATE INDEX IF NOT EXISTS idx_strategies_patch ON strategies(patch_version);
CREATE INDEX IF NOT EXISTS idx_strategies_confidence ON strategies(confidence_score);
CREATE INDEX IF NOT EXISTS idx_strategies_verified_date ON strategies(last_verified_date);
CREATE INDEX IF NOT EXISTS idx_sources_strategy ON strategy_sources(strategy_id);
CREATE INDEX IF NOT EXISTS idx_map_floor_images_map_floor ON map_floor_images(map_id, floor);
CREATE INDEX IF NOT EXISTS idx_site_images_site ON site_images(site_id);
CREATE INDEX IF NOT EXISTS idx_strategy_operator_plans_strategy ON strategy_operator_plans(strategy_id);
