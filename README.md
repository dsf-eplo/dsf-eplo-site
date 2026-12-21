# dsf-eplo.org: site files

This repository holds the live files of dsf-eplo.org, the site of the EPLO Institute for the Digital Society and Future Public Law (DSF).

## Contents

- `site/`: the 145 files served on dsf-eplo.org as of 21 Dec 2026, after the site was rebuilt following the 18 Dec 2026 overwrite. Each file was downloaded from the live host and matches the SHA-256 in `tools/site-build/live_manifest.json`.
- `tools/site-guard/`: the daily read-only integrity check (`check_site_integrity.py`), which compares every live file with the manifest.
- `tools/site-build/`: the live manifest and the live/static check scripts.

## Rules

- The live site is changed only through the admin panel. Do not deploy from this repository with a folder sync (for example `aws s3 sync --delete`): that is how the site was overwritten on 9 Oct and 18 Dec 2026.
- When a page changes on the live site, update the file here and its hash in `live_manifest.json`.
- Old generator output (October build) must not be used to redeploy.
