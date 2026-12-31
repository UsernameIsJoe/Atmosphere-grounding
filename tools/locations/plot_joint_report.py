"""Render P2 report figures from frozen joint-test evidence; no inference/rerun.
Run: python tools/locations/plot_joint_report.py [--preview-dir /local/path]
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
ROOT=Path(__file__).resolve().parents[2]
P2=ROOT/'project_plan/P2_locations';E=P2/'evidence/joint_cpu_2026-12-31'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
BLUE='#2477aa';ORANGE='#b95c17';GRAY='#b6bdc4';INK='#23303e'
def run(preview=None):
 out=P2/'figures';out.mkdir(exist_ok=True);nodes=json.loads((E/'nodes.json').read_text());idx={n['id']:n for n in nodes};members=json.loads((E/'memberships.json').read_text());jitter=json.loads((E/'sensitivity.json').read_text());seeds=[idx[g['seed']] for g in members['distribution']];config=json.loads((ROOT/'configs/locations/joint_development_v03.json').read_text())
 short={'Robert Paine Square Playground':'Robert Paine','Sennott Park':'Sennott','Market Park - Arthur J. Shallow Playground':'Market / Shallow','Greene-Rose Heritage Park':'Greene-Rose','Clement Morgan Park':'Clement Morgan','MIT List Visual Arts Center':'MIT List','Harvard-MIT Health Sciences and Technology':'HST','Killian Court':'Killian Court'}
 def save(fig,name):
  fig.savefig(out/(name+'.svg'),bbox_inches='tight',metadata={'Date':None})
  if preview:
   preview.mkdir(parents=True,exist_ok=True);fig.savefig(preview/(name+'.png'),dpi=135,bbox_inches='tight')
  plt.close(fig)
 def base(ax):
  ax.set_aspect('equal');ax.set_xlabel('Easting (km, EPSG:26986)');ax.set_ylabel('Northing (km, EPSG:26986)');ax.grid(alpha=.16);ax.ticklabel_format(useOffset=False,style='plain')
 fig,ax=plt.subplots(figsize=(9,7))
 for kind,marker,color,label in [('image','o',BLUE,'PP camera coordinate (30; 31 views)'),('review_place','s',ORANGE,'Review establishment (8; 40 source reviews)')]:
  ns=[n for n in nodes if n['kind']==kind];xy=np.array([n['xy'] for n in ns])/1000;ax.scatter(*xy.T,s=45 if kind=='image' else 90,marker=marker,c=color,edgecolor='white',linewidth=.7,label=label,zorder=3)
 for i,s in enumerate(seeds,1):
  ax.annotate(str(i),np.array(s['xy'])/1000,xytext=(5,7),textcoords='offset points',fontsize=12,fontweight='bold',color=INK)
 ax.legend(loc='lower left',fontsize=9);base(ax);ax.set_title('Cambridge test frame: actual source coordinates',loc='left',fontweight='bold');fig.text(.12,.01,'Labels 1–8 match the case table. Coordinate map; no street basemap or inferred location boundary.',fontsize=9);save(fig,'joint_source_map')
 fig,axs=plt.subplots(2,2,figsize=(12,10))
 chosen=['Sennott Park','Harvard-MIT Health Sciences and Technology']
 for row,name in enumerate(chosen):
  seed=next(s for s in seeds if s['name']==name);center=np.array(seed['xy'])/1000
  for col,mode in enumerate(['geography','distribution']):
   ax=axs[row,col];g=next(g for g in members[mode] if g['seed']==seed['id']);accepted=set(g['members']);initial=set(g['initial']);pool=[n for n in nodes if np.linalg.norm(np.array(n['xy'])-seed['xy'])<=config['maximum_radius_m']]
   for kind,marker,color in [('image','o',BLUE),('review_place','s',ORANGE)]:
    for state in ['fringe','accepted']:
     ns=[n for n in pool if n['kind']==kind and ((n['id'] in accepted)==(state=='accepted'))]
     if not ns:continue
     xy=np.array([n['xy'] for n in ns])/1000;ax.scatter(*xy.T,s=55 if kind=='image' else 90,marker=marker,c=color if state=='accepted' else GRAY,edgecolor='white',linewidth=.7,zorder=4)
   core=np.array([idx[k]['xy'] for k in initial])/1000
   if len(core):ax.scatter(*core.T,s=155,facecolors='none',edgecolors='#d59a22',linewidth=1.6,zorder=5)
   ax.scatter(*center,marker='*',s=170,c=INK,zorder=6)
   for radius,style in [(.25,':'),(.5,'--')]:ax.add_patch(Circle(center,radius,fill=False,linestyle=style,edgecolor='#818a94',linewidth=1))
   ax.set_xlim(center[0]-.55,center[0]+.55);ax.set_ylim(center[1]-.55,center[1]+.55);base(ax)
   ax.set_title(f'{short[name]} · {"geography" if col==0 else "image + review similarity"}\n{len(accepted)} members; {len(initial)} initial; {len(g["fringe"])} fringe',loc='left',fontsize=11,fontweight='bold')
 fig.suptitle('Where membership changes — and where missing imagery blocks growth',x=.07,ha='left',fontweight='bold',fontsize=14)
 fig.text(.07,.025,'Blue circles: accepted images · orange squares: accepted review places · gray: fringe\nGold outline: initial support · star: seed · rings: 250 / 500 m search radii (not inferred boundaries)',fontsize=10)
 fig.tight_layout(rect=[0,.07,1,.94]);save(fig,'joint_membership_cases')
 fig,axs=plt.subplots(1,2,figsize=(13,5));labels=[short[s['name']] for s in seeds];y=np.arange(len(seeds))
 for mode,color,offset in [('geography',GRAY,-.18),('distribution',BLUE,.18)]:axs[0].barh(y+offset,[len(g['members']) for g in members[mode]],height=.32,color=color,label='Geography' if mode=='geography' else 'Image + review similarity')
 axs[0].set_yticks(y,labels);axs[0].invert_yaxis();axs[0].set_xlabel('Member nodes (images + review places)');axs[0].legend(fontsize=9);axs[0].set_title('Membership for every seed',loc='left',fontweight='bold')
 for i,s in enumerate(seeds):
  vals=[r['jaccard'] for r in jitter if r['seed']==s['id']];axs[1].plot([min(vals),max(vals)],[i,i],c=GRAY,lw=5);axs[1].scatter(vals,[i]*len(vals),c=BLUE,s=25,zorder=3)
 axs[1].set_yticks(y,labels);axs[1].invert_yaxis();axs[1].set_xlim(0,1.04);axs[1].set_xlabel('Membership Jaccard after seed moves ±20 m');axs[1].set_title('Four seed-position perturbations per case',loc='left',fontweight='bold');axs[1].axvline(.928063,c=ORANGE,ls='--',lw=1,label='Overall mean 0.928');axs[1].legend(fontsize=9)
 for ax in axs:ax.grid(axis='x',alpha=.16)
 fig.text(.02,.005,'Observed stability, not boundary accuracy. Points can overlap; the minimum is 0.400. Source coordinates stay fixed.',fontsize=9);fig.tight_layout(rect=[0,.05,1,1]);save(fig,'joint_robustness')
 files=[E/'nodes.json',E/'memberships.json',E/'sensitivity.json',ROOT/'configs/locations/joint_development_v03.json',Path(__file__)]
 (out/'joint_figure_provenance.json').write_text(json.dumps({'source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'figure_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('joint_*.svg'))},'projection':'EPSG:26986, metres displayed as kilometres','basemap':None,'boundary_polygons_inferred':False},indent=2)+'\n')
 print('Rendered three figures from existing evidence; no pipeline or model rerun.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--preview-dir',type=Path);run(p.parse_args().preview_dir)
