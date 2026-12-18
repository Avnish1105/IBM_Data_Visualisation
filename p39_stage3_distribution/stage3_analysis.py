"""P39 Stage 3 descriptive distributions. Reads Stage 1/2 only; writes here."""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent.parent
S1=ROOT/'p39_stage1_final'; S2=ROOT/'p39_stage2_analysis'; OUT=Path(__file__).resolve().parent; CH=OUT/'charts'
SPECIAL={'Unassigned','Cases being reassigned to states'}
AMBIG={'Bihar****','Madhya Pradesh***','Maharashtra***','Dadra and Nagar Haveli','Daman & Diu','Dadra and Nagar Haveli and Daman and Diu'}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False,default=str)+'\n',encoding='utf-8')
def slug(s):return ''.join(c.lower() if c.isalnum() else '_' for c in s).strip('_')
def main():
 OUT.mkdir(exist_ok=True); CH.mkdir(exist_ok=True)
 files={
 'cases':S1/'cases_cleaned.csv','testing':S1/'testing_cleaned.csv','vaccination':S1/'vaccination_cleaned.csv',
 'case_daily':S2/'cases_daily_features.csv','case_monthly':S2/'cases_monthly_state_summary.csv','cfr':S2/'cases_state_date_cumulative_cfr.csv','test_compare':S2/'testing_case_interval_comparison.csv'}
 hashes={k:sha(p) for k,p in files.items()}
 c=pd.read_csv(files['cases']); c['date_parsed']=pd.to_datetime(c.date_parsed)
 d=pd.read_csv(files['case_daily']); d['date_parsed']=pd.to_datetime(d.date_parsed)
 m=pd.read_csv(files['case_monthly']); f=pd.read_csv(files['cfr'])
 t=pd.read_csv(files['testing']); v=pd.read_csv(files['vaccination']); q=pd.read_csv(files['test_compare'])
 q['interval_end']=pd.to_datetime(q.interval_end)
 # Feature positivity: negative revisions or unusable denominators/numerators are not interpretable.
 q['interval_positivity_pct']=np.nan
 valid=q.change_positive.notna() & q.change_total_samples.notna() & q.testing_elapsed_days.gt(0) & q.change_total_samples.gt(0) & q.change_positive.ge(0)
 q.loc[valid,'interval_positivity_pct']=100*q.loc[valid,'change_positive']/q.loc[valid,'change_total_samples']
 q['positivity_revision_invalid']=q.change_positive.lt(0)|q.change_total_samples.lt(0)
 q['positivity_missing_input']=q.change_positive.isna()|q.change_total_samples.isna()|q.testing_elapsed_days.isna()
 q['positivity_nonpositive_denominator']=q.change_total_samples.le(0)
 q['positivity_outside_0_100']=q.interval_positivity_pct.notna() & ~q.interval_positivity_pct.between(0,100)
 q['positivity_status']=np.select([q.positivity_revision_invalid,q.positivity_missing_input,q.positivity_nonpositive_denominator,q.positivity_outside_0_100],['negative_revision_not_interpretable','missing_required_input','nonpositive_total_sample_change','outside_0_100_flagged'],default='calculated')
 q.to_csv(OUT/'stage3_testing_positivity.csv',index=False)
 # Meaningful distribution measures only; exclude identifiers, dates and Boolean flags.
 numeric={
  'cases':[(c,'confirmed'),(c,'cured'),(c,'deaths')],
  'case_daily':[(d,x) for x in ['new_confirmed','new_deaths','new_recoveries','new_confirmed_rolling_7d_avg','new_deaths_rolling_7d_avg']],
  'testing':[(t,x) for x in ['total_samples','positive','negative','change_total_samples','change_positive','change_negative','elapsed_days']],
  'positivity':[(q,'interval_positivity_pct')],
  'vaccination':[(v,x) for x in ['total_doses_administered','first_dose_administered','second_dose_administered','male_doses_administered','female_doses_administered','transgender_doses_administered','covaxin_doses_administered','covishield_doses_administered','sputnik_v_doses_administered','aefi','18_44_years_doses_administered','45_60_years_doses_administered','60plus_years_doses_administered','18_44_yearsindividuals_vaccinated','45_60_yearsindividuals_vaccinated','60plus_yearsindividuals_vaccinated','maleindividuals_vaccinated','femaleindividuals_vaccinated','transgenderindividuals_vaccinated','total_individuals_vaccinated','sessions','sites']],
  'cfr':[(f,'cfr_percent')]}
 rows=[]; missing=[]; excluded=[]
 for group,pairs in numeric.items():
  for df,col in pairs:
   s=pd.to_numeric(df[col],errors='coerce'); z=s.dropna(); n=len(s); row={'dataset_variable':group+'.'+col,'count':len(z),'missing_count':int(s.isna().sum()),'missing_percent':100*s.isna().mean(),'mean':z.mean(),'median':z.median(),'mode':(z.mode().iloc[0] if len(z.mode()) and z.nunique()<=100 else np.nan),'min':z.min(),'max':z.max(),'std_sample':z.std(ddof=1),'variance_sample':z.var(ddof=1),'q1':z.quantile(.25),'q2':z.quantile(.5),'q3':z.quantile(.75),'iqr':z.quantile(.75)-z.quantile(.25),'skewness':z.skew(),'kurtosis_excess':z.kurt(),'coefficient_of_variation':z.std(ddof=1)/abs(z.mean()) if len(z)>1 and z.mean()!=0 else np.nan}
   rows.append(row); missing.append({'dataset_variable':group+'.'+col,'total_rows':n,'nonmissing_count':len(z),'missing_count':int(s.isna().sum()),'missing_percent':100*s.isna().mean()})
 for reason,cols in [('identifiers/date encodings/flags are not measurable quantities',['record_id','date','time','date_parsed','state_or_area','state','updated_on','updated_on_parsed']),('cumulative cases repeated by date; used as descriptive overall distribution but not state-comparable cross-sectional observations',[]),('vaccination national aggregate separated from state distributions',['India'])]: excluded.append({'exclusion_or_caveat':reason,'columns_or_labels':cols})
 pd.DataFrame(rows).to_csv(OUT/'stage3_numeric_summary.csv',index=False)
 pd.DataFrame(missing).to_csv(OUT/'stage3_missingness_summary.csv',index=False)
 # Outliers on each selected measure; retain all observations, record IQR and |z|>3 flags.
 out=[]
 for group,pairs in numeric.items():
  for df,col in pairs:
   s=pd.to_numeric(df[col],errors='coerce'); lo=s.quantile(.25); hi=s.quantile(.75); iqr=hi-lo; mu=s.mean(); sd=s.std(ddof=0)
   mask=(s<lo-1.5*iqr)|(s>hi+1.5*iqr); zm=(abs((s-mu)/sd)>3) if sd and np.isfinite(sd) else pd.Series(False,index=s.index)
   for ix in df.index[mask|zm]:
    state=next((df.loc[ix,k] for k in ['state_or_area','state'] if k in df.columns),None)
    date=next((df.loc[ix,k] for k in ['date_parsed','interval_end','updated_on_parsed'] if k in df.columns),None)
    out.append({'dataset_variable':group+'.'+col,'state_or_area':state,'date':date,'value':s.loc[ix],'iqr_outlier':bool(mask.loc[ix]),'zscore_gt_3':bool(zm.loc[ix]),'iqr_lower_fence':lo-1.5*iqr,'iqr_upper_fence':hi+1.5*iqr,'zscore':(s.loc[ix]-mu)/sd if sd and np.isfinite(sd) else np.nan,'interpretation':'statistical extreme; not automatically a data error'})
 pd.DataFrame(out,columns=['dataset_variable','state_or_area','date','value','iqr_outlier','zscore_gt_3','iqr_lower_fence','iqr_upper_fence','zscore','interpretation']).to_csv(OUT/'stage3_outlier_summary.csv',index=False)
 # Categories and exclusions reported explicitly.
 cats=[]
 for name,ser in [('cases.state_or_area',c.state_or_area),('testing.state',t.state),('vaccination.state',v.state),('cases.month',d.date_parsed.dt.to_period('M').astype(str))]:
  counts=ser.value_counts(dropna=False)
  for cat,n in counts.items():cats.append({'variable':name,'category':cat,'count':int(n),'proportion':float(n/len(ser)),'rare_category':bool(n<10),'special_or_aggregate':bool(cat in SPECIAL or cat=='India'),'state_comparison_status':'excluded_special' if cat in SPECIAL else ('separate_aggregate' if cat=='India' else ('separately_identified_ambiguous' if cat in AMBIG else 'retained'))})
 pd.DataFrame(cats).to_csv(OUT/'stage3_categorical_summary.csv',index=False)
 # Charts: plots use measurable observations and exclude non-comparable categories where grouping by state.
 plt.switch_backend('Agg')
 chart_vars=[('case_daily','new_confirmed',d),('case_daily','new_deaths',d),('case_daily','new_recoveries',d),('testing','change_positive',t),('testing','change_total_samples',t),('positivity','interval_positivity_pct',q),('vaccination','total_doses_administered',v),('cfr','cfr_percent',f)]
 for label,col,df in chart_vars:
  vals=pd.to_numeric(df[col],errors='coerce').dropna()
  if not len(vals):continue
  fig,ax=plt.subplots(figsize=(8,4.5));ax.hist(vals,bins=40,color='#2878b5',edgecolor='white');ax.set(title=label+': '+col+' distribution',xlabel=col,ylabel='Count');fig.tight_layout();fig.savefig(CH/f'{slug(label+"_"+col)}_hist.png',dpi=130);plt.close(fig)
  fig,ax=plt.subplots(figsize=(8,2.8));ax.boxplot(vals,vert=False,showfliers=True);ax.set(title=label+': '+col+' boxplot',xlabel=col);fig.tight_layout();fig.savefig(CH/f'{slug(label+"_"+col)}_box.png',dpi=130);plt.close(fig)
 # State comparisons: exact ordinary labels only; excluded labels retained in data/tables.
 state_daily=d[d.analysis_included & ~d.state_or_area.isin(AMBIG) & d.new_confirmed.notna()]
 order=state_daily.groupby('state_or_area').new_confirmed.median().sort_values(ascending=False).index
 fig,ax=plt.subplots(figsize=(16,7)); ax.boxplot([state_daily.loc[state_daily.state_or_area.eq(x),'new_confirmed'].dropna() for x in order],showfliers=False);ax.set_xticks(range(1,len(order)+1),order,rotation=75,ha='right');ax.set_ylabel('One-day new confirmed cases');ax.set_title('Daily new confirmed cases by comparable state/UT (ambiguous labels excluded)');fig.tight_layout();fig.savefig(CH/'new_confirmed_by_state_boxplot.png',dpi=130);plt.close(fig)
 state_daily['month']=state_daily.date_parsed.dt.to_period('M').astype(str)
 monthly_dist=state_daily.groupby('month').new_confirmed.apply(list)
 fig,ax=plt.subplots(figsize=(12,5));ax.boxplot(monthly_dist.tolist(),showfliers=False);ax.set_xticks(range(1,len(monthly_dist)+1),monthly_dist.index,rotation=60);ax.set_ylabel('One-day new confirmed cases');ax.set_title('Daily new confirmed case distributions by month');fig.tight_layout();fig.savefig(CH/'new_confirmed_by_month_boxplot.png',dpi=130);plt.close(fig)
 # Positivity distribution only valid values; interval (not daily) label.
 # No wave period analysis: no documented wave boundaries were supplied.
 positivity_counts=q.positivity_status.value_counts(dropna=False).to_dict()
 state_labels=sorted(c.state_or_area.dropna().unique()); retained=sorted(set(state_labels)-SPECIAL)
 schema=[]
 for label,frame in [('cases',c),('testing',t),('vaccination',v),('case_daily',d),('case_monthly',m),('CFR',f),('testing_case_intervals',q)]:
  schema.append(f"### {label}\n\n| Column | Type | Missing | Missing % |\n|---|---|---:|---:|\n"+''.join(f"| `{col}` | {frame[col].dtype} | {int(frame[col].isna().sum())} | {100*frame[col].isna().mean():.2f}% |\n" for col in frame.columns))
 inspection=f'''# Stage 3 input inspection\n\nInputs were read directly from Stage 1 and Stage 2; all prior-stage files were treated as read-only.\n\n| Dataset | Rows | Columns | Date coverage | Labels |\n|---|---:|---:|---|---:|\n| cases | {len(c)} | {len(c.columns)} | {c.date_parsed.min().date()} to {c.date_parsed.max().date()} | {c.state_or_area.nunique()} |\n| testing | {len(t)} | {len(t.columns)} | {pd.to_datetime(t.date_parsed).min().date()} to {pd.to_datetime(t.date_parsed).max().date()} | {t.state.nunique()} |\n| vaccination | {len(v)} | {len(v.columns)} | {pd.to_datetime(v.updated_on_parsed).min().date()} to {pd.to_datetime(v.updated_on_parsed).max().date()} | {v.state.nunique()} |\n\n## Columns, types and missingness\n\n{''.join(schema)}\n\nNumeric summaries exclude identifiers, date encodings, and boolean flags. They cover measurable cumulative case counts, daily case changes and rolling means, testing counts and interval changes, interval positivity, CFR, and vaccine totals, products, age/sex bands, AEFI, sessions and sites.\n\nCase labels retained: {', '.join(retained)}. Special categories retained but excluded from ordinary state comparisons: {', '.join(sorted(SPECIAL & set(state_labels)))}. Starred and historically ambiguous labels are kept distinct and excluded from comparative state boxplots. Vaccination `India` is kept outside state comparisons.\n\nInputs contain negative revisions; Stage 2 flags were preserved. Testing positivity is defined as interval change in Positive divided by interval change in TotalSamples, times 100. It is calculated only for nonnegative positive change, positive TotalSamples change, and positive elapsed days; invalid revisions/denominators are retained with a status and no positivity value. Values outside 0–100% are calculated and flagged.\n\nNo wave definition was available in supplied reports; no wave-period comparison is made. No hypothesis tests, formal inference, correlation, or imputation is performed.\n'''
 (OUT/'stage3_input_inspection.md').write_text(inspection,encoding='utf-8')
 checks={'input_rows':{'cases':len(c),'testing':len(t),'vaccination':len(v)},'positivity':{'calculated':int(q.interval_positivity_pct.notna().sum()),'statuses':{str(k):int(x) for k,x in positivity_counts.items()},'out_of_range':int(q.positivity_outside_0_100.sum()),'invalid_revision_rows':int(q.positivity_revision_invalid.sum())},'outlier_rows':len(out),'case_special_labels_excluded_from_state_boxplot':sorted(SPECIAL & set(state_labels)),'ambiguous_labels_excluded_from_state_boxplot':sorted(AMBIG & set(state_labels)),'india_rows_separated':int(v.state.eq('India').sum()),'wave_analysis':'not performed; no documented boundaries','formal_inference':'not performed','missing_imputation':'none'}
 dump(OUT/'stage3_quality_checks.json',checks)
 report=f'''# P39 Stage 3 — Distribution analysis\n\nDescriptive distribution analysis only; no hypothesis testing, inference, correlation or dashboard work. Source observations and outliers are preserved.\n\n## Data and methods\n\nNumeric summaries include count, missingness, mean, median, mode when at most 100 unique values, min/max, sample standard deviation and variance, quartiles, IQR, skewness, excess kurtosis and CV where defined. IQR fences are Q1−1.5×IQR and Q3+1.5×IQR; z-score flags use absolute z > 3. Outliers are statistical extremes, not automatic errors.\n\nPositivity is interval change Positive / interval change TotalSamples × 100. It is calculated only when both changes exist, elapsed days > 0, total-sample change > 0, and positive change is nonnegative. Negative revisions remain in the output and receive an uninterpretable status; values outside 0–100% are retained and flagged. A multi-day value is interval positivity, never daily positivity.\n\n## Findings\n\n- State distributions exclude special case categories and separately exclude starred/historically ambiguous labels from comparable-state boxplots. They remain in the source-derived tables. India vaccination aggregate remains separate.\n- No documented wave boundaries were supplied, so no wave comparison was made.\n- Positivity statuses: {json.dumps(checks['positivity']['statuses'],ensure_ascii=False)}.\n- Outlier records flagged by IQR and/or |z|>3: {len(out)}. See `stage3_outlier_summary.csv`; none were removed or capped.\n- Strongly skewed variables (|skewness| > 1) should be reviewed from `stage3_numeric_summary.csv`; transformations are not applied.\n\nMissingness, numeric summaries, category proportions, exclusions and plots are in the companion files. CV is omitted when mean is zero or undefined. Modes are omitted for high-cardinality numeric measures.\n'''
 (OUT/'stage3_report.md').write_text(report,encoding='utf-8')
 outputs=[p for p in OUT.rglob('*') if p.is_file() and p.name!='stage3_manifest.json']
 manifest={'inputs':{k:{'path':str(p.relative_to(ROOT)),'sha256':hashes[k]} for k,p in files.items()},'outputs':{str(p.relative_to(OUT)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(outputs)},'rerun_warning':'Rerunning stage3_analysis.py overwrites generated Stage 3 CSV, JSON, Markdown and chart filenames inside p39_stage3_distribution. It reads Stage 1/2 inputs only. Manifest does not hash itself.'}
 dump(OUT/'stage3_manifest.json',manifest)
 print(json.dumps({'rows':checks['input_rows'],'positivity':checks['positivity'],'outlier_rows':len(out),'charts':len(list(CH.glob('*.png')))},indent=2))
if __name__=='__main__':main()
