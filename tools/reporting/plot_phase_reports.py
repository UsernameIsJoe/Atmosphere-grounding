"""Render P1/P3/P4 summary figures from saved receipts, without inference.
Run from repository root: python tools/reporting/plot_phase_reports.py
"""
import json,hashlib,csv,argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
BLUE='#2477aa';GRAY='#d0d5db';ORANGE='#b95c17'
PREVIEW=None
def load(path):return json.loads((ROOT/path).read_text())
def save(fig,phase,name,inputs):
 out=ROOT/'project_plan'/phase/'figures';out.mkdir(exist_ok=True);path=out/(name+'.svg');fig.savefig(path,bbox_inches='tight',metadata={'Date':None})
 if PREVIEW:
  PREVIEW.mkdir(parents=True,exist_ok=True);fig.savefig(PREVIEW/(phase+'_'+name+'.png'),dpi=130,bbox_inches='tight')
 plt.close(fig)
 provenance={'source_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in inputs},'renderer':str(Path(__file__).relative_to(ROOT)),'renderer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'figure_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'scope':'Saved receipt visualization; no source acquisition, human relabeling or inference'}
 (out/(name+'_provenance.json')).write_text(json.dumps(provenance,indent=2)+'\n')
def main():
 p='project_plan/P1_sources/evidence/bounded_source_inventory_2026-12-30/inventory.json';d=load(p);inspected=d['candidates_with_review_inspection'];total=d['pilot_candidate_sites']
 fig,ax=plt.subplots(figsize=(8,3.8));fig.subplots_adjust(bottom=.36);ax.barh([0],[inspected],color=BLUE,label='With inspected reviews');ax.barh([0],[total-inspected],left=[inspected],color=GRAY,label='Without inspected reviews');ax.text(inspected/2,0,str(inspected),ha='center',va='center',color='white',fontweight='bold');ax.text(inspected+(total-inspected)/2,0,str(total-inspected),ha='center',va='center',fontweight='bold');ax.set_yticks([0],['Philadelphia\ncandidate sites']);ax.set_xlim(0,total);ax.set_xlabel('Sites in the 15-site diagnostic frame');ax.set_title('P1: source inspection is not yet cohort coverage',loc='left',fontweight='bold');ax.legend(loc='upper center',bbox_to_anchor=(.5,-.40),ncol=2,fontsize=9);fig.text(.02,.01,'60 review records at 2 sites; 0 admitted to training.\nCambridge is a separate 214-review engineering corpus.',fontsize=9);save(fig,'P1_sources','source_coverage',[p])
 p='project_plan/P3_targets/evidence/split_targets_2026-12-30/summary.json';d=load(p);a=d['anchor_diagnostic'];fig,ax=plt.subplots(figsize=(8,3.7));fig.subplots_adjust(bottom=.37);observed=[d['location_observed_by_partition']['evaluation'],a['observed_location_dimensions']];possible=a['possible_location_dimensions'];y=[1,0];ax.barh(y,observed,color=BLUE,label='Supported');ax.barh(y,[possible-v for v in observed],left=observed,color=GRAY,label='Missing');ax.set_yticks(y,['Within-evaluation comparisons only','Against frozen training anchors']);ax.set_xlim(0,possible);ax.set_xlabel('Evaluation location × dimension entries (5 locations × 6 dimensions)');ax.set_title('P3: frozen anchors provide partial evaluation references',loc='left',fontweight='bold');
 for pos,val in zip(y,observed):ax.text(max(val/2,1),pos,f'{val}/{possible}',ha='center',va='center',color='white' if val else '#23303e',fontweight='bold')
 ax.legend(loc='upper center',bbox_to_anchor=(.5,-.40),ncol=2,fontsize=9);fig.text(.02,.01,'Older Philadelphia circle diagnostic; not current Cambridge targets or predictor accuracy.',fontsize=9);save(fig,'P3_targets','target_support',[p])
 p='project_plan/P3_targets/evidence/split_targets_2026-12-30/anchored_evaluation_location_targets.csv';rows=list(csv.DictReader((ROOT/p).open()));sites=list(dict.fromkeys(r['site_name'] for r in rows));dims=['safe','lively','beautiful','wealthy','boring','depressing'];lookup={(r['site_name'],r['dimension']):r for r in rows};matrix=[[int(lookup[site,dim]['status']=='observed') for dim in dims] for site in sites]
 from matplotlib.colors import ListedColormap
 fig,ax=plt.subplots(figsize=(9,4));ax.imshow(matrix,cmap=ListedColormap([GRAY,BLUE]),vmin=0,vmax=1,aspect='auto');ax.set_xticks(range(6),dims);ax.set_yticks(range(len(sites)),sites)
 for i,row in enumerate(matrix):
  for j,v in enumerate(row):ax.text(j,i,'Observed' if v else 'Missing',ha='center',va='center',color='white' if v else '#23303e',fontsize=8)
 ax.set_title('P3: which location targets are supported?',loc='left',fontweight='bold');fig.text(.02,-.02,'Binary support mask, not emotion magnitude. Missing values remain null. Older Philadelphia diagnostic only.',fontsize=9);save(fig,'P3_targets','target_mask',[p])
 p='project_plan/P4_reviews/evidence/review_abc_refinement_2026-12-29/local_validation.json';d=load(p);refpath='project_plan/P4_reviews/evidence/review_abc_refinement_2026-12-29/reference_manifest.json';reference=load(refpath)
 fig,ax=plt.subplots(figsize=(8,3.5));counts=[reference['labels'][label] for label in 'ABC'];bars=ax.bar(['A: useful on its own','B: context/support','C: neither'],counts,color=[BLUE,ORANGE,GRAY]);ax.bar_label(bars,padding=3);ax.set_ylim(0,55);ax.set_ylabel('Owner-labeled source units');ax.set_title('P4: human reference distribution — not model performance',loc='left',fontweight='bold');ax.text(.02,.93,f"{d['source_reviews_verified']} reviews · {d['exact_units_verified']} units · {d['mechanical_tests_passed']} recorded local checks",transform=ax.transAxes);fig.text(.02,-.02,'Live ABC baseline: not run. No model confusion matrix or independent semantic accuracy exists.',fontsize=9);save(fig,'P4_reviews','human_reference',[p,refpath])
 print('Rendered P1 coverage, P3 target support and P4 reference distribution from saved receipts.')
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--preview-dir',type=Path);PREVIEW=parser.parse_args().preview_dir;main()
