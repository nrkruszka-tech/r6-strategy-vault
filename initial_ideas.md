# R6 Siege Strategy Simulator - Build Plan

## Overview

An interactive Rainbow Six Siege strategy board add-on for the CompCalc project. Users can select a map, switch floors, place operator/gadget icons via drag-and-drop, and draw annotations on the map canvas.

---

## Tech Stack (aligned with existing project)

| Layer | Technology |
|---|---|
| Framework | React 18 + TypeScript (existing) |
| Canvas | **react-konva** + **konva** (drag-and-drop canvas with React bindings) |
| Styling | Tailwind CSS v4 (existing) |
| State | `useReducer` + React Context |
| Build | Vite (existing) |

---

## Asset Inventory

### Map Floor Plans (53 JPG images)

All floor plan images are hosted at `https://stratbook.gg/static/media/`. File naming follows the pattern `{Map}_{Floor}.{hash}.jpg`.

#### Bank (4 floors)
| Floor | URL |
|-------|-----|
| Basement | `https://stratbook.gg/static/media/Bank_Basement.211e0461.jpg` |
| 1F | `https://stratbook.gg/static/media/Bank_1F.ed9acaba.jpg` |
| 2F | `https://stratbook.gg/static/media/Bank_2F.714f8bbd.jpg` |
| Roof | `https://stratbook.gg/static/media/Bank_Roof.20042450.jpg` |

#### Border (3 floors)
| Floor | URL |
|-------|-----|
| 1F | `https://stratbook.gg/static/media/Border_1F.43023e6e.jpg` |
| 2F | `https://stratbook.gg/static/media/Border_2F.06b5223e.jpg` |
| Roof | `https://stratbook.gg/static/media/Border_Roof.cc6a3cb1.jpg` |

#### Chalet (4 floors)
| Floor | URL |
|-------|-----|
| Basement | `https://stratbook.gg/static/media/Chalet_Basement.7ca2e9e0.jpg` |
| 1F | `https://stratbook.gg/static/media/Chalet_1F.7350c3af.jpg` |
| 2F | `https://stratbook.gg/static/media/Chalet_2F.ef0e7acc.jpg` |
| Roof | `https://stratbook.gg/static/media/Chalet_Roof.91d588ae.jpg` |

#### Clubhouse (4 floors)
| Floor | URL |
|-------|-----|
| Basement | `https://stratbook.gg/static/media/Clubhouse_Basement.cdc3822c.jpg` |
| 1F | `https://stratbook.gg/static/media/Clubhouse_1F.1a9f6505.jpg` |
| 2F | `https://stratbook.gg/static/media/Clubhouse_2F.a218c47a.jpg` |
| Roof | `https://stratbook.gg/static/media/Clubhouse_Roof.3dfffc8f.jpg` |

#### Coastline (3 floors)
| Floor | URL |
|-------|-----|
| 1F | `https://stratbook.gg/static/media/Coastline_1F.8be7f945.jpg` |
| 2F | `https://stratbook.gg/static/media/Coastline_2F.315ed54b.jpg` |
| Roof | `https://stratbook.gg/static/media/Coastline_Roof.6d9b5b5c.jpg` |

#### Consulate (4 floors)
| Floor | URL |
|-------|-----|
| Basement | `https://stratbook.gg/static/media/Consulate_Basement.1a38de05.jpg` |
| 1F | `https://stratbook.gg/static/media/Consulate_1F.ef1296b0.jpg` |
| 2F | `https://stratbook.gg/static/media/Consulate_2F.4e9867b0.jpg` |
| Roof | `https://stratbook.gg/static/media/Consulate_Roof.9a4ea4ab.jpg` |

#### Emerald Plains (3 floors)
| Floor | URL |
|-------|-----|
| 1F | `https://stratbook.gg/static/media/EmeraldPlains_1F.979ed377.jpg` |
| 2F | `https://stratbook.gg/static/media/EmeraldPlains_2F.e3c80573.jpg` |
| Roof | `https://stratbook.gg/static/media/EmeraldPlains_Roof.9441c514.jpg` |

