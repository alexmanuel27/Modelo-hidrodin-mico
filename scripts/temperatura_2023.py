"""Reproduce the exploratory, co-located 2023 winter comparison without network access."""
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from matplotlib.tri import Triangulation
from landsat_2023 import OUT, scenes
from landsat_termico import st_celsius, FRIA, BAHIA_BOX

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT/'resultados'
CASE = ROOT/'caso_2023' if (ROOT/'caso_2023').is_dir() else ROOT/'runs/termico_2023_v5'
MODEL = RESULT/'termico_2023/model_2023.npz'
START = datetime(2023,1,1,tzinfo=timezone.utc)


def write(name, rows):
    with (RESULT/name).open('w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def reference():
    sst = {}
    for fname in ['oisst_habana.csv','oisst_habana_2017_2025.csv']:
        with (ROOT/'datos/forzamiento/sst'/fname).open() as f:
            for r in csv.DictReader(f):
                if int(r['celdas'])>0:
                    sst[r['fecha']] = float(r['sst_C'])
    rows = []
    with (OUT.parent/'escenas_interior.csv').open() as f:
        for r in csv.DictReader(f):
            date = r['fecha']
            if int(r['mes']) not in FRIA or int(r['n_int200'])<30 or date not in sst:
                continue
            t = float(r['T_int200'])
            sea = (float(r['T_marA'])+float(r['T_marB']))/2
            rows.append(dict(date=date, scene=r['id'], bay_C=t, sea_C=sea, oisst_C=sst[date],
                             bay_minus_sea_C=t-sea, bay_minus_oisst_C=t-sst[date]))
    assert len(rows)==len(set(r['date'] for r in rows))
    print('Dates and medians using original Landsat sea boxes and OISST',len(rows),
          np.median([[r['bay_minus_sea_C'],r['bay_minus_oisst_C']] for r in rows],axis=0))
    write('winter_reference_v5.csv',sorted(rows,key=lambda x:x['date']))
    return sst


class Grid:
    def __init__(self):
        raw = [s.split() for s in (CASE/'hgrid.gr3').read_text().splitlines()]
        nf, nn = map(int,raw[1][:2])
        self.xy = np.array([s[1:3] for s in raw[2:2+nn]],float)
        self.tri = np.array([s[2:5] for s in raw[2+nn:2+nn+nf]],int)-1
        self.find = Triangulation(*self.xy.T,self.tri).get_trifinder()
        self.z = np.load(ROOT/'datos/conjunto/posproceso_malla.npz')['zona']
        self.bay = cKDTree(self.xy[self.z>0])
        ll = np.loadtxt(CASE/'hgrid.ll',skiprows=2,max_rows=nn)[self.z>0,1:3]
        # The whole 150 m buffer around bay nodes falls inside the original search box.
        assert (ll.min(0)>np.array(BAHIA_BOX[:2])+.002).all()
        assert (ll.max(0)<np.array(BAHIA_BOX[2:])-.002).all()
        self.wind = np.loadtxt(CASE/'windfactor.gr3',skiprows=2,max_rows=nn)[:,3]
        k = 2+nn+nf
        k += 2+int(raw[k][0])+int(raw[k+1][0])
        segments = []
        nland = int(raw[k][0])
        k += 2
        for _ in range(nland):
            n=int(raw[k][0])
            ids = [int(s[0])-1 for s in raw[k+1:k+n+1]]
            if int(raw[k][1]) == 1 and ids[0]!=ids[-1]:
                ids.append(ids[0])
            for a,b in zip(ids,ids[1:]):
                delta = self.xy[b]-self.xy[a]
                segments.append(np.linspace(self.xy[a],self.xy[b],1+int(np.ceil(np.linalg.norm(delta)/5))))
            k+=n+1
        self.coast = cKDTree(np.concatenate(segments))

    def pixels(self, scene, *, with_indices=False):
        with np.load(OUT/(scene['id']+'.npz')) as z:
            p = np.column_stack((z['east'],z['north']))
            t = st_celsius(z['dn'],z['qa'])
            utc = str(z['utc'])
        f = self.find(*p.T)
        keep = (f>=0) & np.isfinite(t)
        p, t, f = p[keep], t[keep], f[keep]
        ix = self.tri[f]
        nodes = self.xy[ix]
        jac = (nodes[:,1:] - nodes[:,:1]).transpose(0,2,1)
        w12 = np.linalg.solve(jac, (p-nodes[:,0])[...,None])[:,:,0]
        w = np.column_stack((1-w12.sum(axis=1), w12))
        assert np.min(w)>-1e-7
        np.testing.assert_allclose((nodes*w[:,:,None]).sum(1),p,atol=1.e-6,rtol=0)
        dist = self.coast.query(p)[0]
        r = np.linalg.norm(p-[361000.,2560900.],axis=1)
        sea = ((r>=2000)&(r<=3000)&(dist>1000)&(self.z[ix]==0).all(1)&(self.wind[ix]==1).all(1))
        bay = self.bay.query(p)[0] <= 150
        assert not np.any(sea & bay)
        values = utc, t, f, ix, w, dist, sea, bay
        return (*values, np.flatnonzero(keep)) if with_indices else values


def aligned(grid, scene, model):
    utc, t, f, ix, w, dist, sea, bay, keep = grid.pixels(scene, with_indices=True)
    m = None
    seconds = (datetime.fromisoformat(utc.replace('Z','+00:00'))-START).total_seconds()
    day = int(seconds//86400)+1
    if model is not None:
        times = model['time']
        i, = np.flatnonzero((times[:,0]<=seconds)&(times[:,1]>=seconds))
        lo, hi = times[i]
        assert hi-lo == 1800
        alpha = (seconds-lo)/(hi-lo)
        tw = model['temperature'][i].astype(float)
        node = (1-alpha)*tw[0]+alpha*tw[1]
        m = (node[ix]*w).sum(1)
        wet = ~model['dry'][i].any(axis=0)[f] & ~model['dry_node'][i].any(axis=0)[ix].any(1)
        bay &= wet
        sea &= wet
        assert np.isfinite(m[sea|bay]).all() and (abs(m[sea|bay])<60).all()
    return utc, day, t, m, dist, sea, bay, keep


def compare(grid, scene, sst, model=None):
    utc, day, t, m, dist, sea, bay, _ = aligned(grid, scene, model)
    for margin in (100,200,300):
        b = bay & (dist>margin)
        ok = b.sum()>=30 and sea.sum()>=200
        row = dict(scene=scene['id'],utc=utc,day=day,margin_m=margin,
                   n_bay=b.sum(),n_sea=sea.sum(),valid=int(ok))
        if not ok:
            print('Excluded',utc,margin,b.sum(),sea.sum())
        for label, series in [('landsat',t)]+([('model',m)] if model is not None else []):
            tb,ts = (np.median(series[k]) if ok else np.nan for k in (b,sea))
            row.update({label+'_bay_C':tb,label+'_sea_C':ts,label+'_contrast_C':tb-ts,
                        label+'_minus_OISST_C':tb-sst[scene['fecha']]})
        if model is not None:
            row.update(paired_difference_C=row['model_contrast_C']-row['landsat_contrast_C'])
        if margin == 200:
            print(utc, b.sum(), sea.sum(), 'observed',round(row['landsat_contrast_C'],3),
                  'model',round(row.get('model_contrast_C',np.nan),3))
        yield row


def summary(rows):
    for margin,skip,ref in [(200,0,'contrast'),(100,0,'contrast'),(300,0,'contrast'),
                            (200,20,'contrast'),(200,0,'minus_OISST')]:
        take = [r for r in rows if r['valid'] and r['margin_m']==margin and r['day']>skip]
        v = lambda key: np.array([r[key+'_C'] for r in take])
        ls, mo = v('landsat_'+ref), v('model_'+ref)
        yield dict(margin_m=margin,skip_days=skip,reference=ref,n=len(take),
                   landsat_C=np.median(ls),model_C=np.median(mo),paired_C=np.median(mo-ls),
                   landsat_positive=sum(ls>0),model_positive=sum(mo>0),opposite=sum(ls*mo<0),
                   model_lower=sum(mo<ls), bay_difference_C=np.median(v('model_bay')-v('landsat_bay')),
                   sea_difference_C=np.median(v('model_sea')-v('landsat_sea')))


def main(obs_only=False):
    sst = reference()
    grid = Grid()
    model = None
    if not obs_only:
        with np.load(MODEL) as z:
            model = dict(z)
        assert model['temperature'].shape == (10,2,4832)
        print('AGE maximum absolute difference, 720 times',
              np.max(abs(model['age_series']-model['age_reference'])))
        assert model['age_series'].shape == model['age_reference'].shape == (720,)
        np.testing.assert_allclose(model['age_series'],model['age_reference'],atol=1.e-6,rtol=0)
        np.testing.assert_allclose(model['mean_age'],model['reference_mean'],atol=.005,rtol=0)
    rows = [r for scene in scenes() for r in compare(grid,scene,sst,model)]
    if not obs_only:
        write('matched_2023.csv',rows)
        stats = list(summary(rows))
        write('matched_summary_2023.csv',stats)
        print(stats[0])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--observations-only',action='store_true')
    main(p.parse_args().observations_only)
