# Media capture scripts

These scripts take the screenshots and videos in `src/data/media.json` from a local HEARTS360 0.8.0 test central node. They drive the dashboard in a browser with Playwright and save each file under its media id, so a page that shows `<Shot id="cascades-overview" />` finds `cascades-overview.png`.

## What you need

- A test central node on the 0.8.0 release build, running with Docker on this computer. Never point the scripts at a live node, because they replace the uploaded files and `mapping.yaml` and press Force import.
- Python 3 with Playwright: `pip install playwright` and then `playwright install chromium`.
- `ffmpeg`, to turn the browser recordings into H.264 mp4 files.

## Settings

The scripts read these environment variables. The defaults suit the test node used for the 0.8.0 docs.

| Variable | What it is | Default |
| --- | --- | --- |
| `H360_NODE_URL` | The address of the test node's dashboard | `http://localhost:3321` |
| `H360_TEST_NODE` | The test node's folder, which holds `SFTP folder` and `mapping.yaml` | `scripts/media/test-node` |
| `H360_HAPPY_FLOW` | The 0.8.0 happy-flow kit, with its Step 1, Step 2 and Step 3 folders | `scripts/media/happy-flow` |
| `H360_PG_CONTAINER` | The name of the test node's database container | `h080-central-pg` |
| `H360_MEDIA_OUT` | Where the captured files are written | `scripts/media/out` |

The scripts sign in with the test node's default user, `admin` with the password `admin`.

## The files

| File | What it does |
| --- | --- |
| `lib.py` | Shared helpers: upload files, press Force import, open a dashboard, clip a screenshot, record a video. |
| `build_kit_original.py` | Builds the 0.8.0 scenario test kit from `kit-template/ehr_template.zip`. |
| `build_neutral_kit.py` | Runs `build_kit_original.py` with neutral place names (Province C, District C1, Clinic C1-1 and so on) and writes `kit-neutral/`. Run it first. |
| `02_happy_flow.py` | Loads the happy-flow files and captures the cascades, the monitoring page, the location tree and the related shots. |

## Run

```sh
cd scripts/media
python3 -I build_neutral_kit.py
H360_TEST_NODE="<path to the test node>" H360_HAPPY_FLOW="<path to the happy-flow kit>" python3 02_happy_flow.py
```

Then copy the results into the site and build:

```sh
cp out/*.png ../../src/assets/media/
cp out/*.mp4 ../../public/media/
cd ../.. && npm run build
```

The build log lists any media id that still has no file, as `[media] missing image: <id>` or `[media] missing video: <id>`.
