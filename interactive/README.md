# Collateral Landscapes, interactive

All 14 plates of the finance atlas as one 3D map. Follow the money from lenders and owners to the campuses, the grid, and whoever holds the risk.

## What is in it

- **14 views,** one per plate, in the same three parts as the atlas.
- **Profiles** for 397 campuses, 139 companies, funds, plants and sites, and every deal, with sources.
- **12 loops** to step through, **38 breaks** on a date slider, and **PJM's capacity price** by auction year.
- **The four clocks:** slide the years to see what runs out first if a tenant leaves.
- **A ten stop tour,** search, day and night.

Link straight to a view: `interactive/#loops`, `interactive/#risk`, `interactive/#loops-loop-2`.

## Run it on your computer

It has to be served, not opened as a file. From the top folder of this repository run `python3 -m http.server`, then open http://localhost:8000/interactive/. There is no build step.

## Where things are

| File | What it does |
|---|---|
| `js/views.js` | Every view's headline, wording and colors, and the tour. Edit copy here |
| `js/main.js` | Screens, profiles, search, clocks, controls |
| `js/world.js` | The 3D map |
| `data/atlas.json` | Every record, one per line |
| `tools/extract.py`, `tools/layout.py` | Read the plates and write the data |

**To update after changing a plate:** from this folder run
`python3 tools/extract.py .. raw.json && python3 tools/layout.py raw.json data/atlas.json`, then delete `raw.json`. Headline numbers and tour text in `js/views.js` are typed by hand, so check those too.

## What to know when reading it

- Each plate has its own date, from November 23 to December 11, 2026. Statuses were not rechecked for this version.
- Amounts are shown as each source states them and never added together.
- Companies in New York, the Bay Area and abroad stand on rafts offshore because their real addresses would overlap.
- The Tangle uses the later plates' records in place of some older ones on Plate F3.0.
- Hills are drawn nine times taller than life.

Three.js is under the MIT License. Relief and night lights are from NASA images, by way of the three-globe project. Code and content follow the licenses at the top of this repository.

Created by Spencer Ferrier
