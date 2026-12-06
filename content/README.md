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

## Municipality and service pages

Every current Flemish municipality has a real route at `/{house}/gemeenten/{municipality}/` and a route for each confirmed service underneath it. `src/local-worker.mjs` renders full HTML on the server, including canonical URLs, breadcrumbs, relevant Service data, local enquiry links and all service information. There are no invented offices or local portfolio claims. Shared service information is deliberately factual and consistent. Do not promise indexing or rankings for every route.

After the three static build steps above, run:

```sh
python scripts/prepare-local-pages.py
node scripts/validate-local-pages.mjs
python scripts/validate-seo.py
```

The preparation step compiles current source data and the existing design into `src/local-data.mjs`, updates municipality links and maintains the existing sitemap. Commit this generated module with the source files. Wrangler bundles the Worker automatically during the normal deployment, without a separate custom build hook. Existing pages and assets retain static delivery. The local sitemap is served at `/sitemap-gemeenten.xml` and is listed in robots.txt. Unknown municipalities or services return 404. Previous city-region URLs redirect to their municipality page, while province pages and Nevele stay available.

For local visual QA only, `node scripts/validate-local-pages.mjs --preview` writes three static snapshots. Delete those snapshots under `dist/{house}/gemeenten/` before packaging. They are not the production implementation.
