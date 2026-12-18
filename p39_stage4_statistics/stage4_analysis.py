"""P39 Stage 4: descriptive, sampling and cautious statistical analysis."""
from pathlib import Path
import hashlib,json,math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent.parent; S1=ROOT/'p39_stage1_final';S2=ROOT/'p39_stage2_analysis';S3=ROOT/'p39_stage3_distribution';OUT=Path(__file__).resolve().parent;CH=OUT/'charts'
SEED=42039; B=1000; SPECIAL={'Unassigned','Cases being reassigned to states'}; AMBIG={'Bihar****','Madhya Pradesh***','Maharashtra***','Dadra and Nagar Haveli','Daman & Diu','Dadra and Nagar Haveli and Daman and Diu'}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1024*1024),b''):h.update(x)
 return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False,default=str)+'\n',encoding='utf8')
def statrow(series,scope,keys=None):
 s=pd.to_numeric(series,errors='coerce');z=s.dropna(); mode=z.mode();d={'scope':scope,'count':int(z.size),'missing_count':int(s.isna().sum()),'mean':z.mean(),'median':z.median(),'mode':mode.iloc[0] if len(mode) and z.nunique()<=100 else np.nan,'std':z.std(ddof=1),'variance':z.var(ddof=1),'min':z.min(),'q1':z.quantile(.25),'q2':z.quantile(.5),'q3':z.quantile(.75),'max':z.max(),'iqr':z.quantile(.75)-z.quantile(.25),'skewness':z.skew(),'kurtosis_excess':z.kurt(),'cv':z.std(ddof=1)/abs(z.mean()) if len(z)>1 and z.mean()!=0 else np.nan};d.update(keys or {});return d
