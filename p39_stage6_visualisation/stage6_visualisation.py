"""P39 Stage 6 final charts. Previous stages are read-only inputs."""
from pathlib import Path
import hashlib,json,sys
import numpy as np,pandas as pd,matplotlib.pyplot as plt,matplotlib.dates as mdates
from PIL import Image

ROOT=Path(__file__).resolve().parent.parent;OUT=Path(__file__).resolve().parent;CH=OUT/'charts'
S1=ROOT/'p39_stage1_final';S2=ROOT/'p39_stage2_analysis';S3=ROOT/'p39_stage3_distribution';S4=ROOT/'p39_stage4_statistics';S5=ROOT/'p39_stage5_correlation'
FOLDERS=['01_overall_trends','02_state_comparisons','03_testing','04_vaccination','05_distribution','06_correlation','07_growth']
SPECIAL={'Unassigned','Cases being reassigned to states'};AMBIG={'Bihar****','Madhya Pradesh***','Maharashtra***','Dadra and Nagar Haveli','Daman & Diu','Dadra and Nagar Haveli and Daman and Diu'}
COL={'confirmed':'#2864a5','deaths':'#b33b3b','recoveries':'#29966b','testing':'#6b59a3','positivity':'#d17b00','vax':'#248f8b','second':'#83b844','gray':'#555555'}
CAT=[]
TARGETED_CHARTS={
 'confirmed_7d_over_time.png',
 'testing_volume_vs_case_rate_scatter.png','interval_positivity_vs_case_rate_scatter.png',
 'state_testing_intensity.png','state_interval_positivity.png',
 'daily_confirmed_histogram.png','daily_deaths_histogram.png','daily_recoveries_histogram.png',
 'boxplot_new_confirmed.png','boxplot_new_deaths.png',
 'correlation_heatmap.png','testing_volume_case_rate.png','positivity_case_rate.png',
}
TARGETED_MODE='--targeted' in sys.argv[1:]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False,default=str)+'\n',encoding='utf8')
def save(fig,folder,name,category,variables,source,n,chart_type,units,filters,limitations):
 path=CH/folder/name
 if not TARGETED_MODE or name in TARGETED_CHARTS:
  fig.tight_layout();fig.savefig(path,dpi=300,bbox_inches='tight')
 plt.close(fig)
 CAT.append({'chart_filename':str(path.relative_to(OUT)).replace('\\','/'),'chart_category':category,'variables_used':variables,'data_source':source,'observation_count':int(n),'chart_type':chart_type,'units':units,'filters_applied':filters,'important_limitations':limitations})
def prepdates(df,c):
 df[c]=pd.to_datetime(df[c],errors='coerce');return df
def spearman_corr(x,y):
 z=pd.DataFrame({'x':pd.to_numeric(x,errors='coerce'),'y':pd.to_numeric(y,errors='coerce')}).dropna()
 if len(z)<2 or z.x.nunique()<2 or z.y.nunique()<2:return np.nan
 return float(np.corrcoef(z.x.rank(method='average'),z.y.rank(method='average'))[0,1])
def pearson_corr(x,y):
 z=pd.DataFrame({'x':pd.to_numeric(x,errors='coerce'),'y':pd.to_numeric(y,errors='coerce')}).dropna()
 if len(z)<2 or z.x.nunique()<2 or z.y.nunique()<2:return np.nan
 return float(np.corrcoef(z.x,z.y)[0,1])
def corr_n(x,y):
 return int(pd.concat([pd.to_numeric(x,errors='coerce'),pd.to_numeric(y,errors='coerce')],axis=1).dropna().shape[0])
