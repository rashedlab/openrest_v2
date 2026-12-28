# OpenRest survey-target data (separate from verified data)

Compiled 2026-12-28. This is a survey queue of real documented sites, not an approved resting facility dataset. No Google imagery or derived geographic data are used. Candidate existence/current access/seat capacity/condition have not been independently verified. No photographs or source prose are reproduced. Only factual place names and location descriptions are recorded. Unknown coordinates remain null; map displays only positions with sources. A building/landmark point is not a seat point, and should not be used to establish accessibility or navigation to a precise seat. Record actual GPS and measurements independently, rather than copying any candidate coordinates or attributes.

| IDs | Evidence of potential seating | Source |
|---|---|---|
| KOBE-P01–P06 | Six parklets listed by the city (page updated 2025-02-21) | https://www.city.kobe.lg.jp/a83166/kobeparklet.html |
| KOBE-W01–W03 | Three KOBE WOOD installations (announced 2026-09-03), one may require visitor registration | https://www.city.kobe.lg.jp/a36279/926306357387.html |
| KOBE-M01 | East exit plaza seating | https://www.city.kobe.lg.jp/a55197/kobe_vision_jrmotomachiekimae.html |
| OSM-1911042192 | Mapped bench / memorial in Nagata, not confirmed usable seating | https://mapcarta.com/ja/N1911042192 (OSM node reference https://www.openstreetmap.org/node/1911042192; direct node unavailable during compilation) |

Landmark coordinates: museum Q3330666, Hankyu Q11270319 and City Hall Q3198121 on Wikidata (CC0). Municipality data is not copied from Google Maps linked by the parklet page. For museum coordinates cross-check https://world-art-galleries.com/en/galeries/kobe-city-museum/ and https://www.wikidata.org/wiki/Q3330666. Original city pages have their own terms; this dataset records factual survey leads, and does not redistribute original media or text. OSM candidates are separate under https://opendatacommons.org/licenses/odbl/1-0/ — © OpenStreetMap contributors https://www.openstreetmap.org/copyright. A refresh with `tools/import_osm.py` replaces this layer. Do not include these candidates in `openrest.json` (CC BY). Do not claim OSM-derived points as independently measured. Only independently surveyed and approved observations enter public verified data and RDF. The source target ID remains in private records.

Street View restrictions: https://developers.google.com/maps/documentation/streetview/policies and https://about.google/brand-resource-center/products-and-services/geo-guidelines/ . Mapillary policy reference: https://help.mapillary.com/hc/en-us/articles/115001777705-OpenStreetMap-compatibility . A future optional Mapillary workflow needs a separate license review; no Mapillary scraping or inference is included.