#### Kafe Dostoyevsky (4 floors)
| Floor | URL |
|-------|-----|
| 1F | `https://stratbook.gg/static/media/Kafe_1F.04aa2817.jpg` |
| 2F | `https://stratbook.gg/static/media/Kafe_2F.3030c395.jpg` |
| 3F | `https://stratbook.gg/static/media/Kafe_3F.3f6557cc.jpg` |
| Roof | `https://stratbook.gg/static/media/Kafe_Roof.6fe6d0d3.jpg` |

#### Nighthaven Labs (4 floors)
| Floor | URL |
|-------|-----|
| Basement | `https://stratbook.gg/static/media/NightHavenLab_Basement.522ce7ca.jpg` |
| 1F | `https://stratbook.gg/static/media/NightHavenLab_1F.add423bd.jpg` |
| 2F | `https://stratbook.gg/static/media/NightHavenLab_2F.8976d965.jpg` |
| Roof | `https://stratbook.gg/static/media/NightHavenLab_Roof.c5061e4a.jpg` |

#### Oregon (5 floors)
| Floor | URL |
|-------|-----|
| Basement | `https://stratbook.gg/static/media/Oregon_Basement.0a4c2500.jpg` |
| 1F | `https://stratbook.gg/static/media/Oregon_1F.5db71b7a.jpg` |
| 2F | `https://stratbook.gg/static/media/Oregon_2F.5786f31b.jpg` |
| 3F | `https://stratbook.gg/static/media/Oregon_3F.4013f567.jpg` |
| Roof | `https://stratbook.gg/static/media/Oregon_Roof.e8bfda2a.jpg` |

#### Villa (4 floors)
| Floor | URL |
|-------|-----|
| Basement | `https://stratbook.gg/static/media/Villa_Basement.1d186277.jpg` |
| 1F | `https://stratbook.gg/static/media/Villa_1F.4df576bd.jpg` |
| 2F | `https://stratbook.gg/static/media/Villa_2F.fed361a4.jpg` |
| Roof | `https://stratbook.gg/static/media/Villa_Roof.201833f3.jpg` |

#### Theme Park (3 floors)
| Floor | URL |
|-------|-----|
| 1F | `https://stratbook.gg/static/media/ThemePark_1F.f96ee0aa.jpg` |
| 2F | `https://stratbook.gg/static/media/ThemePark_2F.1e34e5a3.jpg` |
| Roof | `https://stratbook.gg/static/media/ThemePark_Roof.39e8a9d9.jpg` |

#### Skyscraper (3 floors)
| Floor | URL |
|-------|-----|
| 1F | `https://stratbook.gg/static/media/SkyScraper_1F.57cc9373.jpg` |
| 2F | `https://stratbook.gg/static/media/SkyScraper_2F.e94a90bd.jpg` |
| Roof | `https://stratbook.gg/static/media/SkyScraper_Roof.7d1648d4.jpg` |

#### Lair (4 floors)
| Floor | URL |
|-------|-----|
| Basement | `https://stratbook.gg/static/media/Lair_Basement.9e19fb2b.jpg` |
| 1F | `https://stratbook.gg/static/media/Lair_1F.ae214352.jpg` |
| 2F | `https://stratbook.gg/static/media/Lair_2F.eac0dfdd.jpg` |
| Roof | `https://stratbook.gg/static/media/Lair_Roof.e0b27f3e.jpg` |

---

### Operator Icons

#### Separate PNG files on stratbook.gg (newer operators)
| Operator | URL |
|----------|-----|
| Deimos | `https://stratbook.gg/static/media/deimos.9b9143fc.png` |
| Denari | `https://stratbook.gg/static/media/denari.57e9fcb9.png` |
| Kolossos | `https://stratbook.gg/static/media/kolossos.13b3ed88.png` |
| Sentry | `https://stratbook.gg/static/media/sentry.241358af.png` |
| Skopos | `https://stratbook.gg/static/media/skoposIcon.88bfd97c.png` |
| Solis | `https://stratbook.gg/static/media/solis.3991519d.png` |
| Striker | `https://stratbook.gg/static/media/striker.184a0b1a.png` |
| Talos | `https://stratbook.gg/static/media/talos.3f81ca08.png` |
| Tubarao | `https://stratbook.gg/static/media/tubarao.031b297e.png` |

