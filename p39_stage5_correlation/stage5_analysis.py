"""P39 Stage 5 correlations. Reads prior stages; writes outputs only here."""
from pathlib import Path
import hashlib,json,math
import numpy as np,pandas as pd,matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent.parent;S1=ROOT/'p39_stage1_final';S2=ROOT/'p39_stage2_analysis';S3=ROOT/'p39_stage3_distribution';S4=ROOT/'p39_stage4_statistics';OUT=Path(__file__).resolve().parent;CH=OUT/'charts'
SEED=50539;BOOT=1000;SPECIAL={'Unassigned','Cases being reassigned to states'};AMBIG={'Bihar****','Madhya Pradesh***','Maharashtra***','Dadra and Nagar Haveli','Daman & Diu','Dadra and Nagar Haveli and Daman and Diu'}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for z in iter(lambda:f.read(1024*1024),b''):h.update(z)
 return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False,default=str)+'\n',encoding='utf8')
def betacf(a,b,x):
 qab=a+b;qap=a+1.;qam=a-1.;c=1.;d=1.-qab*x/qap
 if abs(d)<1e-30:d=1e-30
 d=1/d;h=d
 for m in range(1,201):
  m2=2*m;aa=m*(b-m)*x/((qam+m2)*(a+m2));d=1+aa*d
  if abs(d)<1e-30:d=1e-30
  c=1+aa/c
  if abs(c)<1e-30:c=1e-30
  d=1/d;h*=d*c;aa=-(a+m)*(qab+m)*x/((a+m2)*(qap+m2));d=1+aa*d
  if abs(d)<1e-30:d=1e-30
  c=1+aa/c
  if abs(c)<1e-30:c=1e-30
  d=1/d;delta=d*c;h*=delta
  if abs(delta-1)<3e-14:break
 return h
def ibeta(x,a,b):
 if x<=0:return 0.
 if x>=1:return 1.
 bt=math.exp(math.lgamma(a+b)-math.lgamma(a)-math.lgamma(b)+a*math.log(x)+b*math.log1p(-x))
 return bt*betacf(a,b,x)/a if x<(a+1)/(a+b+2) else 1-bt*betacf(b,a,1-x)/b
def corr(x,y,method='pearson'):
 a=pd.DataFrame({'x':x,'y':y}).dropna();n=len(a)
 if n<3 or a.x.nunique()<2 or a.y.nunique()<2:return (np.nan,np.nan,n)
 if method=='spearman':a=a.rank()
 r=float(a.x.corr(a.y));r=max(min(r,1.),-1.)
 if abs(r)>=1:return (r,0.,n)
 tv=abs(r)*math.sqrt((n-2)/(1-r*r));p=max(ibeta((n-2)/(n-2+tv*tv),(n-2)/2,.5),np.nextafter(0.,1.))
 return r,p,n
def fisher_ci(r,n):
 if n<4 or not np.isfinite(r) or abs(r)>=1:return (np.nan,np.nan)
 z=np.arctanh(r);se=1/math.sqrt(n-3);return tuple(np.tanh([z-1.96*se,z+1.96*se]))
