# Christmas Tent Planner

**Workshop sample for Lab 2 Step 7.** It reads `CHRISTMAS_PLAN` as `setup/91_catch_up_lab2.sql` builds it (columns `TENTS_ON_HAND`, `TENTS_TO_SEND_BACK`, `FORECAST_TO_XMAS`, `GAP`, `ACTION`), so run that script first if your own plan has different columns.

A Snowflake App (Next.js on Snowflake App Runtime) that shows which stores will have too many tents this Christmas and which won't have enough.

## What it shows

- **Three tiles for the whole network:**
  - **Tents to send back:** B26-07 tents.
  - **Tents to move between stores:** the smaller of total spare and total shortfall.
  - **Tents to reorder by 13 Nov:** shortfall minus spare, floored at zero.
- **State filter:** chips showing each state's net gap. The filter fades out stores and routes in other states.
- **Map of Australia:** every store is a bubble, red for `MOVE IN` and green for `MOVE OUT`, sized by its gap. Hover a store for its numbers; click it for detail.
- **Santa's sleigh transfer plan:** each short store pulls tents from its nearest stores with spare, biggest shortfall first. The routes are drawn as animated gold arcs, and clicking a route highlights it. Any shortfall left over is what needs reordering, and those per-store figures add up to the reorder tile.

## Data

| Source | Use |
|---|---|
| `WILDERNESS_HOL.LAB2_ANALYTICS.CHRISTMAS_PLAN` (dynamic table, hourly) | Good tents, B26-07, forecast, gap and action per store |
| `WILDERNESS_HOL.RAW.DIM_STORE` | Store latitude and longitude |

The KPIs and transfers are worked out in `lib/plan.ts`, served by `GET /api/plan` with owner's rights.

## Key files

- `app/api/plan/route.ts`: the Snowflake query, KPIs and transfer plan.
- `lib/plan.ts`: KPI and nearest-store transfer logic, tested in `__tests__/lib/plan.test.ts`.
- `lib/australia.ts`: a simplified coastline and projection, so the app needs no map tiles or network access.
- `components/planner/`: the map, tiles, count-up and planner page.

## Run and deploy

- **In a Snowsight workspace:** click **Preview** to run it, then **Deploy**.
- **From the CLI:** run `npm install && npm run dev` locally, then `snow app deploy`.

The deployment settings are in `app.yml` (version 2): `WILDERNESS_HOL.LAB2_ANALYTICS`, warehouse `WILDERNESS_WH`, app name `CHRISTMAS_PLANNER`.

## Browser demo

A static copy of this app runs on GitHub Pages with no Snowflake account: [guide](https://sfc-gh-jastaub.github.io/wilderness-snowflake-workshop/demo/) and [demo](https://sfc-gh-jastaub.github.io/wilderness-snowflake-workshop/demo/try/). It replays one `GET /api/plan` recorded from a live run (`sample-data/`), and a ribbon says so.

- `lib/sample.ts`: `apiFetch` is `fetch` in the live build; in the static build it answers from the recording. `lib/sample-ui.tsx` is the ribbon.
- `next.config.mjs`: with `NEXT_PUBLIC_SAMPLE=true` the build is a static export to `.next-try/`; otherwise it is the standalone build `app.yml` deploys.
- To refresh it, run the live app (`npm run dev`), then:

```bash
npm run capture:sample
PAGES_BASE_PATH=/wilderness-snowflake-workshop/demo/try OUT_DIR=../../demo/try SITE_ROOT=../.. npm run build:try
uv run --with playwright python scripts/click_through.py --site-root ../.. --repo wilderness-snowflake-workshop --path demo/try --images ../../demo/images
python3 scripts/scrub_check.py ../../demo sample-data
```

## Pitfalls

- Keep the `turbopack.root` / `outputFileTracingRoot` pin in `next.config.mjs`.
- Use `next dev` / `next start` for local preview, not `node .next/standalone/server.js`.
- The app reads the dynamic table directly. If `CHRISTMAS_PLAN` is dropped or suspended, the page shows an error.