#### Community SVG Operator Icon Set
For the remaining ~55 operators, use **r6operators** — an open-source community icon set:
- Website: https://r6operators.marcopixel.eu/
- GitHub: https://github.com/marcopixel/r6operators
- NPM: `npm install r6operators`
- Provides SVG icons for all operators with metadata (name, role, side, unit, season)

#### Complete Operator List (by side)

**Attackers (37):**
Sledge, Thatcher, Ash, Thermite, Twitch, Montagne, Glaz, Fuze, Blitz, IQ, Buck, Blackbeard, Capitao, Hibana, Jackal, Ying, Zofia, Dokkaebi, Lion, Finka, Maverick, Nomad, Gridlock, Nokk, Amaru, Kali, Iana, Ace, Zero, Flores, Osa, Sens, Grim, Brava, Ram, Deimos, Striker

**Defenders (38):**
Smoke, Mute, Castle, Pulse, Doc, Rook, Kapkan, Tachanka, Jager, Bandit, Frost, Valkyrie, Caveira, Echo, Mira, Lesion, Ela, Vigil, Maestro, Alibi, Clash, Kaid, Mozzie, Warden, Goyo, Wamai, Oryx, Melusi, Aruni, Thunderbird, Thorn, Azami, Solis, Fenrir, Tubarao, Skopos, Talos, Kolossos, Denari, Sentry

---

### Gadget/Utility Icons

#### Separate PNG files on stratbook.gg
| Gadget | URL |
|--------|-----|
| Barbed Wire | `https://stratbook.gg/static/media/barbedWire.5269a6bf.png` |
| Deimos Gadget | `https://stratbook.gg/static/media/deimosGadget.c846e037.png` |
| Skopos Icon | `https://stratbook.gg/static/media/skoposIcon.88bfd97c.png` |
| Tubarao Gadget | `https://stratbook.gg/static/media/tubaraoGadget.c3d5baad.png` |

#### Secondary Gadgets to implement (use simple SVG icons)
- Barbed Wire
- Nitro Cell (C4)
- Impact Grenade
- Bulletproof Camera
- Deployable Shield
- Proximity Alarm
- Observation Blocker
- Breach Charge
- Claymore
- Frag Grenade
- Smoke Grenade
- Stun Grenade
- Hard Breach Charge

---

## Implementation Plan

### Phase 1: Project Setup & Asset Download
1. Install dependencies: `npm install konva react-konva r6operators`
2. Create `public/assets/maps/` directory structure
3. Download all 53 floor plan JPGs into `public/assets/maps/{MapName}/`
4. Download operator PNGs and gadget PNGs into `public/assets/operators/` and `public/assets/gadgets/`
5. Set up r6operators npm package for SVG operator icons

### Phase 2: Data Layer
Create TypeScript types and constants:
```
src/stratbook/
  types/
    stratbook.ts          -- Map, Floor, Operator, Gadget, PlacedIcon, DrawnLine types
  constants/
    maps.ts               -- Map definitions with floor configs
    operators.ts           -- Operator list with side/role metadata
    gadgets.ts             -- Gadget definitions
```

### Phase 3: Canvas & Map Viewer
```
src/stratbook/
  components/
    StratBoard.tsx          -- Main container (map selector + canvas + toolbars)
    MapCanvas.tsx           -- Konva Stage with background image, icon layer, drawing layer
    FloorSelector.tsx       -- Floor tab switcher (Basement/1F/2F/3F/Roof)
    MapSelector.tsx         -- Dropdown to pick map
```

### Phase 4: Icon Placement System
```
src/stratbook/
  components/
    OperatorTray.tsx        -- Side panel with draggable operator icons (ATK/DEF tabs)
    GadgetTray.tsx          -- Side panel with draggable gadget icons
    PlacedIcon.tsx          -- Konva Image component (draggable, rotatable)
  hooks/
    useStratBoard.ts        -- useReducer for board state (placed icons, drawn lines, active tool)
```