def main():
 OUT.mkdir(exist_ok=True);CH.mkdir(exist_ok=True)
 paths={'cases':S1/'cases_cleaned.csv','testing':S1/'testing_cleaned.csv','vaccination':S1/'vaccination_cleaned.csv','daily':S2/'cases_daily_features.csv','monthly':S2/'cases_monthly_state_summary.csv','cfr':S2/'cases_state_date_cumulative_cfr.csv','test_join':S2/'testing_case_interval_comparison.csv','positivity':S3/'stage3_testing_positivity.csv'}
 hashes={k:sha(p) for k,p in paths.items()};raw={k:pd.read_csv(p) for k,p in paths.items()}
 c=raw['cases'];d=raw['daily'];t=raw['testing'];v=raw['vaccination'];f=raw['cfr'];q=raw['positivity'];
 for df,col in [(c,'date_parsed'),(d,'date_parsed'),(t,'date_parsed'),(v,'updated_on_parsed'),(f,'date_parsed'),(q,'interval_end')]:df[col]=pd.to_datetime(df[col],errors='coerce')
 # Wave/source documentation inspection: no period definitions in Stage 1-3 reports.
 wave_evidence='Stage 1-3 dictionaries and reports contain no documented wave boundaries; no wave periods are defined.'
 genuine=c[~c.state_or_area.isin(SPECIAL|AMBIG)].copy()
 # Important variable sets; daily values are exact one-day changes only.
 daily_vars={'daily_confirmed':'new_confirmed','daily_deaths':'new_deaths','daily_recoveries':'new_recoveries','rolling7_confirmed':'new_confirmed_rolling_7d_avg','rolling7_deaths':'new_deaths_rolling_7d_avg'}
 numeric_specs=[('cases','confirmed',c,'cumulative'),('cases','deaths',c,'cumulative'),('cases','cured',c,'cumulative')]+[('daily',col,d,'daily_or_rolling') for col in daily_vars.values()]+[('testing',x,t,'interval_change' if x.startswith('change_') else 'measured') for x in ['change_total_samples','change_positive','change_negative','elapsed_days']]+[('positivity','interval_positivity_pct',q,'interval_rate')]+[('CFR','cfr_percent',f,'cumulative_ratio')]+[('vaccination',x,v,'cumulative_or_reported') for x in ['total_doses_administered','first_dose_administered','second_dose_administered']]
 desc=[]
 for ds,col,df,kind in numeric_specs:
  desc.append(statrow(df[col],ds+'.overall',{'variable':col,'measure_kind':kind}))
  statecol='state_or_area' if 'state_or_area' in df.columns else ('state' if 'state' in df.columns else None)
  if statecol:
   for name,g in df.groupby(statecol):
    if name in SPECIAL or name in AMBIG or (ds=='vaccination' and name=='India'):continue
    desc.append(statrow(g[col],ds+'.state',{'variable':col,'state':name,'measure_kind':kind}))
  datecol=next((x for x in ['date_parsed','interval_end','updated_on_parsed'] if x in df.columns),None)
  if datecol:
   z=df.copy();z['month']=pd.to_datetime(z[datecol],errors='coerce').dt.to_period('M').astype(str)
   for month,g in z.groupby('month'):
    desc.append(statrow(g[col],ds+'.month',{'variable':col,'month':month,'measure_kind':kind}))
 pd.DataFrame(desc).to_csv(OUT/'stage4_descriptive_statistics.csv',index=False)
 # Reproducible finite-population resampling. Units are state-day observations, not people.
 rng=np.random.default_rng(SEED); sample_rows=[]
 pop=d.loc[d.analysis_included & ~d.state_or_area.isin(AMBIG),'new_confirmed'].dropna().to_numpy(float)
 mu=float(pop.mean())
 for n in [30,300]:
  if n>len(pop):raise ValueError('Requested sample exceeds available population')
  means=np.empty(B)
  for i in range(B):means[i]=rng.choice(pop,size=n,replace=False).mean()
  for i,x in enumerate(means):sample_rows.append({'experiment':'simple_random_without_replacement','sample_size':n,'replicate':i+1,'sample_mean':x,'population_mean':mu,'difference_from_population_mean':x-mu,'seed':SEED,'population_definition':'valid one-day new_confirmed state-day observations; excludes special, starred and ambiguous labels'})
 # Proportionally allocated stratified sampling by state; integer allocation, no small state dropped.
 by={s:g.new_confirmed.dropna().to_numpy(float) for s,g in d.loc[d.analysis_included & ~d.state_or_area.isin(AMBIG)].groupby('state_or_area')};states=list(by); counts=np.array([len(by[s]) for s in states]);
 for n in [30,300]:
  rawalloc=n*counts/counts.sum();alloc=np.floor(rawalloc).astype(int)
  for ix in np.argsort(-(rawalloc-alloc))[:n-alloc.sum()]:alloc[ix]+=1
  for rep in range(B):
   vals=[]
   for s,k in zip(states,alloc):
    if k: vals.extend(rng.choice(by[s],size=k,replace=False).tolist())
   sample_rows.append({'experiment':'proportional_stratified_by_state','sample_size':n,'replicate':rep+1,'sample_mean':float(np.mean(vals)),'population_mean':mu,'difference_from_population_mean':float(np.mean(vals)-mu),'seed':SEED,'population_definition':'valid one-day new_confirmed state-day observations; proportionally allocated across comparable state/UT labels; excludes special, starred and ambiguous labels'})
 pd.DataFrame(sample_rows).to_csv(OUT/'stage4_sampling_results.csv',index=False)
 # Cluster bootstrap CI: resample state clusters, not individual days. Estimand: mean of state-specific means.
 cis=[];brng=np.random.default_rng(SEED+1)
 for key,col,df,statecol in [('daily_confirmed','new_confirmed',d,'state_or_area'),('daily_deaths','new_deaths',d,'state_or_area'),('daily_recoveries','new_recoveries',d,'state_or_area'),('interval_positivity','interval_positivity_pct',q,'state')]:
  sub=df.loc[~df[statecol].isin(SPECIAL|AMBIG),[statecol,col]].copy(); means=sub.groupby(statecol)[col].mean().dropna(); arr=means.to_numpy(float)
  if key=='interval_positivity':arr=sub.groupby(statecol)[col].median().dropna().to_numpy(float)
  if len(arr)<2:continue
  estimate=float(arr.mean());boots=np.array([brng.choice(arr,size=len(arr),replace=True).mean() for _ in range(B)]);cis.append({'variable':key,'estimate':estimate,'lower_95':np.quantile(boots,.025),'upper_95':np.quantile(boots,.975),'n_state_clusters':len(arr),'method':'percentile cluster bootstrap over state/UT summaries','resamples':B,'seed':SEED+1,'assumption':'states/UTs treated as clusters; descriptive uncertainty across observed jurisdictions, not patient-level or temporal-process uncertainty'})
 pd.DataFrame(cis).to_csv(OUT/'stage4_confidence_intervals.csv',index=False)
 # No wave inference because periods are undocumented; provide a transparent not-run record.
 tests=[{'research_question':'Can the project compare wave-period means without established wave dates?','H0':'Not specified','H1':'Not specified','test':'Not performed','sample_sizes':'N/A','statistic':np.nan,'p_value':np.nan,'alpha':.05,'effect_size':np.nan,'confidence_interval':'N/A','assumption_checks':'No defensible period groups exist in project materials.','interpretation':'No wave hypothesis test was run; do not infer a wave difference from arbitrary cut points.'}]
 pd.DataFrame(tests).to_csv(OUT/'stage4_hypothesis_tests.csv',index=False)
 # Early growth exploratory rule: first 14 consecutive valid positive daily observations after first positive date; fit log-linear only if available.
 growth=[]
 for state,g in d.loc[d.analysis_included & ~d.state_or_area.isin(AMBIG)].groupby('state_or_area'):
  g=g.sort_values('date_parsed').set_index('date_parsed');s=g.new_confirmed
  candidates=s[s.gt(0)].index
  fit=None
  for start in candidates:
   idx=pd.date_range(start,periods=14,freq='D');x=s.reindex(idx)
   if len(x)==14 and x.notna().all() and x.gt(0).all():fit=(start,x.to_numpy(float));break
  if fit:
   start,y=fit;xx=np.arange(14,dtype=float);slope,intercept=np.polyfit(xx,np.log(y),1);pred=intercept+slope*xx;ssres=float(((np.log(y)-pred)**2).sum());sstot=float(((np.log(y)-np.log(y).mean())**2).sum());r2=1-ssres/sstot if sstot>0 else np.nan;growth.append({'state':state,'start_date':start,'end_date':start+pd.Timedelta(days=13),'observations':14,'model':'log(new cases)=intercept+slope*day','intercept':intercept,'daily_growth_rate':np.exp(slope)-1,'doubling_time_days':np.log(2)/slope if slope>0 else np.nan,'r_squared':r2,'selection_rule':'first 14 consecutive calendar days with positive, nonmissing exact one-day new cases','interpretation':'exploratory fit; not a defined wave or causal estimate'})
 pd.DataFrame(growth,columns=['state','start_date','end_date','observations','model','intercept','daily_growth_rate','doubling_time_days','r_squared','selection_rule','interpretation']).to_csv(OUT/'stage4_growth_analysis.csv',index=False)
 # Regression explicitly omitted to avoid duplicating correlation work and because this stage's brief forbids it.
 # Coverage and validation values computed from loaded data and generated outputs.
 sc=pd.read_csv(OUT/'stage4_sampling_results.csv'); ci=pd.read_csv(OUT/'stage4_confidence_intervals.csv');
 checks={'input_rows':{k:len(x) for k,x in raw.items()},'input_sha256':hashes,'sampling':{'seed':SEED,'replicates_per_design':B,'designs':sc.groupby(['experiment','sample_size']).size().to_dict().__str__(),'row_count':len(sc),'all_means_finite':bool(np.isfinite(sc.sample_mean).all())},'confidence_intervals':{'rows':len(ci),'bootstrap_resamples':B,'ordered_limits':bool((ci.lower_95<=ci.upper_95).all())},'wave_periods':{'documented':False,'tests_performed':0,'reason':wave_evidence},'hypothesis_tests':{'performed':0,'reason':'No documented wave periods; cross-state repeated time series are not independent. Testing association/correlation is deferred.'},'growth':{'exploratory_models_fit':len(growth),'selection_rule':'first 14 consecutive positive observed one-day values','models_do_not_define_waves':True},'outliers_removed':0,'missing_values_imputed':0,'zero_division':False,'regression':'not performed; would overlap testing-association/correlation analysis deferred to later stage'}
 dump(OUT/'stage4_quality_checks.json',checks)
 # Statistical charts for sample means and selected distributions.
 plt.switch_backend('Agg')
 for n in [30,300]:
  vals=sc[(sc.experiment=='simple_random_without_replacement')&(sc.sample_size==n)].sample_mean
  fig,ax=plt.subplots(figsize=(8,4));ax.hist(vals,bins=35);ax.axvline(mu,color='red',label='Population mean');ax.set(title=f'Sampling means (n={n})',xlabel='Mean daily confirmed cases per sampled state-day',ylabel='Replicates');ax.legend();fig.tight_layout();fig.savefig(CH/f'sampling_means_n{n}.png',dpi=130);plt.close(fig)
 report=f'''# P39 Stage 4 — Statistical analysis\n\n## Scope and period decision\n\nInspection of the Stage 1–3 dictionaries and reports found no documented COVID-19 wave dates. No wave periods were invented; no wave comparison or period hypothesis test was performed. Exploratory growth fits use an explicit 14-consecutive-positive-day rule and do not define waves. Correlation and regression are deferred as requested.\n\n## Methods and results\n\nDescriptive statistics are reported overall, by comparable state/UT, and by month. Variables retain their meaning as daily counts, rolling means, interval changes, cumulative counts, interval positivity, cumulative CFR, or vaccination totals. Missingness and negative revisions were not imputed or removed.\n\nSampling draws 1,000 replicates each at n=30 and n=300, simple random without replacement and proportional state-stratified sampling, from valid one-day new-confirmed state-day observations. The sampling units are observations, not patients. State-day observations overlap in time and are dependent; sampling distributions describe finite-population resampling variability, not patient-level uncertainty. Seed: {SEED}.\n\nConfidence intervals use 1,000 percentile bootstrap resamples over state-level clusters. Estimates describe the mean of jurisdiction summaries (positivity uses each jurisdiction's median); they do not quantify uncertainty for individuals or a temporal process.\n\nNo formal hypothesis tests were run because no defensible period grouping exists, and repeated daily observations violate naive independence assumptions. No p-values or significance claims are reported.\n\nEarly growth is exploratory: for each state, the first 14 consecutive calendar days with positive, nonmissing one-day new cases are fit with a log-linear model. Model dates, slope, doubling time and R-squared are in `stage4_growth_analysis.csv`; these fits are not evidence of a pandemic wave.\n\n## Limitations\n\nData are aggregate state-day observations, not individual records. Temporal autocorrelation, reporting changes, revisions, uneven state coverage, missingness and ecological confounding limit inference. Project documentation does not define waves. Regression/correlation and formal wave comparisons are not performed. See outputs for actual sample sizes, intervals and coverage.\n'''
 (OUT/'stage4_report.md').write_text(report,encoding='utf8')
 output_files=[p for p in OUT.rglob('*') if p.is_file() and p.name!='stage4_manifest.json']
 manifest={'seed':SEED,'inputs':{k:{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':hashes[k]} for k,p in paths.items()},'outputs':{str(p.relative_to(OUT)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(output_files)},'rerun_warning':'Rerunning overwrites generated files inside p39_stage4_statistics only. Stage 1-3 and original inputs are read-only. Manifest intentionally does not hash itself.'}
 dump(OUT/'stage4_manifest.json',manifest)
 print(json.dumps({'inputs':checks['input_rows'],'sampling_rows':len(sc),'ci_rows':len(ci),'growth_models':len(growth),'tests_performed':0},indent=2,default=str))
if __name__=='__main__':main()
