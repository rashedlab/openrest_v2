# OpenRest Japan v2.0 — Integration verification

Release date: 2026-12-28 (JST). Software integration release; not a claim of field-survey or AI accuracy validation.

## Executed checks

| Check | Result |
|---|---|
| Dataset Python unit tests | 10/10 passed |
| Ontology Python unit tests | 12/12 passed |
| AI Python unit tests | 13/13 passed; mocked inference |
| Integration scenario (`tests/integration.py`) | Passed: synthetic Collector-format ZIP → private review → mocked AI → confirmed correction → fresh review → approval → synchronized Dataset and RDF release. Pending observations excluded; survey target ID and private files excluded from public outputs; measured height retained. |
| Canonical bundled data and RDF (`tools/release.py verify`) | Passed: identical source release ID, facility identifiers, file hashes, CSV/JSON/GeoJSON agreement, quality report, isomorphic RDF serializations, and RDF graph regenerated from canonical JSON. |
| Asset/source checks (`tests/check_assets.py`) | Passed: 16 JavaScript syntax checks, shared asset hashes, matching Dataset/Ontology JSON schemas, local HTML links, offline OSM import with restricted-access exclusion, seed counts and separation. |
| Chromium fixture test (`tests/browser_fixture.py`) | Seven pages rendered at 390px mobile width, no horizontal overflow or uncaught page exceptions, bilingual toggle and navigation, correct seed and verified counts, map demo filtering, collector defaults, and seed-to-collector link. |

All integration records are synthetic and temporary. None are included in the public snapshot. The bundled verified dataset has zero facilities; seed files contain eleven source-linked, unverified survey targets (four locations with coordinates, seven with location descriptions only).

## Remaining deployment checks

- The browser environment blocked real navigation (including local HTTP). The Chromium checks inline production page code and use fixture fetch/storage; they are not live hosting, camera, GPS, offline persistence, actual map tile, or end-to-end iPhone tests. Test those on the deployed sites. The shared header and CSS were checked at mobile width; broader accessibility and device usability remain to be evaluated.
- Full independent pySHACL validation could not run because pySHACL was unavailable. The RDF tests use the project's limited local checks. Install the ontology requirements and use `tools/release.py build` without `--local-only` for production publication.
- Actual Ollama/Qwen inference, GPU performance and accuracy are untested. Test with independently verified field photographs. AI suggestions always require human review.
- Live Overpass import was blocked; offline parsing/filtering was tested. The included OSM lead is a source-linked mapped object, not a verified current observation.
- GitHub deployment, cross-repository live fetches, HTTPS service-worker upgrades, optional Supabase authentication/storage, and actual phone capture/export need deployment tests. No repository was modified remotely.
- Seed coordinates include approximate landmark locations, not surveyed bench positions. Do not use candidate data for accessible navigation. No Google Street View imagery was extracted.

## Reproduce locally

From the integrated project root, with Python, Node, the ontology dependencies and (for browser fixtures) BeautifulSoup/Playwright/Chromium installed:

```sh
(cd openrest-dataset && python3 -m unittest discover -s tests -q)
(cd openrest-ontology && python3 -m unittest discover -s tests -q)
(cd openrest-ai && python3 -m unittest discover -s tests -q)
python3 tests/check_assets.py
python3 tests/integration.py
python3 tools/release.py verify
python3 tests/browser_fixture.py
```

The browser fixture script currently uses the Linux Chromium path `/usr/bin/chromium`; adjust it for a different installation. It is a fixture test, not a substitute for deployment testing. See README.md for migration and field pilot checks.
