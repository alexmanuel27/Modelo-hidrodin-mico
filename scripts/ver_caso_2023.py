"""Show a surface map and a 16-level profile from the supplied NetCDF snapshot."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.tri import Triangulation
import numpy as np
from netCDF4 import Dataset

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {'temperature':('Temperature','°C'), 'salinity':('Salinity',''),
          'AGE_1':('Age of labelled water','days'), 'horizontalVelX':('Eastward velocity','m/s'),
          'horizontalVelY':('Northward velocity','m/s')}


def plot(file, field, out, node):
    with Dataset(file) as ds:
        values = ds[field][:].data
        xy = np.column_stack((ds['x'][:],ds['y'][:]))
        z = ds['zCoordinates'][:].data
        dry = ds['dryFlagNode'][:].data.astype(bool)
        tri = Triangulation(*((xy-[361000.,2560900.])/1000).T,ds['triangles'][:].data)
        tri.set_mask(ds['dryFlagElement'][:].data.astype(bool))
        t = ds.time_utc
    if node is None:
        i = np.argmin(np.where(dry,np.inf,np.linalg.norm(xy-[362900,2559300],axis=1)))
    else:
        i = node-1
    if not 0<=i<len(xy) or dry[i]:
        raise ValueError('Choose a wet node by its 1-based SCHISM id')
    name,unit = FIELDS[field]
    label = name + (f' ({unit})' if unit else '')
    fig,(a,b) = plt.subplots(1,2,figsize=(9,5.4),gridspec_kw={'width_ratios':[1.8,1]},layout='constrained')
    im = a.tripcolor(tri, values[:,-1],shading='gouraud',cmap='viridis')
    a.scatter(tri.x[i],tri.y[i],s=40,facecolor='white',edgecolor='k')
    a.set(xlabel='East of the mouth (km)',ylabel='North of the mouth (km)',aspect='equal',
          title='Top model level')
    fig.colorbar(im,ax=a,shrink=.8,label=label)
    b.plot(values[i],z[i,-1]-z[i],'-o',color='#16638a',ms=4)
    b.invert_yaxis()
    b.grid(axis='y',alpha=.3)
    b.set(xlabel=label,ylabel='Depth below surface (m)',title=f'Profile at node {i+1}')
    fig.suptitle(f'Havana Bay    |    Thermal simulation    |    {t}')
    out.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(out,dpi=170)
    plt.close(fig)
    print(out)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--file',type=Path,default=ROOT/'resultados/termico_2023/snapshot_2023.nc')
    p.add_argument('--field',choices=list(FIELDS),default='temperature')
    p.add_argument('--node',type=int)
    p.add_argument('--out',type=Path,default=ROOT/'build/snapshot_2023.png')
    a = p.parse_args()
    plot(a.file,a.field,a.out,a.node)