def main():
 OUT.mkdir(exist_ok=True);CH.mkdir(exist_ok=True)
 files={'cases':S1/'cases_cleaned.csv','testing':S1/'testing_cleaned.csv','vax':S1/'vaccination_cleaned.csv','data_dictionary':S1/'data_dictionary.json','stage1_report':S1/'profile_report.md','daily':S2/'cases_daily_features.csv','test_join':S2/'testing_case_interval_comparison.csv','stage2_report':S2/'stage2_report.md','stage2_log':S2/'stage2_analysis_log.json','stage3_report':S3/'stage3_report.md','stage3_inspection':S3/'stage3_input_inspection.md','stage3_quality':S3/'stage3_quality_checks.json','positivity':S3/'stage3_testing_positivity.csv','stage4_report':S4/'stage4_report.md','stage4_quality':S4/'stage4_quality_checks.json'}
 hashes={k:sha(p) for k,p in files.items()}; c=pd.read_csv(files['cases']);d=pd.read_csv(files['daily']);t=pd.read_csv(files['testing']);v=pd.read_csv(files['vax']);j=pd.read_csv(files['test_join']);q=pd.read_csv(files['positivity'])
 for df,col in [(c,'date_parsed'),(d,'date_parsed'),(t,'date_parsed'),(v,'updated_on_parsed'),(j,'interval_start'),(j,'interval_end'),(q,'interval_start'),(q,'interval_end')]:df[col]=pd.to_datetime(df[col],errors='coerce')
 # Align interval testing and case outcomes by exact state/start/end keys, using Stage 2 matched intervals.
 test=j.loc[j.case_interval_match_status.eq('matched')].copy()
 test['x_testing_volume']=test.test_avg_daily_samples
 test['y_case_rate']=test.case_avg_daily_confirmed_same_interval
 pos=q[['state','interval_start','interval_end','interval_positivity_pct']].copy()
 test=test.merge(pos,on=['state','interval_start','interval_end'],how='left',validate='one_to_one')
 # Define pair panels, with all units and transformations explicit.
 daily=d.loc[d.analysis_included & ~d.state_or_area.isin(AMBIG)].copy()
 daily['state']=daily.state_or_area
 pairs=[]
 def addpanel(name,frame,x,y,unit,transform,why):pairs.append((name,frame,x,y,unit,transform,why))
 addpanel('testing_volume_vs_case_rate',test,'x_testing_volume','y_case_rate','state interval','interval average daily rate','exact matched endpoints; volume is average daily samples, not positivity')
 addpanel('interval_positivity_vs_case_rate',test,'interval_positivity_pct','y_case_rate','state interval','interval positivity percentage','exact matched endpoints; positivity is change Positive/change TotalSamples')
 same=daily[daily.elapsed_days.eq(1)]
 addpanel('daily_deaths_vs_confirmed',same,'new_confirmed','new_deaths','state-date','one-day changes','both are exact one-day case series')
 addpanel('daily_recoveries_vs_confirmed',same,'new_confirmed','new_recoveries','state-date','one-day changes','both are exact one-day case series')
 result=[];state_result=[];raw_map={}
 for name,frame,x,y,unit,transform,why in pairs:
  z=frame.loc[~frame.state.isin(SPECIAL|AMBIG),[x,y,'state']].copy()
  for met in ['pearson','spearman']:
   r,p,n=corr(z[x],z[y],met);lo,hi=fisher_ci(r,n);result.append({'analysis':name,'scope':'pooled','method':met,'x_variable':x,'y_variable':y,'coefficient':r,'p_value_naive_iid':p,'n':n,'ci95_low_fisher_iid':lo,'ci95_high_fisher_iid':hi,'units':unit,'transformation':transform,'multiple_test_family':name,'interpretation_limit':why+'; p-values/CIs assume independent pairs and are not autocorrelation-adjusted.'})
  # Within-state demeaned pooled relationship removes level differences across jurisdictions.
  within=z.copy()
  within[x]=within[x]-within.groupby('state')[x].transform('mean');within[y]=within[y]-within.groupby('state')[y].transform('mean')
  r,p,n=corr(within[x],within[y],'pearson');lo,hi=fisher_ci(r,n);result.append({'analysis':name,'scope':'pooled_within_state_centered','method':'pearson','x_variable':x,'y_variable':y,'coefficient':r,'p_value_naive_iid':p,'n':n,'ci95_low_fisher_iid':lo,'ci95_high_fisher_iid':hi,'units':unit,'transformation':'within-state demeaned','multiple_test_family':name,'interpretation_limit':'removes between-state level differences but retains serial autocorrelation; inference remains descriptive.'})
  raw_map[name]=z
  if 'state' in z:
   for state,g in z.groupby('state'):
    for met in ['pearson','spearman']:
     r,p,n=corr(g[x],g[y],met);lo,hi=fisher_ci(r,n);state_result.append({'analysis':name,'state':state,'method':met,'x_variable':x,'y_variable':y,'coefficient':r,'p_value_naive_iid':p,'n':n,'ci95_low_fisher_iid':lo,'ci95_high_fisher_iid':hi,'minimum_n_met':n>=30,'interpretation_limit':'state time series; serial autocorrelation makes naive p-values/CIs optimistic'})
 # BH-FDR correction on pooled and state correlations by analysis/method and scope.
 def bh(group):
  ix=group['p_value_naive_iid'].dropna().sort_values().index;m=len(ix);adj=np.empty(m);vals=group.loc[ix,'p_value_naive_iid'].to_numpy();adj[:]=vals*m/np.arange(1,m+1);adj=np.minimum.accumulate(adj[::-1])[::-1];return pd.Series(np.minimum(adj,1),index=ix)
 res=pd.DataFrame(result);res['p_value_bh']=np.nan
 for _,g in res.groupby(['scope','method']):res.loc[bh(g).index,'p_value_bh']=bh(g)
 st=pd.DataFrame(state_result);st['p_value_bh']=np.nan
 for _,g in st.groupby(['method']):st.loc[bh(g).index,'p_value_bh']=bh(g)
 floor=np.nextafter(0.,1.);res['p_value_underflow_floor']=res.p_value_naive_iid.eq(floor);st['p_value_underflow_floor']=st.p_value_naive_iid.eq(floor)
 # Lagged vaccination: interval-average doses ending at t predict mean cases on t+1...t+7; exploratory only.
 v['date']=pd.to_datetime(v.updated_on_parsed,errors='coerce');v['vax_avg_daily']=v.change_total_doses_administered/v.elapsed_days.where(v.elapsed_days.gt(0))
 cas=daily.set_index(['state','date_parsed']).new_confirmed
 lag=[]
 for r in v.itertuples(index=False):
  state=getattr(r,'state');end=getattr(r,'date');rate=getattr(r,'vax_avg_daily')
  if state in SPECIAL|AMBIG or state=='India' or pd.isna(end) or pd.isna(rate):continue
  dates=pd.date_range(end+pd.Timedelta(days=1),periods=7,freq='D'); vals=[cas.get((state,dt),np.nan) for dt in dates]
  if sum(pd.notna(x) for x in vals)==7: lag.append({'state':state,'vax_interval_end':end,'subsequent_days_start':dates[0],'subsequent_days_end':dates[-1],'vax_avg_daily_dose_change':rate,'subsequent_7d_mean_new_confirmed':float(np.mean(vals)),'elapsed_days':r.elapsed_days,'negative_vax_revision':rate<0})
 lagdf=pd.DataFrame(lag);lagdf.to_csv(OUT/'stage5_lag_analysis.csv',index=False)
 # Persist the lag association in the same result tables, plus per-state estimates.
 lagwhy='Vaccination interval ends before the following seven case-observation days; one week is an exploratory short-term follow-up window, not a source-defined biological lag; noncausal and serially dependent.'
 for met in ['pearson','spearman']:
  rr,pp,nn=corr(lagdf.vax_avg_daily_dose_change,lagdf.subsequent_7d_mean_new_confirmed,met) if len(lagdf) else (np.nan,np.nan,0);lo,hi=fisher_ci(rr,nn)
  result.append({'analysis':'vaccination_doses_vs_subsequent_cases_7d','scope':'pooled','method':met,'x_variable':'vax_avg_daily_dose_change','y_variable':'subsequent_7d_mean_new_confirmed','coefficient':rr,'p_value_naive_iid':pp,'n':nn,'ci95_low_fisher_iid':lo,'ci95_high_fisher_iid':hi,'units':'state interval followed by 7 case days','transformation':'average daily vaccine interval change; subsequent 7-day case mean','multiple_test_family':'vaccination_lag','interpretation_limit':lagwhy})
  for state,g in lagdf.groupby('state'):
   rr,pp,nn=corr(g.vax_avg_daily_dose_change,g.subsequent_7d_mean_new_confirmed,met);lo,hi=fisher_ci(rr,nn)
   state_result.append({'analysis':'vaccination_doses_vs_subsequent_cases_7d','state':state,'method':met,'x_variable':'vax_avg_daily_dose_change','y_variable':'subsequent_7d_mean_new_confirmed','coefficient':rr,'p_value_naive_iid':pp,'n':nn,'ci95_low_fisher_iid':lo,'ci95_high_fisher_iid':hi,'minimum_n_met':nn>=30,'interpretation_limit':lagwhy+' Serial dependence and confounding remain.'})
 res=pd.DataFrame(result);res['p_value_bh']=np.nan
 for _,g in res.groupby(['scope','method']):
  adj=bh(g);res.loc[adj.index,'p_value_bh']=adj
 st=pd.DataFrame(state_result);st['p_value_bh']=np.nan
 for _,g in st.groupby(['method']):
  adj=bh(g);st.loc[adj.index,'p_value_bh']=adj
 floor=np.nextafter(0.,1.);res['p_value_underflow_floor']=res.p_value_naive_iid.eq(floor);st['p_value_underflow_floor']=st.p_value_naive_iid.eq(floor)
 res.to_csv(OUT/'stage5_correlation_results.csv',index=False);st.to_csv(OUT/'stage5_state_correlations.csv',index=False)
 # Time dependence: per-state lag-1 autocorrelation for one-day cases and exact-interval rates.
 auto=[]
 for state,g in daily.groupby('state'):
  if state in SPECIAL|AMBIG:continue
  g=g.sort_values('date_parsed');s=g.new_confirmed.dropna();auto.append({'series':'daily_new_confirmed','state':state,'n':len(s),'lag1_autocorrelation':s.autocorr(1) if len(s)>2 else np.nan})
 for state,g in test.groupby('state'):
  s=g.sort_values('interval_end').x_testing_volume.dropna();auto.append({'series':'testing_avg_daily_samples','state':state,'n':len(s),'lag1_autocorrelation':s.autocorr(1) if len(s)>2 else np.nan})
 pd.DataFrame(auto).to_csv(OUT/'stage5_temporal_autocorrelation.csv',index=False)
 # Heatmap from key raw/differenced-variable correlations; variable correlations on aligned observations.
 heat=test[['x_testing_volume','interval_positivity_pct','y_case_rate']].corr(method='spearman');cols=list(heat.columns);mat=heat
 fig,ax=plt.subplots(figsize=(7,6));im=ax.imshow(mat,vmin=-1,vmax=1,cmap='coolwarm');ax.set_xticks(range(len(cols)),cols,rotation=40,ha='right');ax.set_yticks(range(len(cols)),cols)
 for i in range(len(cols)):
  for k in range(len(cols)):ax.text(k,i,f'{mat.iloc[i,k]:.2f}',ha='center',va='center')
 fig.colorbar(im,ax=ax,label='Spearman rho');ax.set_title('Spearman correlations: exact matched testing intervals');fig.tight_layout();fig.savefig(CH/'correlation_heatmap.png',dpi=140);plt.close(fig)
 for name,frame,x,y,unit,transform,why in pairs[:2]:
  z=frame.loc[~frame.state.isin(SPECIAL|AMBIG),[x,y]].dropna();fig,ax=plt.subplots(figsize=(7,5));ax.scatter(z[x],z[y],s=12,alpha=.35)
  if len(z)>1 and z[x].nunique()>1:
   sl,ic=np.polyfit(z[x],z[y],1);xx=np.linspace(z[x].min(),z[x].max(),100);ax.plot(xx,ic+sl*xx,color='red')
  ax.set(xlabel=x,ylabel=y,title=name.replace('_',' ')+' (pooled; descriptive fit)');fig.tight_layout();fig.savefig(CH/f'{name}_scatter.png',dpi=130);plt.close(fig)
 # compare state Pearson correlations for test volume vs daily case rate with adequate sample size.
 h=st[(st.analysis=='testing_volume_vs_case_rate')&(st.method=='pearson')&(st.minimum_n_met)].sort_values('coefficient')
 fig,ax=plt.subplots(figsize=(10,7));ax.barh(h.state,h.coefficient,color='#3572a5');ax.axvline(0,color='black',lw=.8);ax.set(xlabel='Pearson r',title='State correlations: testing volume vs case rate (n ≥ 30)');fig.tight_layout();fig.savefig(CH/'state_testing_case_correlations.png',dpi=130);plt.close(fig)
 # Lag scatter only if enough exact subsequent windows.
 lag_stats={}
 for met in ['pearson','spearman']:
  r,p,n=corr(lagdf.vax_avg_daily_dose_change,lagdf.subsequent_7d_mean_new_confirmed,met) if len(lagdf) else (np.nan,np.nan,0);lag_stats[met]={'r':r,'p_naive_iid':p,'n':n}
 if len(lagdf)>2:
  fig,ax=plt.subplots(figsize=(7,5));ax.scatter(lagdf.vax_avg_daily_dose_change,lagdf.subsequent_7d_mean_new_confirmed,s=12,alpha=.35);ax.set(xlabel='Average daily dose change in vaccine interval',ylabel='Mean new confirmed cases over following 7 days',title='Exploratory 7-day lag association');fig.tight_layout();fig.savefig(CH/'vaccination_lag7_scatter.png',dpi=130);plt.close(fig)
 # BH-adjusted significance only nominal under iid assumptions, warn in report.
 qvalid=int(q.interval_positivity_pct.notna().sum()); negatives={'case_rows':int(c[['negative_change_confirmed','negative_change_deaths','negative_change_cured']].any(axis=1).sum()),'testing_rows':int(t[['negative_change_total_samples','negative_change_negative','negative_change_positive']].any(axis=1).sum())}
 checks={'input_rows':{'cases':len(c),'testing':len(t),'vaccination':len(v)},'input_hashes':hashes,'matched_test_case_intervals':int(test.shape[0]),'test_case_join_exact_keys':bool(test[['state','interval_start','interval_end']].notna().all().all()),'duplicate_state_interval_keys':int(test.duplicated(['state','interval_start','interval_end']).sum()),'negative_revision_rows_retained':negatives,'positivity_valid_observations':qvalid,'lag_rows':len(lagdf),'lag_negative_revision_rows_preserved':int(lagdf.negative_vax_revision.sum()),'correlation_rows':len(res),'state_correlation_rows':len(st),'autocorrelation_rows':len(auto),'correlation_coefficients_finite_when_estimable':bool(np.isfinite(res.loc[res.n.ge(3),'coefficient']).all()),'p_values_at_numeric_floor':int(res.p_value_underflow_floor.sum()),'bh_adjustments_present':bool(res.p_value_bh.notna().any()),'future_leakage_guard':'vaccination interval ends before subsequent case outcome window; starts at end+1 day','unmatched_intervals_retained_in_upstream_stage2':int(j.case_interval_match_status.ne('matched').sum()),'unmatched_intervals_excluded_from_correlations':int(j.case_interval_match_status.ne('matched').sum()),'missing_values_imputed':0}
 dump(OUT/'stage5_quality_checks.json',checks)
 report=f'''# P39 Stage 5 — Correlation analysis\n\n## Methods\n\nTesting intervals are compared with cases only when Stage 2 exact state/start/end matching succeeded. The x testing-volume measure is average daily sample change; positivity is interval change Positive / change TotalSamples, not average daily positive tests. Case comparison uses the exact same interval. For daily cases, deaths and recoveries, only exact one-day observations are paired. Pearson and Spearman coefficients are reported with pair count, naive iid p-values, Fisher intervals, and Benjamini–Hochberg adjusted values. These p-values/CIs are not reliable under serial autocorrelation; within-state demeaned pooled estimates and state-specific results are included as descriptive checks.\n\nVaccination lag is exploratory: average daily dose change for an interval is paired with the following 7 calendar days' mean one-day confirmed cases; no same-day or future vaccination information is used. There are {len(lagdf)} eligible state-interval pairs. This is not causal evidence.\n\n## Pooled results (descriptive)\n\n```text\n{res[(res.scope=='pooled')][['analysis','method','coefficient','p_value_naive_iid','p_value_bh','n']].to_string(index=False)}\n```\n\nP-values are naive iid calculations and should not be read as reliable evidence of significance under temporal autocorrelation. BH adjustment is applied within each analysis-method family; the descriptive cross-sectional tests do not correct serial dependence. Correlation is not causation. More testing may detect more cases without increasing infections.\n\n## Time dependence and limitations\n\nLag-1 autocorrelation is reported per state in `stage5_temporal_autocorrelation.csv`. Daily counts and testing intervals are temporally dependent and ecologically aggregated. No wave definitions are documented, so results are not labeled by wave. Vaccination coverage and case timing are limited and confounded; lag findings are exploratory only. Special categories, starred labels and ambiguous historical labels are kept separate and excluded from comparable-state correlations. India vaccine aggregate is excluded.\n'''
 (OUT/'stage5_report.md').write_text(report,encoding='utf8')
 outs=[p for p in OUT.rglob('*') if p.is_file() and p.name!='stage5_manifest.json'];manifest={'seed':SEED,'bootstrap_or_permutation_resamples':0,'inputs':{k:{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':hashes[k]} for k,p in files.items()},'outputs':{str(p.relative_to(OUT)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(outs)},'rerun_warning':'Rerunning overwrites generated files inside p39_stage5_correlation only; prior stages and original sources are read-only. Manifest omits its own hash.'};dump(OUT/'stage5_manifest.json',manifest)
 print(json.dumps({'input_rows':checks['input_rows'],'correlations':len(res),'state_correlations':len(st),'lag_pairs':len(lagdf),'lag_correlations':lag_stats},indent=2,default=str))
if __name__=='__main__':main()
