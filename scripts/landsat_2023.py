"""Re-extract native Landsat water pixels inside the 2023 SCHISM grid. No signed links saved."""
from pathlib import Path
import csv
import time
import numpy as np
from landsat_termico import st_celsius

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'datos/landsat/termico_2023'
items = 'https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l2/items/'


def scenes():
    with (OUT.parent/'escenas_interior.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if '2023-01-01' <= r['fecha'] < '2023-04-01'
                and int(r['n_int200']) >= 30]
    assert len(rows) == len(set(r['fecha'] for r in rows)) == 10
    return sorted(rows, key=lambda r: r['fecha'])


def extract(r):
    import rasterio
    import planetary_computer as pc
    import requests
    from rasterio.windows import from_bounds, Window
    response = requests.get(items+r['id'], timeout=45)
    response.raise_for_status()
    item = response.json()
    utc = item['properties']['datetime']
    assert item['id'] == r['id'] and utc[:10] == r['fecha']
    urls = [pc.sign(item['assets'][key]['href']) for key in ('lwir11', 'qa_pixel')]
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_TIMEOUT='45',
                      GDAL_HTTP_MAX_RETRY='2', CPL_LOG='/dev/null'):
        with rasterio.open(urls[0]) as a, rasterio.open(urls[1]) as b:
            assert a.transform == b.transform and a.crs == b.crs and a.crs.to_epsg() == 32617
            w = from_bounds(357500,2556000,366500,2564500,a.transform)
            w = Window(int(w.col_off),int(w.row_off),int(w.width)+2,int(w.height)+2)
            dn, qa = a.read(1,window=w), b.read(1,window=w)
            y,x = np.where(np.isfinite(st_celsius(dn,qa)))
            e,n = a.window_transform(w)*(x+.5,y+.5)
            assert a.res == (30,30)
    path = OUT/(r['id']+'.npz')
    np.savez_compressed(path, utc=utc, east=e, north=n, dn=dn[y,x], qa=qa[y,x])
    print(r['id'], utc, len(e), flush=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True, parents=True)
    for r in scenes():
        if (OUT/(r['id']+'.npz')).exists():
            continue
        for retry in range(3):
            try:
                extract(r)
                break
            except Exception as exc:
                print(r['id'], type(exc).__name__, 'line', exc.__traceback__.tb_next.tb_lineno,
                      flush=True)
                if retry == 2:
                    raise SystemExit('Unable to retrieve scene, retry later.')
                time.sleep(3)