### Phase 5: Drawing Tools
```
src/stratbook/
  components/
    DrawingToolbar.tsx      -- Pencil, shapes, text, highlighter, eraser
    PencilTool.tsx          -- Freehand drawing on Konva layer
```

### Phase 6: Integration
- Add route/tab in App.tsx to access the strat board
- Export strat as image (Konva `toDataURL()`)

---

## Key Architecture Decisions

1. **react-konva** over raw Canvas API — provides React component model for draggable icons, layers, and event handling out of the box
2. **Two Konva Layers**: icon layer (operators/gadgets) + drawing layer (pencil/shapes) — matches stratbook.gg's architecture
3. **useReducer** for state — actions like `SET_MAP`, `SET_FLOOR`, `PLACE_ICON`, `MOVE_ICON`, `DELETE_ICON`, `SET_TOOL`, `ADD_LINE`
4. **r6operators npm package** for operator icons — gives us SVG + metadata for all operators without manual asset management
5. **Local JPG files** for floor plans — downloaded once, served from `public/assets/`

---

## Asset Download Script

Run this to download all map floor plans:

```bash
#!/bin/bash
BASE="https://stratbook.gg/static/media"
MAPS_DIR="public/assets/maps"

mkdir -p "$MAPS_DIR"/{Bank,Border,Chalet,Clubhouse,Coastline,Consulate,EmeraldPlains,Kafe,NightHavenLab,Oregon,Villa,ThemePark,SkyScraper,Lair}

# Bank
curl -o "$MAPS_DIR/Bank/Basement.jpg" "$BASE/Bank_Basement.211e0461.jpg"
curl -o "$MAPS_DIR/Bank/1F.jpg" "$BASE/Bank_1F.ed9acaba.jpg"
curl -o "$MAPS_DIR/Bank/2F.jpg" "$BASE/Bank_2F.714f8bbd.jpg"
curl -o "$MAPS_DIR/Bank/Roof.jpg" "$BASE/Bank_Roof.20042450.jpg"

# Border
curl -o "$MAPS_DIR/Border/1F.jpg" "$BASE/Border_1F.43023e6e.jpg"
curl -o "$MAPS_DIR/Border/2F.jpg" "$BASE/Border_2F.06b5223e.jpg"
curl -o "$MAPS_DIR/Border/Roof.jpg" "$BASE/Border_Roof.cc6a3cb1.jpg"

# Chalet
curl -o "$MAPS_DIR/Chalet/Basement.jpg" "$BASE/Chalet_Basement.7ca2e9e0.jpg"
curl -o "$MAPS_DIR/Chalet/1F.jpg" "$BASE/Chalet_1F.7350c3af.jpg"
curl -o "$MAPS_DIR/Chalet/2F.jpg" "$BASE/Chalet_2F.ef0e7acc.jpg"
curl -o "$MAPS_DIR/Chalet/Roof.jpg" "$BASE/Chalet_Roof.91d588ae.jpg"

# Clubhouse
curl -o "$MAPS_DIR/Clubhouse/Basement.jpg" "$BASE/Clubhouse_Basement.cdc3822c.jpg"
curl -o "$MAPS_DIR/Clubhouse/1F.jpg" "$BASE/Clubhouse_1F.1a9f6505.jpg"
curl -o "$MAPS_DIR/Clubhouse/2F.jpg" "$BASE/Clubhouse_2F.a218c47a.jpg"
curl -o "$MAPS_DIR/Clubhouse/Roof.jpg" "$BASE/Clubhouse_Roof.3dfffc8f.jpg"

# Coastline
curl -o "$MAPS_DIR/Coastline/1F.jpg" "$BASE/Coastline_1F.8be7f945.jpg"
curl -o "$MAPS_DIR/Coastline/2F.jpg" "$BASE/Coastline_2F.315ed54b.jpg"
curl -o "$MAPS_DIR/Coastline/Roof.jpg" "$BASE/Coastline_Roof.6d9b5b5c.jpg"

# Consulate
curl -o "$MAPS_DIR/Consulate/Basement.jpg" "$BASE/Consulate_Basement.1a38de05.jpg"
curl -o "$MAPS_DIR/Consulate/1F.jpg" "$BASE/Consulate_1F.ef1296b0.jpg"
curl -o "$MAPS_DIR/Consulate/2F.jpg" "$BASE/Consulate_2F.4e9867b0.jpg"
curl -o "$MAPS_DIR/Consulate/Roof.jpg" "$BASE/Consulate_Roof.9a4ea4ab.jpg"

# Emerald Plains
curl -o "$MAPS_DIR/EmeraldPlains/1F.jpg" "$BASE/EmeraldPlains_1F.979ed377.jpg"
curl -o "$MAPS_DIR/EmeraldPlains/2F.jpg" "$BASE/EmeraldPlains_2F.e3c80573.jpg"
curl -o "$MAPS_DIR/EmeraldPlains/Roof.jpg" "$BASE/EmeraldPlains_Roof.9441c514.jpg"

# Kafe
curl -o "$MAPS_DIR/Kafe/1F.jpg" "$BASE/Kafe_1F.04aa2817.jpg"
curl -o "$MAPS_DIR/Kafe/2F.jpg" "$BASE/Kafe_2F.3030c395.jpg"
curl -o "$MAPS_DIR/Kafe/3F.jpg" "$BASE/Kafe_3F.3f6557cc.jpg"
curl -o "$MAPS_DIR/Kafe/Roof.jpg" "$BASE/Kafe_Roof.6fe6d0d3.jpg"

# NightHaven Lab
curl -o "$MAPS_DIR/NightHavenLab/Basement.jpg" "$BASE/NightHavenLab_Basement.522ce7ca.jpg"
curl -o "$MAPS_DIR/NightHavenLab/1F.jpg" "$BASE/NightHavenLab_1F.add423bd.jpg"
curl -o "$MAPS_DIR/NightHavenLab/2F.jpg" "$BASE/NightHavenLab_2F.8976d965.jpg"
curl -o "$MAPS_DIR/NightHavenLab/Roof.jpg" "$BASE/NightHavenLab_Roof.c5061e4a.jpg"

# Oregon
curl -o "$MAPS_DIR/Oregon/Basement.jpg" "$BASE/Oregon_Basement.0a4c2500.jpg"
curl -o "$MAPS_DIR/Oregon/1F.jpg" "$BASE/Oregon_1F.5db71b7a.jpg"
curl -o "$MAPS_DIR/Oregon/2F.jpg" "$BASE/Oregon_2F.5786f31b.jpg"
curl -o "$MAPS_DIR/Oregon/3F.jpg" "$BASE/Oregon_3F.4013f567.jpg"
curl -o "$MAPS_DIR/Oregon/Roof.jpg" "$BASE/Oregon_Roof.e8bfda2a.jpg"

# Villa
curl -o "$MAPS_DIR/Villa/Basement.jpg" "$BASE/Villa_Basement.1d186277.jpg"
curl -o "$MAPS_DIR/Villa/1F.jpg" "$BASE/Villa_1F.4df576bd.jpg"
curl -o "$MAPS_DIR/Villa/2F.jpg" "$BASE/Villa_2F.fed361a4.jpg"
curl -o "$MAPS_DIR/Villa/Roof.jpg" "$BASE/Villa_Roof.201833f3.jpg"

# Theme Park
curl -o "$MAPS_DIR/ThemePark/1F.jpg" "$BASE/ThemePark_1F.f96ee0aa.jpg"
curl -o "$MAPS_DIR/ThemePark/2F.jpg" "$BASE/ThemePark_2F.1e34e5a3.jpg"
curl -o "$MAPS_DIR/ThemePark/Roof.jpg" "$BASE/ThemePark_Roof.39e8a9d9.jpg"

# SkyScraper
curl -o "$MAPS_DIR/SkyScraper/1F.jpg" "$BASE/SkyScraper_1F.57cc9373.jpg"
curl -o "$MAPS_DIR/SkyScraper/2F.jpg" "$BASE/SkyScraper_2F.e94a90bd.jpg"
curl -o "$MAPS_DIR/SkyScraper/Roof.jpg" "$BASE/SkyScraper_Roof.7d1648d4.jpg"

# Lair
curl -o "$MAPS_DIR/Lair/Basement.jpg" "$BASE/Lair_Basement.9e19fb2b.jpg"
curl -o "$MAPS_DIR/Lair/1F.jpg" "$BASE/Lair_1F.ae214352.jpg"
curl -o "$MAPS_DIR/Lair/2F.jpg" "$BASE/Lair_2F.eac0dfdd.jpg"
curl -o "$MAPS_DIR/Lair/Roof.jpg" "$BASE/Lair_Roof.e0b27f3e.jpg"

# Operator icons (newer ops with separate PNG files)
ICONS_DIR="public/assets/operators"
mkdir -p "$ICONS_DIR"
curl -o "$ICONS_DIR/deimos.png" "$BASE/deimos.9b9143fc.png"
curl -o "$ICONS_DIR/denari.png" "$BASE/denari.57e9fcb9.png"
curl -o "$ICONS_DIR/kolossos.png" "$BASE/kolossos.13b3ed88.png"
curl -o "$ICONS_DIR/sentry.png" "$BASE/sentry.241358af.png"
curl -o "$ICONS_DIR/skopos.png" "$BASE/skoposIcon.88bfd97c.png"
curl -o "$ICONS_DIR/solis.png" "$BASE/solis.3991519d.png"
curl -o "$ICONS_DIR/striker.png" "$BASE/striker.184a0b1a.png"
curl -o "$ICONS_DIR/talos.png" "$BASE/talos.3f81ca08.png"
curl -o "$ICONS_DIR/tubarao.png" "$BASE/tubarao.031b297e.png"

# Gadget icons
GADGETS_DIR="public/assets/gadgets"
mkdir -p "$GADGETS_DIR"
curl -o "$GADGETS_DIR/barbedWire.png" "$BASE/barbedWire.5269a6bf.png"
curl -o "$GADGETS_DIR/deimosGadget.png" "$BASE/deimosGadget.c846e037.png"
curl -o "$GADGETS_DIR/skoposIcon.png" "$BASE/skoposIcon.88bfd97c.png"
curl -o "$GADGETS_DIR/tubaraoGadget.png" "$BASE/tubaraoGadget.c3d5baad.png"

# Background texture
mkdir -p "public/assets/ui"
curl -o "public/assets/ui/paper-texture.jpg" "$BASE/paper-texture.9f2c4c54.jpg"

echo "Done! Downloaded all assets."
```

