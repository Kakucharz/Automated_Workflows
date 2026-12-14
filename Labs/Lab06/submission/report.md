# Lab 06 investigation

Name and package version: Karolina, v. 1.0.0

## Common exercise

Expected requests, first-run attempts, second-run attempts: 
    - 6 expected requests; the first run created 6 attempts, the second run 0 (all six outputs were verified and reused).

Why six requests are not six acquisition dates:
    - there are three Sentinel-2 acquisitions (4, 5 and 10 June 2025), each processed for two AOIs (river and east). The two AOIs of one date share the same overpass and atmosphere, so they are not independent observations.

How a third input band enters the processing interface:
    - only the product declaration changes: add the band to required_bands (e.g. ("blue", "green", "swir16")) and use it in calculate. The band, plus scl, must be listed in the acquisition configuration and acquired. Planning (find_inputs) already looks up every declared band, preparation (prepare) already calibrates, masks and aligns every band in required_bands, and the runner passes them all to calculate and writes and verifies every declared output, so the runner needs no change. The changed declaration becomes part of request identity, so it is a new request.

Cloudy/clear river comparison: raw coverage, usable coverage, candidate water area:
    - 4 June: raw coverage 100%, usable 47.6%, candidate water 130000 m². 5 June: raw 100%, usable 99.4%, candidate water 231200 m². The difference is not evidence of a real change in water extent: on 4 June, SCL marked 5,819 pixels as thin cirrus, so half of the AOI was not observed, and water under the excluded pixels simply wasn’t counted. A fair comparison would restrict both dates to their common valid pixels, use the same threshold and grid, and consider conditions such as river level and the accuracy of the cloud mask.

What disabling cloud screening changed, and what this means scientifically:
    - with nodata_only, 4 June has 100% usable coverage instead of 47.6%, and 233600 m² of candidate water, because the cirrus pixels are now included. But they are still observed through thin cloud, which alters the reflectance. A large fraction of finite values only shows that numbers were computed, not that the observations are clear; scientific usefulness depends on what the pixels actually show.

Effect of changing the MNDWI threshold; request identity evidence: 
    - on 5 June, threshold 0.15 gives 181600 m² of candidate water instead of 231200 m² (about 21% less), because pixels with MNDWI between 0 and 0.15 (mixed shoreline pixels, wet surfaces) are no longer counted. It produced a new request: the threshold is a scientific parameter and part of the request identity. Both results are candidate classifications. To select or validate a threshold, I would compare it with an independent reference (e.g. high-resolution imagery or a mapped river outline), or choose it from the MNDWI distribution of known water and known land pixels.

QC policy change: assessment IDs before/after, and processing-attempt count:
    - for the 5 June river attempt assessment 3 (minimum valid fraction 0.5) accepted it; the stricter assessment with 0.995 rejected it (observed valid fraction 0.994). assess reported processing_attempts_started: 0, and the number of processing attempts stayed at 8 (6 demo + 1 unscreened + 1 threshold). The old attempts remain succeeded: execution status describes whether the calculation ran and its outputs were verified, which hasn’t changed. The QC assessment is a separate judgment about fitness for use, appended as a new row, while the earlier conclusion remains available.

Changing a QC threshold vs. changing a cloud-mask policy: 
    - a QC threshold is applied to measurements that already exist (the valid fraction stored with each attempt), so a new assessment can reuse the existing products without recomputing anything. A cloud-mask policy changes which pixels enter the calculation, and therefore the output pixels themselves, so it changes the scientific specification: it needs a different request and a new processing attempt.

One useful SQL query and what its actual output tells me:
    - query 3 (all assessments for one attempt) returned two rows for the 5 June river attempt: accepted at 0.5, then rejected at 0.995, with the identical observed valid fraction of 0.994. The product didn’t change; only the policy did. The history shows both conclusions, so a later reader can see why it was once accepted and is now rejected.

## My scientific product

Question and link to the science plan:
* When does winter oilseed rape flower in a farmed area south-east of Kazimierza Wielka in the 2024/25 season, and how large is the candidate flowering area at the peak compared with the stages before and after? See submission/science_plan.md. For organisational reasons I will be conducting my tests in the Polish area.

