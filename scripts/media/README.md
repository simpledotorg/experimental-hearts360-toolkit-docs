# Docs media capture scripts (HEARTS360 0.8.0)

Re-run these each release to rebuild every picture and video in `../media/`. Python 3 with Playwright (Chrome channel), ffmpeg, Pillow, Docker.

Test node: central node on http://localhost:3321 (admin / admin, local test default), containers `h080-central-pg`, `h080-sftp`,
`h080-central-importer`, `h080-central-grafana`, folder `$H360_TEST_NODE/` (`reset-test-node.sh`,
`mapping.yaml`, `SFTP folder`, `branding`). Set the image tag `T=` in `reset-test-node.sh` to the build to document first.
Screenshots: 1440x900, device scale factor 2, cropped to the panel. Videos: 1280x720, no sound, H.264 mp4, under 40 s.

| Script | What it does | Shots |
| --- | --- | --- |
| `lib.py` | Shared helpers (login, real Force import button, crops, recording, zip edits). Not run directly. | |
| `build_neutral_kit.py` | Builds `kit-neutral/` (scenario kit with neutral place names) from `build_kit_original.py` + `kit-template/`. Run first. | |
| `02_happy_flow.py [shots viewer video]` | Happy-flow files (fixed leaf zips), then the cascade, monitoring, tree, access-denied shots and the drill-down video. | cascades-overview, cascades-pair, cascade-screening, cascade-treatment, location-tree, monitoring-overview, faq-received-row, force-import-button, monitoring-pause-switch, purge-source, faq-access-denied, cascades-drill-down |
| `03_scenarios_a.py setup` then `shots` | Resets the node, loads kit Batch 1, imports, then shoots the scenario rows and cascades. | monitoring-failed-rows, restricted-warning-row, mapping-conflict-row, cascade-no-data, faq-prevalence-fraction, mapping-ministry-names |
| `03_scenarios_b.py refused errors dup walk after` | Videos and edits on Batch 1 (needs `setup` first). Walkthrough uses the published order: purge, add rule, Force import. | refused-file-to-received, error-with-line-numbers, faq-ref-month-error, faq-duplicate-name, mapping-walkthrough, (before/after crops) |
| `03_scenarios_c.py` | Batch 2 (latest month only) and Batch 3 (broken mapping.yaml), joins the before/after images. Run after b. | faq-last-month-only, mapping-duplicate-before-after, monitoring-broken-yaml |
| `03_scenarios_d.py` | Zero versus blank experiment (identical graphs on 8d54b8f, so no image is kept). | none |
| `04_branding.py` | Branding folder, restart, login before/after, video, top-left corner. Leaves branding empty. | branding-login-before/after, branding-before-after, branding-top-left, branding-walkthrough |
| `05_misc.py` | mapping-find-id (rendered from the kit files); crops the reused leaf dashboard. | mapping-find-id, leaf-dashboard |
| `06_verify.py [b3 b4 b5 b6 b8 v2 v5]` | Behaviour checks for `../verify-final-build.md`; writes `_tmp/verify-results.json`. | |
| `07_restore_happy.py` | Leaves the node on the happy-flow data with the original zips. | |
| `08_manifest.py` | Writes `../media/manifest.json`. | |

Order for a full run: `build_neutral_kit.py`, `02_happy_flow.py`, `03_scenarios_a.py setup`, `03_scenarios_a.py shots`, `03_scenarios_b.py`,
`03_scenarios_c.py`, `04_branding.py`, `05_misc.py`, `06_verify.py`, `07_restore_happy.py`, `08_manifest.py`.

Neutral names: happy flow uses Province A/B, District A1.., Clinic A1-1... The scenario kit uses one province per scenario:
C S01, D S02, E S03, F S04, G S05, H S07A, I S07B, J S08, K S09, L S11, M S12, N S13, O S14, P S15, Q S16 (District C1, Clinic C1-1, ...).
Ministry spellings are capitals ("DISTRICT E1").

Notes
- The happy-flow leaf zips now come from `fixed-leaf-zips/` (exporter fix); 02_happy_flow.py uses them when present. `lib.make_full_leaf()` is the older workaround that added the two missing leaf keys and is only a fallback.
- Elements are found by Grafana `data-testid` values and the monitoring table classes `h3ds-table`, `h3ds-key`; if a dashboard is redesigned, adjust `lib.py`.
- Force import waits until the run log stops growing; if the files did not change, no run is written and the wait ends after `nochange` seconds.
