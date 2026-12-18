"""P39 Stage 2 feature engineering; Stage 1 inputs are read-only."""
from pathlib import Path
import hashlib, json
import pandas as pd

ROOT=Path(__file__).resolve().parent.parent
IN=ROOT/'p39_stage1_final'
OUT=Path(__file__).resolve().parent
FILES={'cases':'cases_cleaned.csv','testing':'testing_cleaned.csv','vaccination':'vaccination_cleaned.csv'}
SPECIAL={'Unassigned','Cases being reassigned to states'}
ALIAS={'Telengana':'Telangana','Karanataka':'Karnataka','Himanchal Pradesh':'Himachal Pradesh'}

def hashfile(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write_json(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False,default=str)+'\n',encoding='utf-8')
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 src={k:pd.read_csv(IN/v) for k,v in FILES.items()}
 hashes={k:hashfile(IN/v) for k,v in FILES.items()}
 c=src['cases']; c['date_parsed']=pd.to_datetime(c.date_parsed,errors='coerce')
 t=src['testing']; t['date_parsed']=pd.to_datetime(t.date_parsed,errors='coerce')
 v=src['vaccination']; v['updated_on_parsed']=pd.to_datetime(v.updated_on_parsed,errors='coerce')
 # Case state/area universe is preserved; special labels are marked and not included in state comparisons.
 c['is_special_category']=c.state_or_area.isin(SPECIAL)
 c['analysis_included']=~c.is_special_category
 c=c.sort_values(['state_or_area','date_parsed'],kind='stable').copy()
 if c.duplicated(['state_or_area','date_parsed']).any(): raise ValueError('Cases contain duplicate state-date keys; refusing ambiguous interval engineering.')
 for measure,outname in [('confirmed','new_confirmed'),('deaths','new_deaths'),('cured','new_recoveries')]:
  ch='change_'+measure
  c[outname]=c[ch].where(c.elapsed_days.eq(1))
  c[outname+'_interval_total']=c[ch]
  c[outname+'_revision']=c[ch].lt(0).fillna(False)
  c[outname+'_avg_daily_rate']=c[ch]/c.elapsed_days.where(c.elapsed_days.gt(0))
 # Calendar reindex per label retains absent dates as missing rather than filling values.
 roll=[]
 for state,g in c.groupby('state_or_area',sort=False):
  g=g.set_index('date_parsed').sort_index()
  idx=pd.date_range(g.index.min(),g.index.max(),freq='D')
  z=g.reindex(idx)
  z['state_or_area']=state; z.index.name='date_parsed'
  for x in ['new_confirmed','new_deaths']:
   z[x+'_rolling_7d_avg']=z[x].rolling(7,min_periods=7).mean()
  roll.append(z.reset_index())
 daily=pd.concat(roll,ignore_index=True)
 daily['is_special_category']=daily.state_or_area.isin(SPECIAL);daily['analysis_included']=~daily.is_special_category
 daily.to_csv(OUT/'cases_daily_features.csv',index=False)
 # Monthly totals use observed one-day changes only; coverage count exposes partial months.
 daily['month']=daily.date_parsed.dt.to_period('M').astype(str)
 genuine=daily[daily.analysis_included & daily.new_confirmed.notna()]
 monthly=genuine.groupby(['state_or_area','month'],as_index=False).agg(new_confirmed_sum=('new_confirmed','sum'),confirmed_daily_observations=('new_confirmed','count'),new_deaths_sum=('new_deaths','sum'),death_daily_observations=('new_deaths','count'))
 monthly.to_csv(OUT/'cases_monthly_state_summary.csv',index=False)
 # State/date cumulative snapshots and cumulative CFR. Keep numerator/denominator explicit.
 snap=c.copy();snap['cfr_numerator_deaths']=snap.deaths;snap['cfr_denominator_confirmed']=snap.confirmed
 snap['cfr_percent']=100*snap.deaths.where(snap.confirmed.gt(0))/snap.confirmed.where(snap.confirmed.gt(0))
 snap['cfr_interpretable']=snap.confirmed.gt(0)&snap.deaths.notna()&snap.confirmed.notna()
 snap['cfr_unusual']=snap.cfr_percent.gt(100)|snap.cfr_percent.lt(0)
 snap.to_csv(OUT/'cases_state_date_cumulative_cfr.csv',index=False)
 latest=snap.sort_values('date_parsed').groupby('state_or_area',as_index=False).tail(1).sort_values('state_or_area')
 latest.to_csv(OUT/'cases_latest_by_area.csv',index=False)
 # Testing intervals are comparable only when both exact endpoint case observations exist for same label.
 t=t.sort_values(['state','date_parsed'],kind='stable').copy()
 t['interval_start']=t.groupby('state').date_parsed.shift(1)
 t['interval_end']=t.date_parsed
 t['testing_elapsed_days']=t.elapsed_days
 t['test_change_total_samples']=t.change_total_samples
 t['test_avg_daily_samples']=t.change_total_samples/t.elapsed_days.where(t.elapsed_days.gt(0))
 t['test_avg_daily_positive']=t.change_positive/t.elapsed_days.where(t.elapsed_days.gt(0))
 ckey={(r.state_or_area,r.date_parsed):r for r in c.itertuples(index=False)}
 starts=[];ends=[];changes=[];reasons=[]
 for r in t.itertuples(index=False):
  a=ckey.get((r.state,r.interval_start));b=ckey.get((r.state,r.interval_end))
  starts.append(getattr(a,'confirmed',None) if a else None); ends.append(getattr(b,'confirmed',None) if b else None)
  changes.append((getattr(b,'confirmed',None)-getattr(a,'confirmed',None)) if a and b and pd.notna(getattr(a,'confirmed',None)) and pd.notna(getattr(b,'confirmed',None)) else None)
  reasons.append('matched' if a and b else ('start_case_date_missing' if not a else 'end_case_date_missing'))
 t['case_confirmed_start']=starts;t['case_confirmed_end']=ends;t['case_change_same_interval']=changes
 t['case_avg_daily_confirmed_same_interval']=t.case_change_same_interval/t.testing_elapsed_days.where(t.testing_elapsed_days.gt(0))
 t['case_interval_match_status']=reasons
 t['case_revision_same_interval']=pd.to_numeric(t.case_change_same_interval,errors='coerce').lt(0)
 t.to_csv(OUT/'testing_case_interval_comparison.csv',index=False)
 # Exclusion accounting and key validations.
 labels=sorted(c.state_or_area.dropna().unique().tolist())
 genuine_labels=sorted(c.loc[c.analysis_included,'state_or_area'].dropna().unique().tolist())
 testlabels=sorted(t.state.dropna().unique().tolist())
 v['is_india_aggregate']=v.state.eq('India')
 v.to_csv(OUT/'vaccination_analysis_reference.csv',index=False)
 logs={'case_special_labels_excluded_from_state_comparisons':sorted(SPECIAL & set(labels)),'case_labels_included':genuine_labels,'case_labels_retained_but_excluded':sorted(SPECIAL & set(labels)),'starred_or_ambiguous_labels_retained_separately':[x for x in labels if '*' in x or x in {'Daman & Diu','Dadra and Nagar Haveli','Dadra and Nagar Haveli and Daman and Diu'}],
 'testing_case_join':{'testing_intervals':len(t),'matched':int(t.case_interval_match_status.eq('matched').sum()),'unmatched':int(t.case_interval_match_status.ne('matched').sum()),'unmatched_reasons':t.loc[t.case_interval_match_status.ne('matched'),'case_interval_match_status'].value_counts().to_dict(),'state_label_intersection':sorted(set(testlabels)&set(genuine_labels)),'state_labels_without_exact_case_match':sorted(set(testlabels)-set(genuine_labels)),'duplicate_case_state_date_keys':int(c.duplicated(['state_or_area','date_parsed']).sum()),'duplicate_testing_state_end_date_keys':int(t.duplicated(['state','interval_end']).sum())},
 'negative_revisions':{'cases':{x:int(c['change_'+x].lt(0).sum()) for x in ['confirmed','deaths','cured']},'testing':{x:int(t['change_'+x].lt(0).sum()) for x in ['total_samples','negative','positive']},'affected_case_rows':int(c[['negative_change_confirmed','negative_change_deaths','negative_change_cured']].any(axis=1).sum()),'affected_testing_rows':int(t[['negative_change_total_samples','negative_change_negative','negative_change_positive']].any(axis=1).sum())},
 'monthly_summary_policy':'Sums only observed exact one-day case changes; monthly coverage counts are included. Multi-day interval totals remain in daily feature output but are not assigned to a particular calendar day.',
 'rolling_policy':'Seven consecutive calendar-day rolling means require all seven daily new-count observations; absent dates and multi-day intervals remain missing. Negative revisions remain included when a complete window exists.',
 'cfr_definition':'100 * cumulative deaths / cumulative confirmed; only when confirmed > 0. This is observed CFR, not infection fatality rate.'}
 write_json(OUT/'stage2_analysis_log.json',logs)
 checks={'stage1_rows_preserved_in_source_read':{k:len(src[k]) for k in src},'case_calendar_rows':len(daily),'monthly_rows':len(monthly),'testing_interval_expected':len(t),'join_matched_plus_unmatched_equals_total':bool(logs['testing_case_join']['matched']+logs['testing_case_join']['unmatched']==len(t)),'duplicate_join_keys_absent':logs['testing_case_join']['duplicate_case_state_date_keys']==0 and logs['testing_case_join']['duplicate_testing_state_end_date_keys']==0,'negative_case_revisions_retained':int(c[['negative_change_confirmed','negative_change_deaths','negative_change_cured']].any(axis=1).sum()),'negative_testing_revisions_retained':int(t[['negative_change_total_samples','negative_change_negative','negative_change_positive']].any(axis=1).sum()),'cfr_no_zero_denominator':bool(snap.loc[snap.cfr_percent.notna(),'cfr_denominator_confirmed'].gt(0).all()),'stage1_input_sha256':hashes}
 write_json(OUT/'stage2_quality_checks.json',checks)
 report='# P39 Stage 2 — Data manipulation and feature engineering\n\nStage 1 files were read only. Negative revisions are retained. A case interval is called a daily new count only when elapsed_days equals 1; multi-day interval totals and average daily rates remain explicit. Rolling means require seven consecutive observed daily values and include negative revisions. Monthly sums include only exact one-day increments and include coverage counts. Testing-to-case comparisons require exact state and start/end date matches; unmatched observations are retained and categorized. No interpolation or missing-value imputation is performed. CFR is cumulative deaths / cumulative confirmed × 100 where confirmed > 0; it is observed CFR, not infection fatality rate.\n\nState-level comparisons exclude only Unassigned and Cases being reassigned to states. Starred/ambiguous labels remain separate. India remains a separate vaccine aggregate. See `stage2_analysis_log.json` for match/exclusion accounting and `stage2_quality_checks.json` for checks.\n'
 (OUT/'stage2_report.md').write_text(report,encoding='utf-8')
 generated=[p for p in OUT.iterdir() if p.is_file() and p.name!='stage2_manifest.json']
 manifest={'stage1_inputs_read_only':{k:{'file':FILES[k],'sha256':hashes[k]} for k in FILES},'outputs':{p.name:{'bytes':p.stat().st_size,'sha256':hashfile(p)} for p in sorted(generated)},'manifest_self_hash':'not included by design'}
 write_json(OUT/'stage2_manifest.json',manifest)
 print(json.dumps({'checks':checks,'matched':logs['testing_case_join']['matched'],'unmatched':logs['testing_case_join']['unmatched']},indent=2,default=str))
if __name__=='__main__':main()