Exact commands for acquisition/registration, planning, processing, assessment and report:
```
python -m eo_processing search --bbox 20.50 50.21 20.56 50.25 --interval 2024-09-15T00:00:00Z/2024-11-15T23:59:59Z --max-items 50 --out work/search_autumn.json
python -m eo_processing search --bbox 20.50 50.21 20.56 50.25 --interval 2025-03-15T00:00:00Z/2025-06-30T23:59:59Z --max-items 50 --out work/search_spring.json
python -m eo_processing search --bbox 20.50 50.21 20.56 50.25 --interval 2025-07-01T00:00:00Z/2025-08-31T23:59:59Z --max-items 50 --out work/search_summer.json
python -m eo_processing acquire --config config/personal_acquisition.json --destination work/personal/inputs_v2
python -m eo_processing register --database work/personal/catalogue.sqlite --bundle work/personal/inputs_v2
python -m eo_processing plan --config config/personal_batch.json --out work/personal/batch.json
python -m eo_processing run --manifest work/personal/batch.json
python -m eo_processing assess --manifest work/personal/batch.json --minimum-valid-fraction 0.5
python -m eo_processing report --manifest work/personal/batch.json --out work/personal/report
python -m eo_processing plan --config config/personal_threshold045.json --out work/personal/batch_t045.json
python -m eo_processing run --manifest work/personal/batch_t045.json
python -m eo_processing report --manifest work/personal/batch_t045.json --out work/personal/report_t045
```

Input bundle: manifest path, source item IDs, band list, checksums and where the retained subset files can be accessed:
* work/personal/inputs_v2 (kept locally, not committed; 7 scenes, 60 555 299 network bytes in range reads). Collection sentinel-2-c1-l2a, tile 34UDA, AOI kazimierza_fields = [20.50, 50.21, 20.56, 50.25]. Items: S2B_T34UDA_20241010T094629_L2A, S2C_T34UDA_20250413T094240_L2A, S2B_T34UDA_20250428T094032_L2A, S2C_T34UDA_20250503T094649_L2A, S2C_T34UDA_20250612T094050_L2A, S2C_T34UDA_20250702T094650_L2A, S2A_T34UDA_20250813T094043_L2A. Bands: blue (B02), green (B03), red (B04), nir (B08), scl. Per-band SHA-256 checksums: recorded in the bundle manifest inside work/personal/inputs_v2 and in the catalogue (work/personal/catalogue.sqlite).

Extension path/version, configuration paths and frozen manifests:
* Extension extensions/rapeseed_ndyi.py, product rapeseed_ndyi version 1.0.0 (NDYI with an NDVI vegetation gate; outputs ndyi, ndvi, flowering). Configs: config/personal_acquisition.json, config/personal_batch.json (NDYI threshold 0.40), config/personal_threshold045.json (NDYI threshold 0.45). Manifests: work/personal/batch.json (batch-0e47a26b…), work/personal/batch_t045.json (batch-2188272d…), work/personal/batch_fresh.json.

Repeat/reuse evidence and changed-request evidence:
* First run of batch.json: 7 launched attempts, all complete. A repeated run: 0 launched attempts (outputs verified and reused).
* Fresh terminal: plan from the saved config/personal_batch.json reproduced the identical batch ID batch-0e47a26b…, and run launched 0 attempts, so the request is reproducible from the saved configuration without the notebook.
* Changed parameter: the same seven scenes with ndyi_threshold 0.45 produced a new batch (batch-2188272d…) and 7 new attempts, because the threshold is part of request identity. Its repeated run launched 0 attempts.

Independent check, expected result, measured result and interpretation:
* tests/test_rapeseed_ndyi.py (7 tests, all pass with the 13 shared tests): expected values are calculated by hand from the published equations, not with the product code: flowering rapeseed (blue 0.04, green 0.12, red 0.10, nir 0.40) gives NDYI 0.500 and NDVI 0.600 → flowering; green crop NDYI 0.333 → not flowering; bare soil NDYI 0.111 → not flowering; a yellow surface without vegetation NDYI 0.500 but NDVI 0.125 → rejected by the gate. The tests also check band order and sign, NaN for cloud-masked and zero-denominator pixels, class 0 as a real class, the threshold parameter, and None metrics when nothing is observed. These would catch a swapped band order, a missing mask or a wrong denominator.
* Independent threshold sweep on the saved rasters (located through the catalogue, outside the product code), fraction of observed pixels counted as flowering:

