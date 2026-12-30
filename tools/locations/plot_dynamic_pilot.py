"""Plot coordinate support only; no source pixels or authoritative boundaries."""
import argparse,csv,json,math
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle
from pyproj import Transformer
ROOT=Path(__file__).resolve().parents[2]
def plot(run,output):
    nodes=json.loads((run/'nodes.json').read_text())['records'];by_id={r['node_id']:r for r in nodes};seed='ChIJMzhNVv5544kRqKx1Mlb1iLA'
    with (ROOT/'archive/pre_milestone_2026-11-30/visuals of steps/step2_places_table.csv').open() as f:place=next(r for r in csv.DictReader(f) if r['place_id']==seed)
    p=Transformer.from_crs(4326,26986,always_xy=True);x,y=p.transform(float(place['lng']),float(place['lat']));xy={r['node_id']:(r['x']-x,r['y']-y) for r in nodes};local={k:v for k,v in xy.items() if abs(v[0])<=550 and abs(v[1])<=550}
    geometry=next(r for r in json.loads((run/'geometry_only_memberships.json').read_text())['regions'] if seed in r['seed_ids']);dynamic=next(r for r in json.loads((run/'fixed_initial_prototypes_memberships.json').read_text())['regions'] if seed in r['seed_ids']);square={r['node_id'] for r in nodes if math.floor(r['x']/500)==math.floor(x/500) and math.floor(r['y']/500)==math.floor(y/500)}
    fig,axes=plt.subplots(1,3,figsize=(12,4.6),sharex=True,sharey=True)
    modes=[('Frozen 500 m-wide square',square),('Bounded geography only',set(geometry['member_ids'])),('Dynamic + retained fringe',set(dynamic['member_ids']))]
    for ax,(name,accepted) in zip(axes,modes):
        ax.scatter([v[0] for v in local.values()],[v[1] for v in local.values()],s=22,color='#c7cdd4',label='Other candidate coordinate',zorder=2)
        ax.scatter([xy[k][0] for k in accepted],[xy[k][1] for k in accepted],s=48,color='#15806a',label='Selected coordinate',zorder=3)
        ax.scatter([0],[0],marker='*',s=160,color='#263c71',label='Source anchor',zorder=5)
        ax.add_patch(Circle((0,0),250,fill=False,ls='--',lw=.9,color='#7e8795'));ax.add_patch(Circle((0,0),500,fill=False,ls=':',lw=.9,color='#7e8795'))
        if name.startswith('Frozen'):ax.add_patch(Rectangle((math.floor(x/500)*500-x,math.floor(y/500)*500-y),500,500,fill=False,ec='#263c71',lw=1.5))
        if name.startswith('Dynamic'):
            excluded=set(geometry['member_ids'])-accepted;ax.scatter([xy[k][0] for k in excluded],[xy[k][1] for k in excluded],s=90,facecolors='none',edgecolors='#cc6b2c',linewidths=2,label='Retained fringe',zorder=4)
        ax.set_title(name+'\n'+str(len(accepted))+' selected coordinates',fontsize=10);ax.set_aspect('equal');ax.set_xlim(-550,550);ax.set_ylim(-550,550);ax.grid(alpha=.15);ax.set_xlabel('Metres east of anchor')
    axes[0].set_ylabel('Metres north of anchor');fig.suptitle('MIT-area diagnostic: descriptor disagreement is not proof of a wrong setting',fontsize=12)
    handles,labels=axes[2].get_legend_handles_labels();fig.legend(handles,labels,loc='lower center',ncol=4,fontsize=8);fig.subplots_adjust(bottom=.18,top=.82,wspace=.12)
    output.parent.mkdir(parents=True,exist_ok=True);fig.savefig(output,dpi=180,bbox_inches='tight');plt.close(fig)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();plot(a.run,a.output)
