# MarperWorld dataset V1

This directory contains the reproducible inventory and curation data for MarperWorld.

- `image_inventory.jsonl`: one record per repository image, including source, dimensions, format, alpha channel, SHA-256 and curation state.
- `image_inventory_summary.json`: counts, exact duplicate groups and technical problems.
- `contact_sheets/`: contact sheets partitioned by source group and asset category.
- `../marper_preference_v1/`: first human-curated positive/negative/review set.

Run `python scripts/audit_marperworld_assets.py` to rebuild. Automated metadata is not visual approval: images without a human visual label remain unreviewed and excluded from positive training.
