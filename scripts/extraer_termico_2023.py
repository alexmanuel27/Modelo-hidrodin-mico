"""Reduce SCHISM outputs to brackets around the overpasses and check the age time series.

Usage: python extraer_termico_2023.py CASE DATA/MESH.npz CASE_REF DEST
For a smoke test append --days 1. The default checks all 120 days.
"""
import argparse
import datetime as dt
import json
from pathlib import Path
import numpy as np
from netCDF4 import Dataset

DAYS = (2, 10, 18, 26, 34, 42, 50, 58, 82, 90)
SAMPLE = 34  # 3 February, at 16 UTC
FIELDS = dict(temperature='degree_Celsius', salinity='1', AGE_1='d',
              horizontalVelX='m s-1', horizontalVelY='m s-1', zCoordinates='m')


def field(src, day, var, selector):
    with Dataset(src/f'{var}_{day}.nc') as ds:
        np.testing.assert_array_equal(ds['time'][:], ((day-1)*48+np.arange(1,49))*1800)
        x = ds[var][selector]
        assert not np.ma.getmaskarray(x).any() and np.isfinite(x).all(), (day,var)
        return x.data


def example(src, day, ds, dest, idx=31):
    """Single native 3-D instant, with grid geometry, units and mask."""
    with Dataset(dest/'snapshot_2023.nc','w') as dst:
        dst.title = 'Havana Bay thermal run. Selected model fields, no observations'
        dst.time_utc = (dt.datetime(2023,1,1)+dt.timedelta(seconds=int(ds['time'][idx]))).isoformat()+'Z'
        dst.crs = 'EPSG:32617'
        dst.level_order = 'bed to surface'
        dst.source = 'SCHISM 09f407e8, Havana Bay thermal case 2023'
        for name,n in [('node',4832),('face',8941),('vertex',3),('level',16)]:
            dst.createDimension(name,n)
        def put(name, data, dims, units):
            var = dst.createVariable(name, data.dtype, dims, zlib=True, complevel=5)
            var.units = units
            var[:] = data
            return var
        for key in ('x','y'):
            put(key, ds['SCHISM_hgrid_node_'+key][:], ('node',), 'm')
        tri = ds['SCHISM_hgrid_face_nodes'][:,:3].data - 1
        put('triangles',tri,('face','vertex'),'1').start_index = 0
        put('dryFlagElement',ds['dryFlagElement'][idx].astype('i1'),('face',),'1')
        put('dryFlagNode',ds['dryFlagNode'][idx].astype('i1'),('node',),'1')
        put('depth',ds['depth'][:],('node',),'m')
        put('elevation',ds['elevation'][idx],('node',),'m')
        for var, unit in FIELDS.items():
            put(var,field(src,day,var,idx),('node','level'),unit)


def extract(src, mesh, ref, dest, days=120):
    dest.mkdir(parents=True,exist_ok=True)
    mask = mesh['zona'] > 0
    area = mesh['area'][mask]
    times, temps, dry, drynode, series, ages, weights = [],[],[],[],[],[],[]
    for day in range(1,days+1):
        with Dataset(src/f'out2d_{day}.nc') as d:
            t = d['time'][:].data
            np.testing.assert_array_equal(t, ((day-1)*48+np.arange(1,49))*1800)
            assert d['time'].units.startswith('seconds since 2023-01-01')
            if day in DAYS:
                # 15:30 and 16:00 UTC. Index 0 is 00:30.
                times.append(t[30:32])
                temps.append(field(src,day,'temperature',np.s_[30:32,:,-1]))
                dry.append(d['dryFlagElement'][30:32].astype(bool).data)
                drynode.append(d['dryFlagNode'][30:32].astype(bool).data)
            if day == SAMPLE:
                example(src,day,d,dest)
            subset = np.s_[7::8]
            vol = np.maximum(d['depth'][:].data[None,:] + d['elevation'][subset].data,0)[:,mask]*area
            age = field(src,day,'AGE_1',subset).mean(2)[:,mask]
            series.extend(np.sum(age*vol,axis=1)/np.sum(vol,axis=1))
            if day>90:
                ages.append(age)
                weights.append(vol)
    with np.load(ref/'resumen.npz') as data:
        original = data['serie_bahia'][:days*6]
    error = np.max(np.abs(np.array(series)-original))
    print('Maximum four-hourly water age difference (d)',error)
    if days != 120:
        return
    assert (src.parent/'COMPLETE').exists()
    mean_age = np.average(np.concatenate(ages).mean(0),weights=np.concatenate(weights).mean(0))
    target = json.loads((ref/'resumen.json').read_text())['edad_media_d_bahia']
    print('Days 91-120, repeat and original (d)', mean_age, target)
    np.savez_compressed(dest/'model_2023.npz', time=np.array(times), temperature=np.array(temps),
                        dry=np.array(dry), dry_node=np.array(drynode), age_series=np.array(series),
                        age_reference=original, mean_age=mean_age, reference_mean=target)
    np.testing.assert_allclose(mean_age,target,atol=.005,rtol=0)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for key in ('case','mesh','reference','dest'):
        p.add_argument(key,type=Path)
    p.add_argument('--days',type=int,default=120)
    a = p.parse_args()
    extract(a.case,np.load(a.mesh),a.reference,a.dest,a.days)
