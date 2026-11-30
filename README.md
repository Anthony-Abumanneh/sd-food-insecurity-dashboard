# San Diego Food Insecurity Dashboard

Household Living Budget (HLB) food insecurity for San Diego County ZIP codes, 2026.
Data Science Alliance (DSA).

One scrolling page (`index.html`) with Insights, Map (embedded `map.html`) and HLB Methodology sections; the header highlights the section in view.

## Run locally
```bash
npm install
npm start            # http://localhost:3000
```

## Deploy to Railway
1. Push this folder to a GitHub repo (or a subfolder of an existing one).
2. In Railway: **New Project → Deploy from GitHub repo** and pick the repo.
   If it lives in a subfolder, set **Settings → Root Directory** to that folder.
3. Railway detects Node, runs `npm install`, then `npm start` (see `railway.json`).
4. **Settings → Networking → Generate Domain** to get a public URL
   (e.g. `sd-food-insecurity.up.railway.app`).
5. Optional variables (**Variables** tab):
   | Variable | What it does |
   |---|---|
   | `MAPTILER_KEY` | Free key from maptiler.com; adds Light/Streets/Satellite basemaps. Without it, the map uses OpenStreetMap streets and Esri satellite. |
   | `DASHBOARD_USER`, `DASHBOARD_PASSWORD` | Turn on a login prompt for the whole site. |

Restrict the MapTiler key to your Railway domain in the MapTiler dashboard, since it is visible in the browser.

## Data files (`public/`)
- `data.json`: one record per ZIP (107 ZCTAs): households (`hh`), residents (`people`),
  food-insecure households/people (`fi_hh`, `fi`), severe (`severe`, FCR < −2),
  food-insecure people by income band (`fi_lt150`, `fi_150_200`, `fi_200_300`, `fi_300_400`, `fi_400p`),
  monthly food-budget shortfall in dollars (`short`) and meals at $3.84 (`meals`),
  SDHC 2024 comparison (`sdhc_ni`, `sdhc_rate`). Also county income-band rates (`bands`) and the FCR distribution (`fcr_hist`).
- `sd_zips.json`: simplified 2010 ZCTA boundaries for 105 ZIPs (92092, 92093, 92096, 92136, 92182 have no shape).

Built from `san_diego_ca_hlb_full_synpop_2024_20260811.csv` and
`sd_county_tract_zcta_household_population_crosswalk_2020.csv` with `scripts/zip_food_insecurity.py`; the SDHC fields are the average of the March, June, September and December 2024 SDHC ZIP tables.
To refresh the numbers, rerun the script and replace `public/data.json`.

## Libraries
Leaflet 1.9.4 and D3 7.9.0 are bundled in `public/vendor/` (no CDN needed).

## Free hosting on GitHub Pages

`.github/workflows/pages.yml` publishes the `public/` folder to GitHub Pages on every push to `main`.

1. GitHub Pages on a private repo needs GitHub Pro (free for students through the GitHub Student Developer Pack). Otherwise make the repo public.
2. In the repo, go to Settings → Pages and set **Source** to **GitHub Actions**.
3. Push to `main` (or run the workflow from the Actions tab). The site appears at `https://anthony-abumanneh.github.io/sd-food-insecurity-dashboard/`.

On Pages the map uses OpenStreetMap streets. The MapTiler basemap and the password protection need the Express server (Railway or similar).