---

## File Structure (new files)

```
src/stratbook/
  types/
    stratbook.ts
  constants/
    maps.ts
    operators.ts
    gadgets.ts
  hooks/
    useStratBoard.ts
  components/
    StratBoard.tsx            -- Main page container
    MapCanvas.tsx             -- Konva Stage + Layers
    MapSelector.tsx           -- Map dropdown
    FloorSelector.tsx         -- Floor tabs
    OperatorTray.tsx           -- Draggable operator icon panel
    GadgetTray.tsx             -- Draggable gadget icon panel
    PlacedIcon.tsx             -- Individual draggable/rotatable icon on canvas
    DrawingToolbar.tsx         -- Pencil/shape/text/eraser controls
    DrawingLayer.tsx           -- Konva Layer for freehand lines

public/assets/
  maps/
    Bank/           (Basement.jpg, 1F.jpg, 2F.jpg, Roof.jpg)
    Border/         (1F.jpg, 2F.jpg, Roof.jpg)
    Chalet/         (Basement.jpg, 1F.jpg, 2F.jpg, Roof.jpg)
    Clubhouse/      (Basement.jpg, 1F.jpg, 2F.jpg, Roof.jpg)
    Coastline/      (1F.jpg, 2F.jpg, Roof.jpg)
    Consulate/      (Basement.jpg, 1F.jpg, 2F.jpg, Roof.jpg)
    EmeraldPlains/  (1F.jpg, 2F.jpg, Roof.jpg)
    Kafe/           (1F.jpg, 2F.jpg, 3F.jpg, Roof.jpg)
    NightHavenLab/  (Basement.jpg, 1F.jpg, 2F.jpg, Roof.jpg)
    Oregon/         (Basement.jpg, 1F.jpg, 2F.jpg, 3F.jpg, Roof.jpg)
    Villa/          (Basement.jpg, 1F.jpg, 2F.jpg, Roof.jpg)
    ThemePark/      (1F.jpg, 2F.jpg, Roof.jpg)
    SkyScraper/     (1F.jpg, 2F.jpg, Roof.jpg)
    Lair/           (Basement.jpg, 1F.jpg, 2F.jpg, Roof.jpg)
  operators/        (9 PNG files for newest ops)
  gadgets/          (4 PNG files)
  ui/               (paper-texture.jpg)
```

