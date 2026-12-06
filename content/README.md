# Search content maintenance

The published site is static HTML in `dist`. The generators run locally with Python 3 and Pillow. No generator is required at request time.

Rebuild in this order from the repository root:

```sh
python scripts/build-search-pages.py
python scripts/build-municipalities.py
python scripts/finalize-seo.py
```

Edit service and guide content in `content/search-pages.json`, regional content in `content/regions.json`, and municipality names in `content/municipalities.json`. Municipality data reflects the official 2025 mergers and was checked on 6 December 2026. All 285 municipalities remain in the province directories. Never invent local offices, jobs, reviews or product certifications.

The generated pages contain their full text and links without JavaScript. New guides should answer a distinct customer question and link back to relevant services. Product-dependent timing and suitability require a project assessment. Manufacturer sources are linked where used.

`finalize-seo.py` aligns metadata and structured page information, enriches the sitemap with existing portfolio images and creates a branded 404 page. `wrangler.jsonc` explicitly uses 404 responses for unknown paths. Search Console submission and performance measurements are separate account operations and are not claimed by this build.