def main():
 OUT.mkdir(exist_ok=True);CH.mkdir(exist_ok=True)
 for x in FOLDERS:(CH/x).mkdir(exist_ok=True)
 src={'cases':S1/'cases_cleaned.csv','testing':S1/'testing_cleaned.csv','vaccination':S1/'vaccination_cleaned.csv','daily':S2/'cases_daily_features.csv','latest':S2/'cases_latest_by_area.csv','cfr':S2/'cases_state_date_cumulative_cfr.csv','test_compare':S2/'testing_case_interval_comparison.csv','vax_reference':S2/'vaccination_analysis_reference.csv','positivity':S3/'stage3_testing_positivity.csv','outliers':S3/'stage3_outlier_summary.csv','correlations':S5/'stage5_correlation_results.csv','state_corr':S5/'stage5_state_correlations.csv','lag':S5/'stage5_lag_analysis.csv','acf':S5/'stage5_temporal_autocorrelation.csv','growth':S4/'stage4_growth_analysis.csv'}
 original_files={x:ROOT/x for x in ['covid_19_india.csv','StatewiseTestingDetails.csv','covid_vaccine_statewise.csv']};original_before={k:sha(p) for k,p in original_files.items()}
 before={k:sha(p) for k,p in src.items()}; stagefiles={str(p.relative_to(ROOT)):sha(p) for d in [S1,S2,S3,S4,S5,ROOT/'p39_stage4_independent_audit',ROOT/'p39_stage5_independent_audit'] for p in d.rglob('*') if p.is_file()};stagefiles.update(original_before)
 audit_folder=ROOT/'p39_stage6_independent_audit';auditfiles={str(p.relative_to(ROOT)):sha(p) for p in audit_folder.rglob('*') if p.is_file()}
 baseline=json.loads((OUT/'stage6_manifest.json').read_text(encoding='utf8'))
 expected_inputs={k:v['sha256'] for k,v in baseline['inputs'].items()}
 expected_prior=baseline['previous_stage_folder_hashes']['hashes']
 expected_audit=baseline.get('independent_audit_hashes',{})
 if before!=expected_inputs:raise AssertionError('Stage 1-5 input hashes differ from the existing Stage 6 manifest; refusing to regenerate.')
 if stagefiles!=expected_prior:raise AssertionError('Previous-stage, audit, or original-source hashes differ from the existing Stage 6 manifest; refusing to regenerate.')
 if expected_audit and auditfiles!=expected_audit:raise AssertionError('Stage 6 independent-audit hashes differ from the Stage 6 manifest; refusing to regenerate.')
 c=pd.read_csv(src['cases']);d=pd.read_csv(src['daily']);t=pd.read_csv(src['testing']);v=pd.read_csv(src['vaccination']);latest=pd.read_csv(src['latest']);f=pd.read_csv(src['cfr']);tc=pd.read_csv(src['test_compare']);q=pd.read_csv(src['positivity']);corrs=pd.read_csv(src['correlations']);sc=pd.read_csv(src['state_corr']);lag=pd.read_csv(src['lag']);growth=pd.read_csv(src['growth']);outliers=pd.read_csv(src['outliers'])
 for df,col in [(c,'date_parsed'),(d,'date_parsed'),(t,'date_parsed'),(v,'updated_on_parsed'),(latest,'date_parsed'),(f,'date_parsed'),(tc,'interval_end'),(tc,'interval_start'),(q,'interval_end'),(q,'interval_start'),(lag,'vax_interval_end'),(lag,'subsequent_days_start'),(growth,'start_date'),(growth,'end_date')]:prepdates(df,col)
 comparable_test=tc[tc.case_interval_match_status.eq('matched')&~tc.state.isin(SPECIAL|AMBIG)].copy()
 positivity_eligible=q[q.interval_positivity_pct.notna()&~q.state.isin(SPECIAL|AMBIG)].copy()
 positivity_coverage=positivity_eligible.groupby('state').interval_end.agg(['min','max'])
 ranking_start=positivity_coverage['min'].max();ranking_end=positivity_coverage['max'].min()
 ranking_states=set(positivity_coverage.index)
 ranking_pos=positivity_eligible[positivity_eligible.state.isin(ranking_states)&positivity_eligible.interval_end.between(ranking_start,ranking_end)]
 ranking_test=comparable_test[comparable_test.state.isin(ranking_states)&comparable_test.interval_end.between(ranking_start,ranking_end)].dropna(subset=['test_avg_daily_samples'])
 if ranking_start>ranking_end or ranking_pos.state.nunique()!=len(ranking_states) or ranking_test.state.nunique()!=len(ranking_states):
  raise AssertionError('Could not form a shared state/UT testing comparison period with valid values for every included label.')
 if ranking_pos.state.nunique()!=34:raise AssertionError(f'Expected 34 comparable state/UTs with valid positivity; found {ranking_pos.state.nunique()}.')
 # Overall trends use eligible one-day observations. Aggregate first, then roll nationally.
 eligible_daily=d[d.analysis_included.astype(bool)&~d.state_or_area.isin(SPECIAL|AMBIG)].copy()
 if eligible_daily.state_or_area.isin(SPECIAL|AMBIG).any():raise AssertionError('Special/ambiguous case labels entered the comparable trend population.')
 overall=eligible_daily.groupby('date_parsed').agg(confirmed=('new_confirmed',lambda s:s.sum(min_count=1)),deaths=('new_deaths',lambda s:s.sum(min_count=1)),recoveries=('new_recoveries',lambda s:s.sum(min_count=1)))
 full_dates=pd.date_range(overall.index.min(),overall.index.max(),freq='D')
 overall=overall.reindex(full_dates).rename_axis('date_parsed').reset_index()
 overall['confirmed_7d']=overall.confirmed.rolling(window=7,min_periods=7).mean()
 if overall.loc[overall.date_parsed.eq(pd.Timestamp('2020-07-28')),'confirmed_7d'].empty:raise AssertionError('Expected rolling-average verification date is missing.')
 for val,title,color,unit in [('confirmed','Daily new confirmed cases',COL['confirmed'],'Cases per day'),('confirmed_7d','National daily confirmed cases — seven-day rolling average',COL['confirmed'],'Cases per day (7-day rolling mean)'),('deaths','Daily new deaths',COL['deaths'],'Deaths per day'),('recoveries','Daily new recoveries',COL['recoveries'],'Recoveries per day')]:
  z=overall.dropna(subset=[val]);fig,ax=plt.subplots(figsize=(12,5));ax.plot(z.date_parsed,z[val],color=color,lw=1.25);ax.set(title=title,xlabel='Date',ylabel=unit);ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'));ax.grid(alpha=.2)
  filters='Seven consecutive calendar dates; calculated after aggregating eligible state/UT daily cases; special/ambiguous labels excluded' if val=='confirmed_7d' else 'One-day changes only; excludes special and ambiguous labels'
  limitations='Undefined windows remain missing; revisions are retained; this is a national reported total, not a wave-boundary series.' if val=='confirmed_7d' else 'Aggregate reported state/UT counts; reporting changes and negative revisions remain; not wave-boundary periods.'
  save(fig,FOLDERS[0],val+'_over_time.png','Overall trends',val,'Stage 2 cases_daily_features.csv',len(z),'Time-series line',unit,filters,limitations)
 # State populations and common comparison date.
 normal=c.loc[~c.state_or_area.isin(SPECIAL|AMBIG)].copy();perstate=normal.groupby('state_or_area').date_parsed.apply(lambda x:set(x.dropna())).to_dict();common=set.intersection(*perstate.values()) if perstate else set();comparison_date=max(common) if common else pd.NaT
 common_rows=normal[normal.date_parsed.eq(comparison_date)]
 for col,title,color,unit in [('confirmed','Top 10 states/UTs by cumulative confirmed cases',COL['confirmed'],'Cumulative confirmed cases'),('deaths','Top 10 states/UTs by cumulative deaths',COL['deaths'],'Cumulative deaths')]:
  top=common_rows.groupby('state_or_area')[col].last().nlargest(10).sort_values();fig,ax=plt.subplots(figsize=(10,6));ax.barh(top.index,top.values,color=color);ax.set(title=f'{title}\nCommon comparison date: {comparison_date:%d %b %Y}',xlabel=unit);ax.grid(axis='x',alpha=.2)
  save(fig,FOLDERS[1],'top10_'+col+'.png','State comparisons',col,'Stage 1 cases_cleaned.csv',len(top),'Horizontal bar',unit,f'Exact common date {comparison_date.date()}; excludes special/ambiguous labels','Totals are not population-standardized; state coverage and population size differ.')
 for col,title,color,unit in [('new_confirmed','Daily confirmed cases by state/UT',COL['confirmed'],'One-day new confirmed cases'),('new_deaths','Daily deaths by state/UT',COL['deaths'],'One-day new deaths')]:
  z=d[d.analysis_included & ~d.state_or_area.isin(AMBIG)].copy();states=sorted(z.state_or_area.unique());ncol=5;nrow=int(np.ceil(len(states)/ncol));fig,axs=plt.subplots(nrow,ncol,figsize=(18,nrow*2.3),sharex=True);axs=np.array(axs).reshape(-1)
  for ax,s in zip(axs,states):
   g=z[z.state_or_area.eq(s)].dropna(subset=[col]);ax.plot(g.date_parsed,g[col],color=color,lw=.75);ax.set_title(s,fontsize=8);ax.tick_params(axis='x',labelsize=6);ax.grid(alpha=.15)
  for ax in axs[len(states):]:ax.remove()
  fig.suptitle(title+' (special and historically ambiguous labels excluded)',y=1.002);save(fig,FOLDERS[1],col+'_small_multiples.png','State comparisons',col,'Stage 2 cases_daily_features.csv',int(z[col].notna().sum()),'State small multiples',unit,'Comparable labels; one-day observations','Raw counts reflect population and reporting differences; negative revisions retained.')
 # CFR at common date where denominator suitable.
 cf=f[(f.date_parsed.eq(comparison_date))&f.cfr_denominator_confirmed.gt(0)&~f.state_or_area.isin(SPECIAL|AMBIG)].groupby('state_or_area').tail(1).sort_values('cfr_percent').tail(15)
 fig,ax=plt.subplots(figsize=(10,6));ax.barh(cf.state_or_area,cf.cfr_percent,color=COL['deaths']);ax.set(title=f'Cumulative CFR by state/UT — {comparison_date:%d %b %Y}',xlabel='CFR (%) = cumulative deaths / cumulative confirmed × 100');ax.grid(axis='x',alpha=.2)
 save(fig,FOLDERS[1],'state_cfr_common_date.png','State comparisons','cfr_percent','Stage 2 cases_state_date_cumulative_cfr.csv',len(cf),'Horizontal bar','Percent',f'Common date; confirmed denominator > 0; top 15 CFR values; excluded special/ambiguous','Observed CFR, not infection fatality rate; only states with valid common-date numerator/denominator.')
 # State distributions, one box per state.
 for col,title,color,unit in [('new_confirmed','Daily confirmed case distribution by state',COL['confirmed'],'One-day new confirmed cases'),('new_deaths','Daily death distribution by state',COL['deaths'],'One-day new deaths')]:
  z=d[d.analysis_included&~d.state_or_area.isin(AMBIG)];states=z.groupby('state_or_area')[col].count().sort_values(ascending=False).index.tolist();vals=[z.loc[z.state_or_area.eq(s),col].dropna() for s in states];fig,ax=plt.subplots(figsize=(17,7));ax.boxplot(vals,showfliers=True);ax.set_xticks(range(1,len(states)+1),states,rotation=75,ha='right',fontsize=8);ax.set(title=title+' — statistical extremes shown',ylabel=unit);ax.grid(axis='y',alpha=.2)
  save(fig,FOLDERS[1],col+'_state_boxplot.png','State comparisons',col,'Stage 2 cases_daily_features.csv',sum(map(len,vals)),'State-wise boxplot',unit,'Excludes special and ambiguous labels; retains negative revisions and outliers','Counts are not population-adjusted; varying coverage affects distributions.')
 # Testing time series and interval distribution.
 dailytest=t.groupby('date_parsed',as_index=False).agg(cumulative_samples=('total_samples',lambda s:s.sum(min_count=1)),daily_sample_changes=('change_total_samples',lambda s:s.sum(min_count=1)),elapsed=('elapsed_days','mean'));dailytest['average_daily_rate']=dailytest.daily_sample_changes/dailytest.elapsed.where(dailytest.elapsed.gt(0))
 fig,ax=plt.subplots(figsize=(12,5));ax.plot(dailytest.date_parsed,dailytest.cumulative_samples,color=COL['testing']);ax.set(title='Reported total samples over time (sum of state cumulative reports)',xlabel='Date',ylabel='Samples');ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'));ax.grid(alpha=.2)
 save(fig,FOLDERS[2],'total_testing_volume_over_time.png','Testing','total_samples','Stage 1 testing_cleaned.csv',int(dailytest.cumulative_samples.notna().sum()),'Time-series line','Cumulative samples reported (summed states)','Sum across state rows; snapshots, not daily sample increments','Coverage changes and cumulative reporting revisions affect the curve.')
 fig,ax=plt.subplots(figsize=(12,5));ax.plot(dailytest.date_parsed,dailytest.average_daily_rate,color=COL['testing']);ax.set(title='Average daily testing rate from interval changes',xlabel='Interval end date',ylabel='Average daily sample change');ax.grid(alpha=.2);ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
 save(fig,FOLDERS[2],'average_daily_testing_rate.png','Testing','change_total_samples / elapsed_days','Stage 1 testing_cleaned.csv',int(dailytest.average_daily_rate.notna().sum()),'Time-series line','Samples per day','State interval changes divided by elapsed days; negative revisions retained','Summed state interval rates; irregular reporting intervals.')
 validpos=q.interval_positivity_pct.dropna();fig,ax=plt.subplots(figsize=(9,5));ax.hist(validpos,bins=50,color=COL['positivity'],edgecolor='white');ax.set(title='Testing interval positivity — full valid range',xlabel='Interval positivity (%)',ylabel='Intervals');ax.grid(axis='y',alpha=.15)
 save(fig,FOLDERS[2],'testing_positivity_full_range.png','Testing','interval_positivity_pct','Stage 3 stage3_testing_positivity.csv',len(validpos),'Histogram','Percent per testing interval','Only calculated positivity observations; invalid intervals remain in source table','Includes out-of-range values; not daily positivity.')
 inpos=validpos[validpos.between(0,100)];excluded=len(validpos)-len(inpos);fig,ax=plt.subplots(figsize=(9,5));ax.hist(inpos,bins=40,color=COL['positivity'],edgecolor='white');ax.set(title=f'Testing interval positivity 0–100% (readable range)\n{excluded} out-of-range observations excluded from this chart only',xlabel='Interval positivity (%)',ylabel='Intervals');ax.grid(axis='y',alpha=.15)
 save(fig,FOLDERS[2],'testing_positivity_in_range.png','Testing','interval_positivity_pct','Stage 3 stage3_testing_positivity.csv',len(inpos),'Histogram','Percent per testing interval','Visual range 0–100%; excluded out-of-range values remain in full-range chart and data','In-range restriction is display-only; no underlying observations removed.')
 pos_time=q.dropna(subset=['interval_positivity_pct']).groupby('interval_end',as_index=False).interval_positivity_pct.median();fig,ax=plt.subplots(figsize=(12,5));ax.plot(pos_time.interval_end,pos_time.interval_positivity_pct,color=COL['positivity']);ax.set(title='Median valid interval positivity over time',xlabel='Testing interval end date',ylabel='Median interval positivity (%)');ax.grid(alpha=.2);ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
 save(fig,FOLDERS[2],'interval_positivity_over_time.png','Testing','interval_positivity_pct','Stage 3 stage3_testing_positivity.csv',len(pos_time),'Time-series line','Percent per interval','Median of valid state intervals per end date','Intervals are irregular and validity-filtered; not daily positivity.')
 # Matched scatter plots use the exact Stage 5 comparable-state sample and keys.
 for analysis,x,title,xlab,color in [('testing_volume_vs_case_rate','test_avg_daily_samples','Testing intensity vs matched interval case rate','Average daily sample change',COL['testing']),('interval_positivity_vs_case_rate','interval_positivity_pct','Testing interval positivity vs matched interval case rate','Interval positivity (%)',COL['positivity'])]:
  z=comparable_test.copy()
  if x=='interval_positivity_pct':z=z.merge(q[['state','interval_start','interval_end','interval_positivity_pct']],on=['state','interval_start','interval_end'],how='left',validate='one_to_one')
  z=z.rename(columns={'case_avg_daily_confirmed_same_interval':'y_case_rate'}).dropna(subset=[x,'y_case_rate'])
  prow=corrs[(corrs.analysis.eq(analysis))&corrs.scope.eq('pooled')]
  pr=prow[prow.method.eq('pearson')].iloc[0];sr=prow[prow.method.eq('spearman')].iloc[0]
  actual_pearson=pearson_corr(z[x],z.y_case_rate);actual_spearman=spearman_corr(z[x],z.y_case_rate)
  if len(z)!=int(pr.n) or len(z)!=int(sr.n) or not np.isclose(actual_pearson,pr.coefficient,atol=1e-10) or not np.isclose(actual_spearman,sr.coefficient,atol=1e-10):
   raise AssertionError(f'Stage 5 correlation sample/coefficient mismatch for {analysis}.')
  fig,ax=plt.subplots(figsize=(7.5,5.5));ax.scatter(z[x],z.y_case_rate,s=10,alpha=.25,color=color)
  if len(z)>1 and z[x].nunique()>1:
   slope,inter=np.polyfit(z[x],z.y_case_rate,1);grid=np.linspace(z[x].min(),z[x].max(),100);ax.plot(grid,inter+slope*grid,color='black',lw=1.3,label='Descriptive linear fit');ax.legend()
  if x=='interval_positivity_pct':
   inrange=z[z[x].between(0,100)];ins=ax.inset_axes([.57,.08,.38,.38]);ins.scatter(inrange[x],inrange.y_case_rate,s=5,alpha=.25,color=color);ins.set_xlim(0,100);ins.set_title(f'0–100% view; n={len(inrange):,}',fontsize=8);ins.tick_params(labelsize=7);ins.grid(alpha=.15)
  ax.set(title=f'{title}\nStage 5 Pearson r={pr.coefficient:.3f}; Spearman ρ={sr.coefficient:.3f}; n={len(z):,}',xlabel=xlab,ylabel='Average daily confirmed case change');ax.grid(alpha=.2)
  save(fig,FOLDERS[2],analysis+'_scatter.png','Testing',f'{x}, case_avg_daily_confirmed_same_interval','Stage 2 exact interval join; Stage 3 positivity; Stage 5 eligible pooled sample',len(z),'Scatter with Stage 5 coefficients and descriptive fit',f'{xlab}; Average daily cases','Exact state/start/end keys; Stage 5 special/ambiguous exclusions; out-of-range positivity retained','Same observations as Stage 5 pooled correlation; association is not causation; intervals are temporally dependent.')
 # State rankings use the latest overlapping valid interval-end window.
 statevol=ranking_test.groupby('state').test_avg_daily_samples.median().sort_values()
 period_label=f'{ranking_start:%d %b %Y}–{ranking_end:%d %b %Y}'
 fig,ax=plt.subplots(figsize=(10,9));ax.barh(statevol.index,statevol.values,color=COL['testing']);ax.set(title=f'Median testing intensity by state/UT\nCommon interval-end window: {period_label} ({len(ranking_states)} states/UTs)',xlabel='Average daily samples per matched interval');ax.grid(axis='x',alpha=.2)
 save(fig,FOLDERS[2],'state_testing_intensity.png','Testing','test_avg_daily_samples','Stage 2 testing_case_interval_comparison.csv',len(statevol),'Horizontal bar','Samples per day',f'All {len(ranking_states)} eligible states/UTs; matched exact intervals ending {period_label}; Stage 5 exclusions','Median of each state/UT matched intervals in the shared window; no per-capita denominators.')
 statepos=ranking_pos.groupby('state').interval_positivity_pct.median().sort_values()
 fig,ax=plt.subplots(figsize=(10,9));ax.barh(statepos.index,statepos.values,color=COL['positivity']);ax.set(title=f'Median valid interval positivity by state/UT\nCommon interval-end window: {period_label} ({len(ranking_states)} states/UTs)',xlabel='Interval positivity (%)');ax.grid(axis='x',alpha=.2)
 save(fig,FOLDERS[2],'state_interval_positivity.png','Testing','interval_positivity_pct','Stage 3 stage3_testing_positivity.csv',len(statepos),'Horizontal bar','Percent per interval',f'All {len(ranking_states)} eligible states/UTs; interval ends {period_label}; special/ambiguous labels and states without valid positivity excluded','Intervals are irregular; includes flagged out-of-range values if they occur in this common window; not daily positivity.')
 # Vaccination national aggregate kept separate; state rows excluded from India line.
 ind=v[v.state.eq('India')].sort_values('updated_on_parsed');statesv=v[~v.state.eq('India')].copy();statesum=statesv.groupby('updated_on_parsed',as_index=False).agg(state_total_doses=('total_doses_administered',lambda s:s.sum(min_count=1)),state_first=('first_dose_administered',lambda s:s.sum(min_count=1)),state_second=('second_dose_administered',lambda s:s.sum(min_count=1)))
 fig,ax=plt.subplots(figsize=(12,5));ax.plot(ind.updated_on_parsed,ind.total_doses_administered,color=COL['vax'],label='India aggregate');ax.plot(statesum.updated_on_parsed,statesum.state_total_doses,color=COL['gray'],ls='--',label='Sum of state/UT rows');ax.set(title='Cumulative vaccination doses reported',xlabel='Updated on',ylabel='Doses administered');ax.legend();ax.grid(alpha=.2);ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
 save(fig,FOLDERS[3],'cumulative_vaccination_doses.png','Vaccination','total_doses_administered','Stage 1 vaccination_cleaned.csv',len(ind)+len(statesum),'Time-series line','Cumulative doses','India aggregate plotted separately from state/UT sum','State sum may be incomplete due missing values; not coverage per capita.')
 fig,ax=plt.subplots(figsize=(12,5));ax.plot(ind.updated_on_parsed,ind.first_dose_administered,color=COL['vax'],label='First dose');ax.plot(ind.updated_on_parsed,ind.second_dose_administered,color=COL['second'],label='Second dose');ax.set(title='India first-dose and second-dose trends',xlabel='Updated on',ylabel='Cumulative doses administered');ax.legend();ax.grid(alpha=.2);ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
 save(fig,FOLDERS[3],'india_first_vs_second_dose.png','Vaccination','first_dose_administered, second_dose_administered','Stage 1 vaccination_cleaned.csv',len(ind),'Two-series time line','Cumulative doses','India aggregate only; missing rows remain gaps','Dose counts are not unique-person coverage; revisions may occur.')
 # State dose levels at latest common date among ordinary state labels.
 vstate=statesv[~statesv.state.isin(AMBIG)].dropna(subset=['total_doses_administered']).copy();sets=vstate.groupby('state').updated_on_parsed.apply(lambda x:set(x.dropna())).to_dict();vcommon=set.intersection(*sets.values()) if sets else set();vdate=max(vcommon) if vcommon else pd.NaT;vv=vstate[vstate.updated_on_parsed.eq(vdate)].groupby('state').total_doses_administered.last().dropna().nlargest(20).sort_values();fig,ax=plt.subplots(figsize=(10,7));ax.barh(vv.index,vv.values,color=COL['vax']);ax.set(title=f'State/UT cumulative doses on latest common reported date {vdate:%d %b %Y}',xlabel='Doses administered');ax.grid(axis='x',alpha=.2)
 save(fig,FOLDERS[3],'state_cumulative_doses_common_date.png','Vaccination','total_doses_administered','Stage 1 vaccination_cleaned.csv',len(vv),'Horizontal bar','Doses','India, starred/ambiguous labels excluded; exact common date','Raw doses, not per-capita coverage; missingness and revisions apply.')
 vchange=statesv.groupby('updated_on_parsed',as_index=False).agg(change=('change_total_doses_administered',lambda s:s.sum(min_count=1)));fig,ax=plt.subplots(figsize=(12,5));ax.plot(vchange.updated_on_parsed,vchange.change,color=COL['vax']);ax.axhline(0,color='black',lw=.7);ax.set(title='Reported vaccination interval dose changes (state rows)',xlabel='Updated on',ylabel='Interval dose change (sum of reports)');ax.grid(alpha=.2);ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
 save(fig,FOLDERS[3],'vaccination_interval_changes.png','Vaccination','change_total_doses_administered','Stage 1 vaccination_cleaned.csv',len(vchange),'Time-series line','Doses per reporting interval','India aggregate separated; negative revisions retained','Intervals vary; sums across state reports are not daily counts.')
 fig,ax=plt.subplots(figsize=(7.5,5.5));ax.scatter(lag.vax_avg_daily_dose_change,lag.subsequent_7d_mean_new_confirmed,s=10,alpha=.25,color=COL['vax']);ax.set(title='Vaccination interval change vs following 7-day cases\nExploratory timing; not causal',xlabel='Average daily dose change in vaccine interval',ylabel='Mean one-day confirmed cases over following 7 days');ax.grid(alpha=.2)
 save(fig,FOLDERS[3],'vaccination_vs_following_cases.png','Vaccination','vax_avg_daily_dose_change, subsequent_7d_mean_new_confirmed','Stage 5 stage5_lag_analysis.csv',len(lag),'Lagged scatter','Doses/day; cases/day','Exact state labels; next seven days only; negative vaccine revisions included','Seven-day follow-up is exploratory, not a proven biological lag; confounding and temporal dependence.')
 # Distributions, boxplots, positivity views.
 case_distribution=d[d.analysis_included.astype(bool)&~d.state_or_area.isin(SPECIAL|AMBIG)].copy()
 distributions=[('daily_confirmed','new_confirmed',case_distribution,'Daily confirmed cases','Cases per day',COL['confirmed']),('daily_deaths','new_deaths',case_distribution,'Daily deaths','Deaths per day',COL['deaths']),('daily_recoveries','new_recoveries',case_distribution,'Daily recoveries','Recoveries per day',COL['recoveries']),('testing_volume','change_total_samples',t,'Testing interval volume changes','Samples per interval',COL['testing'])]
 for name,col,df,title,unit,color in distributions:
  vals=pd.to_numeric(df[col],errors='coerce').dropna();fig,ax=plt.subplots(figsize=(8,5));ax.hist(vals,bins=50,color=color,edgecolor='white');ax.set(title=title+' — full distribution',xlabel=unit,ylabel='Observations');ax.grid(axis='y',alpha=.15)
  is_case=df is case_distribution
  save(fig,FOLDERS[4],name+'_histogram.png','Distribution',col,'Stage 2 cases_daily_features.csv' if is_case else 'Stage 1 testing_cleaned.csv',len(vals),'Histogram',unit,'Comparable genuine state/UT observations; special and ambiguous labels excluded; missing values omitted' if is_case else 'Missing values excluded from plotted numeric vector only','Outliers and negative revisions retained; distribution is highly skewed where evident.')
 for col,title,unit,df,source in [('new_confirmed','Daily confirmed cases','Cases per day',case_distribution,'Stage 2 cases_daily_features.csv'),('new_deaths','Daily deaths','Deaths per day',case_distribution,'Stage 2 cases_daily_features.csv'),('change_total_samples','Testing interval sample change','Samples per interval',t,'Stage 1 testing_cleaned.csv'),('interval_positivity_pct','Testing interval positivity','Percent per interval',q,'Stage 3 stage3_testing_positivity.csv')]:
  vals=pd.to_numeric(df[col],errors='coerce').dropna();fig,ax=plt.subplots(figsize=(7,4));ax.boxplot(vals,orientation='horizontal',showfliers=True);ax.set(title=title+' — outlier flags retained',xlabel=unit);ax.grid(axis='x',alpha=.2)
  filters='Comparable genuine state/UT observations; special/ambiguous labels excluded; no outlier exclusions' if source=='Stage 2 cases_daily_features.csv' else 'Missing numeric values omitted; no outlier exclusions'
  save(fig,FOLDERS[4],'boxplot_'+col+'.png','Distribution',col,source,len(vals),'Boxplot',unit,filters,'Statistical outliers are flags, not automatically data errors.')
 # Correlation visuals use the Stage 5 eligible states and exact interval keys.
 matched=comparable_test.merge(q[['state','interval_start','interval_end','interval_positivity_pct']],on=['state','interval_start','interval_end'],how='left',validate='one_to_one')
 hdata=pd.DataFrame({'Testing volume':matched.test_avg_daily_samples,'Interval positivity':matched.interval_positivity_pct,'Case rate':matched.case_avg_daily_confirmed_same_interval})
 matrix=pd.DataFrame(index=hdata.columns,columns=hdata.columns,dtype=float);pair_counts=pd.DataFrame(index=hdata.columns,columns=hdata.columns,dtype=int)
 for left in hdata.columns:
  for right in hdata.columns:
   pair=hdata[[left,right]].dropna();pair_counts.loc[left,right]=len(pair)
   matrix.loc[left,right]=1.0 if left==right and len(pair)>0 else spearman_corr(pair[left],pair[right])
 fig,ax=plt.subplots(figsize=(7,6));im=ax.imshow(matrix.astype(float),vmin=-1,vmax=1,cmap='coolwarm');ax.set_xticks(range(len(matrix.columns)),matrix.columns,rotation=35,ha='right');ax.set_yticks(range(len(matrix.columns)),matrix.columns)
 for i,left in enumerate(matrix.index):
  for k,right in enumerate(matrix.columns):ax.text(k,i,f'{matrix.loc[left,right]:.2f}\nn={pair_counts.loc[left,right]:,}',ha='center',va='center',fontsize=8)
 fig.colorbar(im,ax=ax,label='Spearman rho');ax.set_title('Spearman correlations — Stage 5 eligible matched intervals');save(fig,FOLDERS[5],'correlation_heatmap.png','Correlation',','.join(matrix.columns),'Stage 2 exact interval join + Stage 3 positivity; Stage 5 eligibility',int(len(matched)),'Pairwise Spearman heatmap','Rho; pairwise n shown in cells','Special/ambiguous labels excluded; pairwise complete exact matched intervals','Testing volume/case and positivity/case cells use Stage 5 pair populations; positivity outliers retained; association is not causation.')
 for x,name,title,xlab,col,analysis in [('test_avg_daily_samples','testing_volume_case_rate','Testing volume vs matched case rate','Average daily samples',COL['testing'],'testing_volume_vs_case_rate'),('interval_positivity_pct','positivity_case_rate','Interval positivity vs matched case rate','Interval positivity (%)',COL['positivity'],'interval_positivity_vs_case_rate')]:
  z=matched.dropna(subset=[x,'case_avg_daily_confirmed_same_interval']);y='case_avg_daily_confirmed_same_interval';rrow=corrs[(corrs.analysis.eq(analysis))&corrs.scope.eq('pooled')]
  pr=rrow[rrow.method.eq('pearson')].iloc[0];sr=rrow[rrow.method.eq('spearman')].iloc[0]
  if len(z)!=int(pr.n) or len(z)!=int(sr.n) or not np.isclose(pearson_corr(z[x],z[y]),pr.coefficient,atol=1e-10) or not np.isclose(spearman_corr(z[x],z[y]),sr.coefficient,atol=1e-10):
   raise AssertionError(f'Correlation chart data do not match Stage 5 for {analysis}.')
  fig,ax=plt.subplots(figsize=(7.5,5.5));ax.scatter(z[x],z[y],s=9,alpha=.25,color=col)
  if z[x].nunique()>1:
   sl,ic=np.polyfit(z[x],z[y],1);xx=np.linspace(z[x].min(),z[x].max(),80);ax.plot(xx,ic+sl*xx,color='black',label='Descriptive linear fit');ax.legend()
  if x=='interval_positivity_pct':
   inrange=z[z[x].between(0,100)];ins=ax.inset_axes([.57,.08,.38,.38]);ins.scatter(inrange[x],inrange[y],s=5,alpha=.25,color=col);ins.set_xlim(0,100);ins.set_title(f'0–100% view; n={len(inrange):,}',fontsize=8);ins.tick_params(labelsize=7);ins.grid(alpha=.15)
  ax.set(title=f'{title}\nStage 5 Pearson r={pr.coefficient:.3f}; Spearman ρ={sr.coefficient:.3f}; n={len(z):,}',xlabel=xlab,ylabel='Average daily confirmed case change');ax.grid(alpha=.2)
  save(fig,FOLDERS[5],name+'.png','Correlation',f'{x}, case_avg_daily_confirmed_same_interval','Stage 2 exact interval join; Stage 3 positivity; Stage 5 eligible pooled sample',len(z),'Scatter with Stage 5 coefficients and descriptive fit',f'{xlab}; Average daily cases','Exact state/start/end keys; Stage 5 special/ambiguous exclusions; out-of-range positivity retained','Same observations as Stage 5 pooled correlation; association is not causation; intervals are temporally dependent.')
 for x,y,name,title,color in [('new_confirmed','new_deaths','daily_cases_deaths','Daily confirmed cases vs deaths',COL['deaths']),('new_confirmed','new_recoveries','daily_cases_recoveries','Daily confirmed cases vs recoveries',COL['recoveries'])]:
  z=d[d.analysis_included.astype(bool)&~d.state_or_area.isin(SPECIAL|AMBIG)&d.elapsed_days.eq(1)].dropna(subset=[x,y]);analysis='daily_deaths_vs_confirmed' if y=='new_deaths' else 'daily_recoveries_vs_confirmed';cr=corrs[(corrs.analysis.eq(analysis))&corrs.scope.eq('pooled')];pr=cr[cr.method.eq('pearson')].iloc[0];sr=cr[cr.method.eq('spearman')].iloc[0]
  if len(z)!=int(pr.n) or len(z)!=int(sr.n) or not np.isclose(pearson_corr(z[x],z[y]),pr.coefficient,atol=1e-10) or not np.isclose(spearman_corr(z[x],z[y]),sr.coefficient,atol=1e-10):raise AssertionError(f'Daily correlation chart data do not match Stage 5 for {analysis}.')
  fig,ax=plt.subplots(figsize=(7,5));ax.scatter(z[x],z[y],s=9,alpha=.25,color=color);ax.set(title=f'{title}\nPearson r={pr.coefficient:.3f}; Spearman ρ={sr.coefficient:.3f}; n={len(z):,}',xlabel='One-day new confirmed cases',ylabel='One-day new '+('deaths' if y=='new_deaths' else 'recoveries'));ax.grid(alpha=.2)
  save(fig,FOLDERS[5],name+'.png','Correlation',f'{x}, {y}','Stage 2 cases_daily_features.csv; Stage 5 correlations',len(z),'Scatter','Cases/day; outcome/day','Exact one-day observations; comparable state labels','Repeated state-day observations; association only.')
 validstates=sc[(sc.minimum_n_met)&(sc.method=='pearson')];vstates=validstates[validstates.analysis=='testing_volume_vs_case_rate'].sort_values('coefficient');fig,ax=plt.subplots(figsize=(10,7));ax.barh(vstates.state,vstates.coefficient,color=COL['testing']);ax.axvline(0,color='black',lw=.7);ax.set(title='State-wise Pearson correlation: testing volume vs case rate (n ≥ 30)',xlabel='Pearson r');ax.grid(axis='x',alpha=.2)
 save(fig,FOLDERS[5],'state_correlation_comparison.png','Correlation','Pearson coefficient by state','Stage 5 stage5_state_correlations.csv',len(vstates),'Horizontal bar','Pearson r','Pearson rows with n≥30; ambiguous/special labels excluded','State time-series p-values are autocorrelation-sensitive; association is not causation.')
 # Early growth 7 x 5 small-multiples, actual observations and model lines.
 ncol=5;nrow=int(np.ceil(len(growth)/ncol));fig,axs=plt.subplots(nrow,ncol,figsize=(18,nrow*2.8));axs=np.array(axs).reshape(-1)
 for ax,rr in zip(axs,growth.itertuples(index=False)):
  g=d[(d.state_or_area==rr.state)&(d.date_parsed.between(pd.Timestamp(rr.start_date),pd.Timestamp(rr.end_date)))].sort_values('date_parsed');x=np.arange(len(g));y=g.new_confirmed.to_numpy(float);ax.plot(x,y,'o-',ms=2,lw=.7,color=COL['confirmed']);ax.plot(x,np.exp(rr.intercept+np.log1p(rr.daily_growth_rate)*x),'--',lw=1,color=COL['deaths']);ax.set_title(f'{rr.state}\nR²={rr.r_squared:.2f}',fontsize=8);ax.tick_params(labelsize=6);ax.grid(alpha=.15)
 for ax in axs[len(growth):]:ax.remove()
 fig.suptitle('Exploratory first-14-day log-linear fits (not wave definitions); 26/35 R²<0.5, 9/35 growth≤0',y=1.002);save(fig,FOLDERS[6],'early_growth_fits_small_multiples.png','Growth','new_confirmed, fitted exponential','Stage 2 cases_daily_features.csv + Stage 4 stage4_growth_analysis.csv',int(growth.observations.sum()),'State small multiples with fitted curve','Cases/day','35 exploratory state models; 14-day rule from Stage 4','26 fits have R²<0.5; 9 estimated nonpositive; weak fits are not exponential-growth evidence.')
 # Catalogue, calculated assertions, report, and manifest.
 cat=pd.DataFrame(CAT);cat.to_csv(OUT/'stage6_chart_catalogue.csv',index=False)
 after={k:sha(p) for k,p in src.items()};original_after={k:sha(p) for k,p in original_files.items()};stageafter={str(p.relative_to(ROOT)):sha(p) for d0 in [S1,S2,S3,S4,S5,ROOT/'p39_stage4_independent_audit',ROOT/'p39_stage5_independent_audit'] for p in d0.rglob('*') if p.is_file()};stageafter.update(original_after);auditafter={str(p.relative_to(ROOT)):sha(p) for p in audit_folder.rglob('*') if p.is_file()}
 imagechecks=[]
 for r in CAT:
  p=OUT/r['chart_filename']
  try:
   with Image.open(p) as im:im.verify()
   with Image.open(p) as im:ok=im.width>=1600 and im.height>=900 and im.format=='PNG';imagechecks.append({'file':r['chart_filename'],'opens':True,'width':im.width,'height':im.height,'format':im.format,'resolution_ok':ok,'nonempty':p.stat().st_size>10000})
  except Exception as e:imagechecks.append({'file':r['chart_filename'],'opens':False,'error':str(e)})
 chart_hash=[sha(OUT/r['chart_filename']) for r in CAT]
 chart_counts=cat.set_index('chart_filename').observation_count.to_dict()
 comparable_panel=d[d.analysis_included.astype(bool)&~d.state_or_area.isin(SPECIAL|AMBIG)]
 state_corr_count=len(vstates)
 expected_chart_counts={
  'charts/01_overall_trends/confirmed_over_time.png':int(overall.confirmed.notna().sum()),
  'charts/01_overall_trends/confirmed_7d_over_time.png':int(overall.confirmed_7d.notna().sum()),
  'charts/01_overall_trends/deaths_over_time.png':int(overall.deaths.notna().sum()),
  'charts/01_overall_trends/recoveries_over_time.png':int(overall.recoveries.notna().sum()),
  'charts/02_state_comparisons/top10_confirmed.png':10,
  'charts/02_state_comparisons/top10_deaths.png':10,
  'charts/02_state_comparisons/new_confirmed_small_multiples.png':int(comparable_panel.new_confirmed.notna().sum()),
  'charts/02_state_comparisons/new_deaths_small_multiples.png':int(comparable_panel.new_deaths.notna().sum()),
  'charts/02_state_comparisons/state_cfr_common_date.png':len(cf),
  'charts/02_state_comparisons/new_confirmed_state_boxplot.png':int(comparable_panel.new_confirmed.notna().sum()),
  'charts/02_state_comparisons/new_deaths_state_boxplot.png':int(comparable_panel.new_deaths.notna().sum()),
  'charts/03_testing/total_testing_volume_over_time.png':int(dailytest.cumulative_samples.notna().sum()),
  'charts/03_testing/average_daily_testing_rate.png':int(dailytest.average_daily_rate.notna().sum()),
  'charts/03_testing/testing_positivity_full_range.png':int(validpos.size),
  'charts/03_testing/testing_positivity_in_range.png':int(inpos.size),
  'charts/03_testing/interval_positivity_over_time.png':len(pos_time),
  'charts/03_testing/testing_volume_vs_case_rate_scatter.png':int((comparable_test.test_avg_daily_samples.notna()&comparable_test.case_avg_daily_confirmed_same_interval.notna()).sum()),
  'charts/03_testing/interval_positivity_vs_case_rate_scatter.png':int(len(comparable_test.merge(q[['state','interval_start','interval_end','interval_positivity_pct']],on=['state','interval_start','interval_end'],how='left',validate='one_to_one').dropna(subset=['interval_positivity_pct','case_avg_daily_confirmed_same_interval']))),
  'charts/03_testing/state_testing_intensity.png':len(statevol),
  'charts/03_testing/state_interval_positivity.png':len(statepos),
  'charts/04_vaccination/cumulative_vaccination_doses.png':len(ind)+len(statesum),
  'charts/04_vaccination/india_first_vs_second_dose.png':len(ind),
  'charts/04_vaccination/state_cumulative_doses_common_date.png':len(vv),
  'charts/04_vaccination/vaccination_interval_changes.png':len(vchange),
  'charts/04_vaccination/vaccination_vs_following_cases.png':len(lag),
  'charts/05_distribution/daily_confirmed_histogram.png':int(case_distribution.new_confirmed.notna().sum()),
  'charts/05_distribution/daily_deaths_histogram.png':int(case_distribution.new_deaths.notna().sum()),
  'charts/05_distribution/daily_recoveries_histogram.png':int(case_distribution.new_recoveries.notna().sum()),
  'charts/05_distribution/testing_volume_histogram.png':int(t.change_total_samples.notna().sum()),
  'charts/05_distribution/boxplot_new_confirmed.png':int(case_distribution.new_confirmed.notna().sum()),
  'charts/05_distribution/boxplot_new_deaths.png':int(case_distribution.new_deaths.notna().sum()),
  'charts/05_distribution/boxplot_change_total_samples.png':int(t.change_total_samples.notna().sum()),
  'charts/05_distribution/boxplot_interval_positivity_pct.png':int(validpos.size),
  'charts/06_correlation/correlation_heatmap.png':len(matched),
  'charts/06_correlation/testing_volume_case_rate.png':int((matched.test_avg_daily_samples.notna()&matched.case_avg_daily_confirmed_same_interval.notna()).sum()),
  'charts/06_correlation/positivity_case_rate.png':int(len(matched.dropna(subset=['interval_positivity_pct','case_avg_daily_confirmed_same_interval']))),
  'charts/06_correlation/daily_cases_deaths.png':int(comparable_panel.dropna(subset=['new_confirmed','new_deaths']).shape[0]),
  'charts/06_correlation/daily_cases_recoveries.png':int(comparable_panel.dropna(subset=['new_confirmed','new_recoveries']).shape[0]),
  'charts/06_correlation/state_correlation_comparison.png':state_corr_count,
  'charts/07_growth/early_growth_fits_small_multiples.png':int(growth.observations.sum()),
 }
 catalogue_counts_match=set(expected_chart_counts)==set(chart_counts) and all(chart_counts[key]==value for key,value in expected_chart_counts.items())
 daily_totals=eligible_daily.groupby('date_parsed').new_confirmed.agg(lambda s:s.sum(min_count=1)).reindex(full_dates)
 independent_roll=daily_totals.rolling(7,min_periods=7).mean()
 roll_valid=daily_totals.notna().rolling(7,min_periods=7).sum().eq(7)
 roll_dates=overall.set_index('date_parsed').confirmed_7d
 roll_after_mismatches=int((~np.isclose(roll_dates[roll_valid],independent_roll[roll_valid],rtol=0,atol=1e-10)).sum())
 old_roll=d[~d.state_or_area.isin(SPECIAL|AMBIG)].groupby('date_parsed').new_confirmed_rolling_7d_avg.sum().reindex(full_dates)
 old_mismatch_mask=roll_valid&old_roll.notna()&~np.isclose(old_roll,independent_roll,rtol=0,atol=1e-8)
 legacy_daily_totals=eligible_daily.groupby('date_parsed').new_confirmed.sum().reindex(full_dates)
 legacy_roll=legacy_daily_totals.rolling(7,min_periods=7).mean()
 legacy_roll_valid=legacy_daily_totals.notna().rolling(7,min_periods=7).sum().eq(7)
 legacy_mismatches=int((~np.isclose(old_roll[legacy_roll_valid],legacy_roll[legacy_roll_valid],rtol=0,atol=1e-8)).sum())
 july_value=float(roll_dates.loc[pd.Timestamp('2021-07-28')])
 rolling_checks={'expected_2021_07_28':37154.57142857143,'actual_2021_07_28':july_value,'value_matches_expected':bool(np.isclose(july_value,37154.57142857143,atol=.1)),'valid_7_day_windows':int(roll_valid.sum()),'mismatching_dates_before_on_strict_valid_windows':int(old_mismatch_mask.sum()),'legacy_default_sum_windows':int(legacy_roll_valid.sum()),'mismatching_dates_before_reproducing_legacy_default_sum':legacy_mismatches,'invalid_windows_displayed_as_zero_before':int((~roll_valid&old_roll.eq(0)).sum()),'mismatching_dates_after':roll_after_mismatches,'invalid_windows_displayed_as_zero_after':int((~roll_valid&roll_dates.eq(0)).sum()),'invalid_windows_nonmissing_after':int((~roll_valid&roll_dates.notna()).sum())}
 correlation_checks={}
 for analysis,xcol in [('testing_volume_vs_case_rate','test_avg_daily_samples'),('interval_positivity_vs_case_rate','interval_positivity_pct')]:
  frame=comparable_test
  if xcol=='interval_positivity_pct':frame=frame.merge(q[['state','interval_start','interval_end','interval_positivity_pct']],on=['state','interval_start','interval_end'],how='left',validate='one_to_one')
  z=frame.dropna(subset=[xcol,'case_avg_daily_confirmed_same_interval']);rr=corrs[(corrs.analysis.eq(analysis))&corrs.scope.eq('pooled')]
  pr=rr[rr.method.eq('pearson')].iloc[0];sr=rr[rr.method.eq('spearman')].iloc[0]
  correlation_checks[analysis]={'actual_n':len(z),'stage5_n':int(pr.n),'pearson_actual':pearson_corr(z[xcol],z.case_avg_daily_confirmed_same_interval),'pearson_stage5':float(pr.coefficient),'spearman_actual':spearman_corr(z[xcol],z.case_avg_daily_confirmed_same_interval),'spearman_stage5':float(sr.coefficient),'n_matches':bool(len(z)==int(pr.n)==int(sr.n)),'coefficients_match':bool(np.isclose(pearson_corr(z[xcol],z.case_avg_daily_confirmed_same_interval),pr.coefficient,atol=1e-10) and np.isclose(spearman_corr(z[xcol],z.case_avg_daily_confirmed_same_interval),sr.coefficient,atol=1e-10))}
  if not correlation_checks[analysis]['n_matches'] or not correlation_checks[analysis]['coefficients_match']:raise AssertionError(f'Correlation validation failed for {analysis}.')
 dist_counts={x:int(case_distribution[x].notna().sum()) for x in ['new_confirmed','new_deaths','new_recoveries']}
 dist_labels=case_distribution.loc[case_distribution.state_or_area.isin(SPECIAL|AMBIG),'state_or_area'].unique().tolist()
 excluded_dist=d.loc[d.new_confirmed.notna()&~d.state_or_area.isin(SPECIAL|AMBIG)].shape[0]
 positivity_excluded_labels=sorted(set(q.state)&(SPECIAL|AMBIG))
 old_outputs=baseline['outputs'];unaffected_chart_hashes_match=True;unchanged_chart_count=0
 for rel,info in old_outputs.items():
  normalized_rel=rel.replace('\\','/')
  if normalized_rel.startswith('charts/') and Path(normalized_rel).name not in TARGETED_CHARTS:
   unchanged_chart_count+=1
   target=OUT.joinpath(*normalized_rel.split('/'))
   if not target.exists() or sha(target)!=info['sha256']:unaffected_chart_hashes_match=False
 validations={
  'input_row_counts_match':len(c)==18110 and len(t)==16335 and len(v)==7845,
  'input_hashes_match_manifest':before==expected_inputs and after==expected_inputs,
  'previous_stage_and_audit_hashes_unchanged':stagefiles==expected_prior and stageafter==expected_prior,
  'stage6_independent_audit_unchanged':auditfiles==auditafter and (not expected_audit or auditfiles==expected_audit),
  'original_csv_hashes_match_manifest':original_before=={Path(k).name:v for k,v in expected_prior.items() if Path(k).name in original_files} and original_after==original_before,
  'targeted_chart_regeneration_preserved_other_chart_hashes':unaffected_chart_hashes_match,
  'national_rolling_average_correct':rolling_checks['value_matches_expected'] and rolling_checks['mismatching_dates_after']==0,
  'missing_rolling_windows_not_zero_filled':rolling_checks['invalid_windows_displayed_as_zero_after']==0 and rolling_checks['invalid_windows_nonmissing_after']==0,
  'stage5_correlation_samples_and_coefficients_match':all(v0['n_matches'] and v0['coefficients_match'] for v0 in correlation_checks.values()),
  'ranking_period_is_common_and_has_all_eligible_states':ranking_start<=ranking_end and ranking_pos.state.nunique()==len(ranking_states)==34 and ranking_test.state.nunique()==len(ranking_states),
  'positivity_rankings_exclude_ambiguous_labels':not bool(set(statepos.index)&(SPECIAL|AMBIG)),
  'case_distributions_exclude_special_ambiguous':all(x==17540 for x in dist_counts.values()) and not bool(set(case_distribution.state_or_area)&(SPECIAL|AMBIG)),
  'catalogue_counts_match_calculated_plotted_rows':catalogue_counts_match,
  'all_40_charts_and_catalogue_present':len(CAT)==40 and len(cat)==40 and set(cat.chart_filename)=={r['chart_filename'] for r in CAT},
  'all_chart_images_open_and_resolution_ok':all(x.get('opens') and x.get('resolution_ok') and x.get('nonempty') for x in imagechecks),
 }
 failed=[name for name,value in validations.items() if not value]
 if failed:raise AssertionError('Stage 6 validation failures: '+', '.join(failed))
 checks={'run_mode':'targeted' if TARGETED_MODE else 'full','chart_count':len(CAT),'targeted_charts_regenerated':sorted(TARGETED_CHARTS) if TARGETED_MODE else 'all','unaffected_chart_count':unchanged_chart_count if TARGETED_MODE else 0,'validations':validations,'rolling_average':rolling_checks,'testing_comparison_period':{'start':ranking_start,'end':ranking_end,'eligible_states':len(ranking_states),'state_labels':sorted(ranking_states),'testing_matched_rows':len(ranking_test),'positivity_rows':len(ranking_pos),'testing_rows_per_state_min':int(ranking_test.groupby('state').size().min()),'testing_rows_per_state_max':int(ranking_test.groupby('state').size().max()),'positivity_rows_per_state_min':int(ranking_pos.groupby('state').size().min()),'positivity_rows_per_state_max':int(ranking_pos.groupby('state').size().max()),'excluded_ambiguous_special_labels':positivity_excluded_labels,'states_without_valid_positivity':sorted(set(comparable_test.state)-ranking_states)},'correlation_checks':correlation_checks,'case_distribution_counts':dist_counts,'excluded_case_rows_from_all_label_population':int(d.new_confirmed.notna().sum()-dist_counts['new_confirmed']),'excluded_case_label_counts':d.loc[d.new_confirmed.notna()&d.state_or_area.isin(SPECIAL|AMBIG)].groupby('state_or_area').size().to_dict(),'positivity_display':{'valid_values':int(validpos.size),'in_range_values':int(inpos.size),'out_of_range_values':excluded,'maximum_percent':float(validpos.max()),'out_of_range_retained_in_full_chart':bool(validpos.size==inpos.size+excluded)},'manifest_integrity':{'inputs':len(before),'outputs_previous_manifest':len(baseline['outputs']),'previous_hash_inventory':len(stagefiles),'original_csv_count':len(original_before),'stage6_independent_audit_files':len(auditfiles)},'catalogue_expected_counts':expected_chart_counts,'catalogue_counts_match_calculated_plotted_rows':catalogue_counts_match,'image_checks':imagechecks,'duplicate_chart_hashes':len(chart_hash)-len(set(chart_hash)),'unmatched_test_case_intervals':int(tc.case_interval_match_status.ne('matched').sum()),'negative_case_revision_rows_preserved':int(c[['negative_change_confirmed','negative_change_deaths','negative_change_cured']].any(axis=1).sum()),'negative_testing_revisions_preserved':int(t[['negative_change_total_samples','negative_change_negative','negative_change_positive']].any(axis=1).sum()),'negative_vaccination_lag_rows_included':int(lag.negative_vax_revision.sum())}
 dump(OUT/'stage6_quality_checks.json',checks)
 report=f'''# P39 Stage 6 — Final data visualisation

Created {len(CAT)} charts across seven catalogue categories. All charts are 300-DPI PNGs. Charts use Stage 1–5 outputs; no earlier analysis was recreated. The catalogue records data sources, variables, observations, units, filters and limitations.

## Groups and interpretation

- **Overall trends:** daily one-day case, death and recovery changes use comparable state/UT rows. The national confirmed-case seven-day average is calculated after summing eligible state/UT daily counts by date; a value is shown only when all seven consecutive daily totals are valid. Special and historically ambiguous labels are excluded from comparable totals.
- **State comparisons:** top-ten cumulative case/death totals and CFR use the latest common date ({comparison_date:%d %b %Y}). The testing intensity and interval positivity rankings use the shared interval-end window {period_label} and {len(ranking_states)} eligible state/UTs. All {len(statepos)} eligible state/UTs are plotted. The ambiguous DNH/DD label and {len(checks['testing_comparison_period']['states_without_valid_positivity'])} state without valid positivity ({', '.join(checks['testing_comparison_period']['states_without_valid_positivity']) or 'none'}) are excluded from those rankings. Counts are not population-adjusted.
- **Testing:** cumulative total samples are snapshots summed across states; average daily testing rates use changes divided by elapsed days. Positivity is change Positive / change TotalSamples per interval, not daily positivity. The 0–100% histogram excludes {excluded} out-of-range observations from that view only; the full-range chart and source retain them.
- **Vaccination:** the India aggregate remains separate from state/UT rows. The state comparison uses the latest common date ({vdate:%d %b %Y}); values are doses, not population coverage. Negative revisions remain shown. The following-seven-day association is exploratory and not causal.
- **Distributions:** case histograms and boxplots show {dist_counts['new_confirmed']:,} comparable state/UT observations per measure; {checks['excluded_case_rows_from_all_label_population']:,} special/ambiguous observations are omitted from these comparable charts and remain in Stage 2 source data. Statistical extremes and negative revisions are retained.
- **Correlation:** testing/case scatter charts use the exact Stage 5 eligible state and interval rows. Titles show Stage 5 coefficients and the same sample size as the plotted points. The heatmap reports pairwise sample sizes. Temporal dependence limits nominal inference; correlation does not establish causation.
- **Early growth:** 35 exploratory models are shown; 26 have R² below 0.5 and 9 have nonpositive estimated growth. These are not wave definitions.

## Wave limitation

No previous stage documents defensible wave boundaries. Charts do not label periods as official waves. Peaks remain descriptive; no wave dates were invented.

## Validation and rerun

The rolling calculation now has {rolling_checks['valid_7_day_windows']} valid seven-day windows and zero mismatches against an independent aggregate-then-roll calculation. On 28 July 2021 it is {july_value:,.1f} cases/day. The previous state-rollup method differed on {rolling_checks['mismatching_dates_before_on_strict_valid_windows']} of those strict valid windows. Reproducing the old default-sum treatment gives {rolling_checks['legacy_default_sum_windows']} windows and {rolling_checks['mismatching_dates_before_reproducing_legacy_default_sum']} mismatches; the old chart also showed zero for {rolling_checks['invalid_windows_displayed_as_zero_before']} early all-missing windows. After correction, undefined windows are missing and zero invalid windows are plotted as zero.

Quality checks assert row counts and hashes, rolling calculations and missing windows, Stage 5 correlation sample sizes and coefficients, the common testing comparison period, state exclusions, comparable-distribution counts, catalogue counts, image integrity, and preservation of earlier files. This targeted run regenerated only the 13 affected charts; the other 27 charts were hash-checked and left unchanged. Running `stage6_visualisation.py --targeted` regenerates only those 13 charts but updates the catalogue, report, quality checks and manifest. A normal run overwrites all generated Stage 6 outputs. The manifest records hashes and sizes for inputs and outputs, and does not hash itself.
'''
 (OUT/'stage6_report.md').write_text(report,encoding='utf8')
 outputs=[p for p in OUT.rglob('*') if p.is_file() and p.name!='stage6_manifest.json'];manifest={'inputs':{k:{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':before[k]} for k,p in src.items()},'previous_stage_folder_hashes':{'file_count':len(stagefiles),'hashes':stagefiles},'independent_audit_hashes':auditfiles,'outputs':{str(p.relative_to(OUT)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(outputs)},'rerun_warning':'A normal rerun overwrites generated Stage 6 outputs only. `--targeted` rewrites only the 13 corrected charts plus catalogue, report, quality checks and manifest. Previous stages, original CSVs, and the independent audit are read-only. Manifest does not hash itself.'};dump(OUT/'stage6_manifest.json',manifest)
 print(json.dumps({'charts':len(CAT),'validations':validations,'rolling_average':rolling_checks,'correlations':correlation_checks,'testing_period':checks['testing_comparison_period'],'unaffected_chart_count':unchanged_chart_count},indent=2,default=str))
if __name__=='__main__':main()