---

## Additional npm Packages

| Package | Install | Purpose |
|---------|---------|---------|
| **r6operators** | `npm install r6operators` | SVG operator icons + metadata (name, role, side, country, season) |
| **r6data** | `npm install r6data` | Comprehensive game data: operators, weapons, gadgets, maps, attachments. TypeScript-native |
| **konva** | `npm install konva react-konva` | Canvas rendering with React bindings |

### r6operators usage
```ts
import { getOperator, getOperators } from 'r6operators';
const all = getOperators();
const ash = getOperator('ash');
ash.toSVG();  // returns SVG string
```

### r6data usage
```ts
import { operators, weapons, gadgets } from 'r6data';
// Structured data for gadgets, weapons, attachments, maps
```

---

## Official Ubisoft Blueprint Downloads

Ubisoft provides **free official blueprint .zip downloads** on each map page. These are the most legitimate source for floor plan images:

| Map | Download Page |
|-----|---------------|
| Bank | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/bank |
| Border | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/border |
| Chalet | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/chalet |
| Clubhouse | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/clubhouse |
| Coastline | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/coastline |
| Consulate | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/consulate |
| Emerald Plains | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/emerald-plains |
| Kafe Dostoyevsky | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/kafe-dostoyevsky |
| Lair | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/lair |
| Nighthaven Labs | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/nighthaven-labs |
| Oregon | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/oregon |
| Skyscraper | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/skyscraper |
| Theme Park | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/theme-park |
| Villa | https://www.ubisoft.com/en-us/game/rainbow-six/siege/game-info/maps/villa |