Date	>0.35	>0.40	>0.45	>0.50
2024-10-10	8.0%	2.8%	0.6%	0.1%
2025-04-13	8.2%	1.5%	0.2%	0.0%
2025-04-28	8.6%	3.8%	0.5%	0.0%
2025-05-03	11.0%	7.4%	2.5%	0.0%
2025-06-12	4.6%	0.7%	0.1%	0.0%
2025-07-02	4.9%	1.2%	0.2%	0.0%
2025-08-13	3.2%	0.6%	0.0%	0.0%

* Expected: a peak on the flowering date and low values on the other dates. Measured: the peak is on 3 May at every working threshold. At 0.35 all dates look "flowering" (green vegetation alone passes); at 0.50 no signal remains (in this AOI NDYI almost never exceeds 0.5, probably because 10 m pixels mix petals, leaves, soil and field edges). 0.45 gives the best contrast (about 4× between 3 May and the highest non-flowering date). 3. Visual reference: yellow fields were seen in true colour on 2025-05-03 in the Copernicus Browser, which is why the AOI was chosen. A plausible map does not prove the equation is correct; checks 1 and 2 test it.

Scientific finding, usable coverage and a suspected false detection or limitation:
* Usable coverage after SCL screening was 98.1–100% on all seven dates; all were accepted at a minimum valid fraction of 0.5. At threshold 0.40, candidate flowering rises from 1.5% (29 ha, 13 April) to 3.8% (71 ha, 28 April) and peaks at 7.4% (141 ha, 3 May), then falls to 0.7% (14 ha, June) and 0.6% (11 ha, August). The 90th-percentile NDYI is also highest on 3 May (0.365). Mean NDVI rises to 0.71 in June and falls to 0.53 after harvest, with a small dip at flowering (0.62 → 0.59), consistent with petals covering the leaves. Mean NDYI barely changes (0.21–0.27) because rapeseed covers only a small part of the ~1 900 ha AOI; the signal is in the tail and the area above the threshold. At threshold 0.45, 3 May keeps 2.5% while every other date drops to ≤ 0.6%; the signal on 28 April at 0.40 was mostly green vegetation, so flowering appears between 28 April and 3 May. Suspected false detections: 2.8% in October (probably autumn-yellow tree foliage, yellow but still vegetated) and 1.2% in July (ripening cereals). Raising the threshold to 0.45 removes most of them but also misses weaker, mixed flowering pixels: higher specificity, lower sensitivity. Without field boundaries or crop declarations the area is a candidate estimate, not a verified rapeseed area. 5–18 May 2025 was almost entirely cloudy, so the end of flowering and its duration are not observed.

Core verification result:
* python -m eo_processing check-core → "identical_to_class_release": true, "changed_files": []. All product-specific code is in extensions/rapeseed_ndyi.py and tests/test_rapeseed_ndyi.py, all configuration in config/; eo_processing/ was not changed.

Assistance used and how I verified it:
* I used an AI assistant to explain the package, draft the extension, the tests, the configurations and parts of this report, suggest scene selection rules and write the threshold-sweep code. I verified it by running the shared and my own tests, check-core, the batch runs and repeats, and by comparing the product metrics with the independent sweep and with true-colour imagery. Corrected or rejected suggestions: the first suggested AOI (near Proszowice) was rejected after I checked the imagery and found more yellow fields south-east of Kazimierza Wielka; the provisional threshold 0.4 was not taken as given but tested against the sweep, which showed false detections in October and July.

## Optional debugging clinic

Why the file existed even though the real attempt failed:

My file mode correction, and why it preserves existing bytes:

Verification result, and why the main core still matches the release:

Why the original runner correction needed new manifests while this exercise does not:
