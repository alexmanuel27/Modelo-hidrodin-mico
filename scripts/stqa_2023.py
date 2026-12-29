"""Exploratory Landsat uncertainty checks, one contrast per matched overpass."""
import csv
import numpy as np
from temperatura_2023 import Grid, MODEL, RESULT, aligned, scenes, write
from landsat_stqa_2023 import OUT, QUALITY, digest

FILTERS = ('original', '1.0 K', '1.5 K', '2.0 K', 'regional median')


def assess(grid, model, scene, primary):
    utc, _, sat, sim, dist, sea, bay, index = aligned(grid, scene, model)
    bay &= dist > 200
    fname = scene['id'] + '.npz'
    with np.load(QUALITY / fname) as q:
        assert str(q['source_sha256']) == digest(OUT / fname)
        assert str(q['utc']) == utc == primary['utc'] and str(q['scene']) == scene['id']
        raw = q['st_qa'][index]
        quality = np.where((raw == q['nodata']) | (raw < 0), np.nan, raw*q['scale_K'])
        cloud = float(q['cloud_cover'])
    assert bay.sum() == int(primary['n_bay']) and sea.sum() == int(primary['n_sea'])
    qb, qs = (float(np.nanmedian(quality[s])) for s in (bay, sea))
    missing = [int(np.sum(~np.isfinite(quality[s]))) for s in (bay, sea)]
    base = dict(date=utc[:10], scene=scene['id'], cloud_cover_pct=cloud,
                bay_median_K=qb, sea_median_K=qs, bay_missing=missing[0], sea_missing=missing[1])
    # Test opposing spatially coherent perturbations, not a probability model.
    lower, upper = [np.median((sat + sign*quality)[bay]) - np.median((sat - sign*quality)[sea])
                    for sign in (-1, 1)] if not any(missing) else ('', '')
    original = float(primary['paired_difference_C'])
    for name in FILTERS:
        b, s = bay, sea
        if name != 'original':
            limits = (qb, qs) if name == 'regional median' else [float(name.split()[0])]*2
            b, s = bay & (quality <= limits[0]), sea & (quality <= limits[1])
        valid = b.sum() >= 30 and s.sum() >= 200
        a, m = [float(np.median(v[b])-np.median(v[s])) for v in (sat, sim)] if valid else ('','')
        if name == 'original':
            np.testing.assert_allclose([a,m,m-a], [float(primary[k]) for k in
                ('landsat_contrast_C','model_contrast_C','paired_difference_C')], rtol=0, atol=1e-8)
        yield dict(**base, selection=name, n_bay=int(b.sum()), n_sea=int(s.sum()), valid=int(valid),
                   landsat_C=a, model_C=m, paired_C=m-a if valid else '',
                   original_paired_C=original, adverse_C=lower if name=='original' else '',
                   reverse_C=upper if name=='original' else '', leave_one_out_C='')


def aggregate(rows, name):
    good = [r for r in rows if r['selection'] == name and r['valid']]
    med = lambda key: float(np.median([r[key] for r in good])) if good else ''
    return dict(selection=name, n=len(good), landsat_C=med('landsat_C'), model_C=med('model_C'),
                paired_C=med('paired_C'), original_same_dates_C=med('original_paired_C'),
                landsat_positive=sum(r['landsat_C']>0 for r in good),
                model_positive=sum(r['model_C']>0 for r in good),
                opposite=sum(r['model_C']*r['landsat_C']<0 for r in good),
                model_lower=sum(r['paired_C']<0 for r in good))


def main():
    grid = Grid()
    with (RESULT/'matched_2023.csv').open() as f:
        primary = {r['scene']:r for r in csv.DictReader(f) if r['valid']=='1' and r['margin_m']=='200'}
    assert len(primary) == 10
    with np.load(MODEL) as z:
        model = dict(z)
    rows = [r for scene in scenes() for r in assess(grid,model,scene,primary[scene['id']])]
    all_dates = [r for r in rows if r['selection']=='original']
    for row in all_dates:
        row['leave_one_out_C'] = np.median([r['paired_C'] for r in all_dates if r['date']!=row['date']])
    summary = [aggregate(rows, name) for name in FILTERS]
    write('stqa_2023.csv', rows)
    write('stqa_summary_2023.csv', summary)
    complete = [r for r in all_dates if r['adverse_C']!='']
    print('Dates with full ST_QA, warmer bay after adverse perturbation, still above model:',
          len(complete), sum(r['adverse_C']>0 for r in complete),
          sum(r['adverse_C']>r['model_C'] for r in complete))
    for k in ('bay_median_K', 'sea_median_K','leave_one_out_C','paired_C'):
        print(k, np.percentile([r[k] for r in all_dates],[0,50,100]))


if __name__ == '__main__':
    main()
