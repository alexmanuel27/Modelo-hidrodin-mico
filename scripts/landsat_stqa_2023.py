"""Fetch ST_QA on archived 2023 water-pixel centres. No signed URLs are stored."""
from datetime import datetime
import hashlib
from pathlib import Path
import time
import numpy as np
from landsat_2023 import OUT, items, scenes

QUALITY = OUT.parent / 'stqa_2023'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(row, destination):
    import rasterio
    from rasterio.windows import Window
    import planetary_computer as pc
    import requests

    scene = row['id']
    src = OUT / (scene + '.npz')
    response = requests.get(items + scene, timeout=50)
    response.raise_for_status()
    item = response.json()
    assert item['id'] == scene
    asset = item['assets']['qa']
    band = asset['raster:bands'][0]
    assert asset['href'].split('?')[0].endswith('_ST_QA.TIF')
    assert band['unit'].lower() == 'kelvin' and band['scale'] == 0.01 and band['nodata'] == -9999
    cloud = float(item['properties']['eo:cloud_cover'])
    assert cloud < 40
    with np.load(src) as z:
        east, north, utc = z['east'], z['north'], str(z['utc'])
    assert datetime.fromisoformat(utc) == datetime.fromisoformat(item['properties']['datetime'])
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_TIMEOUT='50',
                      GDAL_HTTP_MAX_RETRY='2', CPL_LOG='/dev/null'):
        with rasterio.open(pc.sign(asset['href'])) as ds:
            assert ds.crs.to_epsg() == 32617 and ds.res == (30, 30)
            rows, cols = (
                np.asarray(a, int) for a in rasterio.transform.rowcol(ds.transform, east, north))
            x, y = ds.transform * (cols + .5, rows + .5)
            np.testing.assert_allclose(x, east, rtol=0, atol=1e-6)
            np.testing.assert_allclose(y, north, rtol=0, atol=1e-6)
            r, c = rows.min(), cols.min()
            assert r >= 0 and c >= 0 and max(cols) < ds.width and max(rows) < ds.height
            window = Window(c, r, int(np.ptp(cols))+1, int(np.ptp(rows))+1)
            raw = ds.read(1, window=window)[rows-r, cols-c]
    assert raw.shape == east.shape and raw.dtype == np.int16
    assert np.all((raw >= 0) | (raw == -9999))
    np.savez_compressed(destination, st_qa=raw, scale_K=band['scale'], nodata=band['nodata'],
                        scene=scene, utc=utc, cloud_cover=cloud, source_sha256=digest(src))


if __name__ == '__main__':
    QUALITY.mkdir(exist_ok=True, parents=True)
    for row in scenes():
        path = QUALITY / (row['id'] + '.npz')
        if path.exists():
            with np.load(path) as a:
                assert str(a['source_sha256']) == digest(OUT / path.name)
            continue
        for attempt in range(3):
            try:
                extract(row, path)
                print('Retrieved', row['fecha'], flush=True)
                break
            except Exception as exc:
                import traceback
                print(row['fecha'], type(exc).__name__, traceback.extract_tb(exc.__traceback__)[0].lineno,
                      traceback.extract_tb(exc.__traceback__)[1].lineno if exc.__traceback__.tb_next else '',flush=True)
                if attempt == 2 or isinstance(exc, AssertionError):
                    raise SystemExit('ST_QA retrieval failed. Check source metadata or network.')
                time.sleep(3)