**Automated scrapers** for batch downloading:
- [icymelonpop/R6-map-scraper](https://github.com/icymelonpop/R6-map-scraper)
- [asowder3943/r6-map-scraper](https://github.com/asowder3943/r6-map-scraper)

---

## Community Operator Icon Repos (SVG/PNG/AI)

| Repo | Format | Notes |
|------|--------|-------|
| [marcopixel/r6operators](https://github.com/marcopixel/r6operators) | SVG (npm) | Best option - all operators, metadata, `toSVG()` API |
| [dtSniper/r6-operatoricons](https://github.com/dtSniper/r6-operatoricons) | SVG, PNG, AI | Hand-made in Adobe Illustrator |
| [joeyfoo/r6-operatoricons](https://github.com/joeyfoo/r6-operatoricons) | SVG, PNG, AI | Fork with updates |
| [Zaragan/r6-operatoricons](https://github.com/Zaragan/r6-operatoricons) | SVG, PNG, AI | Fork |

---

## Reference Implementations (Open Source)

| Project | URL | Tech |
|---------|-----|------|
| r6_strat_maker | [GitHub](https://github.com/pradeepsen99/r6_strat_maker) | React + GraphQL |
| capajon/r6maps | [GitHub](https://github.com/capajon/r6maps) | JS, MIT License - room names, cameras, objectives |
| R6-Strats | [GitHub](https://github.com/CodingPenguin1/R6-Strats) | Strategy documentation |
| R6 Strategy Board | [r6-strategy-board.de](https://r6-strategy-board.de/) | Interactive strategy board |
| stratbook.gg | [stratbook.gg](https://stratbook.gg/) | React 17 + Canvas + Styled Components |

---

## Resources

- **react-konva docs**: https://konvajs.org/docs/react/
- **Konva drag & drop**: https://konvajs.org/docs/react/Drag_And_Drop.html
- **R6Maps.com**: https://www.r6maps.com/ - Map reference
