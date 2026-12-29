# Additional V5 checks, 23 December 2026

These are exploratory checks during revision. We already knew the results of the ten matched contrasts, the leave-one-date-out calculations, the window counts and the 2002 spatial comparison. We specified the quality checks below after inspecting the STAC band metadata and before reading ST_QA values. The original matched analysis remains primary.

## Surface temperature uncertainty

Use the USGS Landsat 8/9 Collection 2 Level-2 ST_QA band (Planetary Computer asset "qa", scale 0.01 K, fill -9999). Retrieve it on the grid of the archived ST_B10 and QA_PIXEL cell centres for the ten original overpasses. Check scene, time, coordinates and grid. Preserve the 200 m shore margin and the ocean reference, time and spatial interpolation, wet mask, and minimum of 30 bay and 200 sea pixels per overpass. Discard invalid quality values for the filters and report missing values.

1. Report the median ST_QA in the bay and at sea for each date. Recompute the contrast in both sources at exactly the retained locations using ST_QA at most 1.0, 1.5 and 2.0 K. These are exploratory quality cutoffs, not USGS significance levels. Report all cutoffs, retained dates, positive and opposite signs and the median paired difference. Compare filtered estimates with the unfiltered estimates on those same dates. Do not assign a sign to an empty subset.
2. Repeat each date with the lower half of ST_QA in each region (including ties at its median). This controls the quality ranking separately by region without fixing a common absolute threshold.
3. Stress test the sign against a spatially coherent perturbation. Subtract each cell's reported ST_QA from the satellite temperature inside and add it outside. Reverse the perturbation to get the upper contrast. Report how many lower contrasts remain positive and how many still exceed SCHISM. These deliberately adverse perturbations are neither statistical bounds nor confidence intervals. Do not divide uncertainty by the square root of the pixel count or assume independent pixel errors. Assess this test only for dates with complete quality data.
4. Retain the ten unfiltered differences and omit one date in turn. Use each date once. Neither individual pixels nor the ten omitted-date medians constitute independent replicates.

## Previously inspected model results

For the three windows of the 64 pairs count Atarés older than the channel and bay-mean age strictly over 14 days in each configuration, using the same four-hourly series as Table S3. Check agreement against the primary 30-day field summaries for the final counts. Compare Atarés minus channel from the final 30-day mean fields in the three 122-day experiments in dos2002. These are separate from the 10–20 December station salinity window and are not an independent 64-pair ensemble.
