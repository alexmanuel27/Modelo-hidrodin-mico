"""Areas with paired temperatures and scene-level contrasts. Source: temperatura_2023.py."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from temperatura_2023 import ROOT, RESULT, Grid, MODEL, scenes

def main():
    with (RESULT/'matched_2023.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if r['margin_m']=='200' and r['valid']=='1']
    assert len(rows)==10
    dates=[r['utc'][:10] for r in rows]
    labels=[s[8:10]+' '+['Jan','Feb','Mar'][int(s[5:7])-1] for s in dates]
    obs,sim=(np.array([float(r[k+'_contrast_C']) for r in rows]) for k in ('landsat','model'))
    grid=Grid()
    offsets=np.array([361000.,2560900.])
    xy=(grid.xy-offsets)/1000
    plt.rcParams.update({'font.size':7.3,'axes.linewidth':.6,'pdf.fonttype':42,
                         'xtick.major.size':2,'ytick.major.size':2})
    fig,(a,b)=plt.subplots(1,2,figsize=(7.22,2.77),gridspec_kw={'width_ratios':[1.05,1.05]})
    fig.subplots_adjust(left=.075,bottom=.18,right=.985,top=.88,wspace=.31)
    a.set_aspect('equal')
    a.tripcolor(*xy.T,grid.tri,facecolors=np.zeros(len(grid.tri)),cmap='Blues',vmin=-.12,vmax=1,
                edgecolors='none',rasterized=True)
    coast=(grid.coast.data-offsets)/1000
    a.scatter(*coast.T,s=.18,linewidths=0,color='#688595',rasterized=True)
    # Union of actual valid pixel locations. Use first instance of each coordinate.
    points={'Bay':set(),'Sea':set()}
    with np.load(MODEL) as model:
        for i,s in enumerate(scenes()):
            utc,t,f,ix,w,dist,sea,bay=grid.pixels(s)
            wet=~model['dry'][i].any(axis=0)[f] & ~model['dry_node'][i].any(axis=0)[ix].any(1)
            assert utc==rows[i]['utc']
            for name,mask in [('Sea',sea&wet),('Bay',bay&wet&(dist>200))]:
                assert int(rows[i]['n_'+name.lower()])==int(mask.sum())
                coords=(grid.xy[ix[mask]]*w[mask,:,None]).sum(1)
                points[name].update(map(tuple,np.rint(coords).astype(int)))
    for k,color in [('Sea','#246996'),('Bay','#ae4d08')]:
        x=(np.array(sorted(points[k]))-offsets)/1000
        a.scatter(*x.T,s=.8,marker='s',linewidth=0,color=color,rasterized=True)
    a.text(-3.85,2.6,'Sea',color='#164f73',weight='bold')
    a.text(3.35,-3.65,'Bay',color='#8e3c04',weight='bold')
    a.plot(0,0,'+',color='k',ms=4,mew=.7)
    a.text(-.18,-.34,'Mouth',ha='right')
    a.set(xlim=(-5.1,5.1),ylim=(-4.6,5.1),xticks=[-4,-2,0,2,4],yticks=[-4,-2,0,2,4],
          xlabel='East of mouth (km)',ylabel='North of mouth (km)')
    a.set_title('(a) Matched water pixels',loc='left',size=8,weight='bold')
    y=np.arange(len(rows))[::-1]
    b.axvline(0,color='#475569',lw=.8,ls='--')
    b.hlines(y,obs,sim,color='#9aa9b2',lw=1.15)
    b.scatter(obs,y,label='Landsat',s=20,marker='o',color='#136f66',zorder=4)
    b.scatter(sim,y,label='SCHISM',s=20,marker='D',color='#9a3412',zorder=3)
    b.set(yticks=y,yticklabels=labels,ylim=(-.65,len(rows)+.82),xlabel='Bay minus sea temperature (°C)')
    b.set_title('(b) Overpasses in 2023',loc='left',size=8,weight='bold')
    b.legend(loc='upper left',frameon=False,ncol=2,fontsize=7,borderaxespad=.12,
             columnspacing=1.1,handletextpad=.3)
    for ax in (a,b):
        ax.spines[['top','right']].set_visible(False)
    out=ROOT/'docs/figuras/articulo'
    fig.savefig(out/'fig_matched_2023.pdf',dpi=420)
    fig.savefig(out/'fig_matched_2023.png',dpi=300)
    plt.close(fig)


if __name__=='__main__':
    main()
