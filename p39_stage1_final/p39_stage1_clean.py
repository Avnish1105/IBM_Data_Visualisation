#!/usr/bin/env python
"""Reproducible, conservative Stage 1 cleaning for the three P39 source CSVs."""
from pathlib import Path
import hashlib, json
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
SOURCES = {
    "cases": ROOT / "covid_19_india.csv",
    "testing": ROOT / "StatewiseTestingDetails.csv",
    "vaccination": ROOT / "covid_vaccine_statewise.csv",
}
ALIASES = {"Telengana": "Telangana", "Karanataka": "Karnataka", "Himanchal Pradesh": "Himachal Pradesh"}

def sha256(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=str)+'\n', encoding='utf-8')

def dates(series, fmt):
    return pd.to_datetime(series.astype('string').str.strip(), format=fmt, errors='coerce')

def profile(df):
    return {"rows":len(df),"columns":list(df.columns),"missing":{c:int(df[c].isna().sum()) for c in df},
            "missing_percent":{c:round(float(df[c].isna().mean()*100),4) for c in df}}

def state_map(series):
    s=series.astype('string').str.strip()
    return s.replace(ALIASES), {k:int((s==k).sum()) for k in ALIASES if (s==k).any()}

def run():
    OUT.mkdir(parents=True, exist_ok=True)
    raws={k:pd.read_csv(p, dtype=str, keep_default_na=True) for k,p in SOURCES.items()}
    input_hash={k:sha256(p) for k,p in SOURCES.items()}
    results={}; checks={}; log={}

    # Cases: retain special categories and starred labels verbatim.
    d=raws['cases'].copy(); n0=len(d)
    d.columns=['record_id','date','time','state_or_area','confirmed_indian_national','confirmed_foreign_national','cured','deaths','confirmed']
    d['date_parsed']=dates(d['date'],'%Y-%m-%d')
    d['record_id']=pd.to_numeric(d['record_id'],errors='coerce').astype('Int64')
    for c in ['confirmed_indian_national','confirmed_foreign_national','cured','deaths','confirmed']:
        d[c]=pd.to_numeric(d[c].str.strip(),errors='coerce').astype('Int64')
    d['state_or_area'], mappings=state_map(d['state_or_area'])
    d=d.sort_values(['state_or_area','date_parsed','time','record_id'],kind='stable')
    for c in ['confirmed','cured','deaths']:
        d['change_'+c]=d.groupby('state_or_area',dropna=False)[c].diff()
        d['change_'+c]=d['change_'+c].astype('Int64')
        d['negative_change_'+c]=d['change_'+c].lt(0).fillna(False)
    d['elapsed_days']=d.groupby('state_or_area',dropna=False)['date_parsed'].diff().dt.days.astype('Int64')
    d['suspicious_total']=((d['confirmed'].notna()) & ((d['cured']>d['confirmed']) | (d['deaths']>d['confirmed']))).fillna(False)
    d['special_category']=d['state_or_area'].isin(['Unassigned','Cases being reassigned to states'])
    d['invalid_date']=d['date_parsed'].isna()
    d.to_csv(OUT/'cases_cleaned.csv',index=False)
    caseslog={'source_rows':n0,'output_rows':len(d),'removed_rows':0,'state_mappings':mappings,'special_categories_preserved':sorted(d.loc[d.special_category,'state_or_area'].dropna().unique().tolist()),'invalid_dates':int(d.invalid_date.sum()),'negative_changes':{c:int(d['negative_change_'+c].sum()) for c in ['confirmed','cured','deaths']},'suspicious_totals':int(d.suspicious_total.sum())}
    special_ok=set(d.loc[d.special_category,'state_or_area'].dropna())=={'Unassigned','Cases being reassigned to states'}
    starred_ok=all(x in set(d.state_or_area) for x in ['Bihar****','Madhya Pradesh***','Maharashtra***'])
    expected_case_states=raws['cases']['State/UnionTerritory'].astype('string').str.strip().replace(ALIASES).value_counts(dropna=False).sort_index()
    actual_case_states=d.state_or_area.value_counts(dropna=False).sort_index()
    mapping_ok=expected_case_states.equals(actual_case_states)
    caseslog['suspicious_total_scope']='Only flags rows where Cured > Confirmed or Deaths > Confirmed with Confirmed present; it does not detect all source inconsistencies.'
    caseslog['negative_change_flags_actual']={c:int(d['negative_change_'+c].sum()) for c in ['confirmed','cured','deaths']}
    write_json(OUT/'cases_cleaning_log.json',caseslog); results['cases']=profile(d); checks['cases']={'row_count':{'expected':18110,'actual':len(d),'pass':len(d)==18110},'dates_valid':{'invalid':int(d.invalid_date.sum()),'pass':not d.invalid_date.any()},'special_labels_preserved':{'pass':special_ok},'starred_labels_preserved':{'pass':starred_ok},'approved_mappings_applied':{'actual':mappings,'pass':mapping_ok},'negative_change_flags_match_changes':{'pass':all((d['negative_change_'+c] == d['change_'+c].lt(0).fillna(False)).all() for c in ['confirmed','cured','deaths'])}}

    # Testing: remove exactly the one confirmed exact duplicate; whitespace-only Negative -> NA.
    d=raws['testing'].copy(); n0=len(d); exact=int(d.duplicated().sum())
    if exact != 1: raise ValueError(f'Expected exactly one testing exact duplicate, found {exact}')
    d=d.drop_duplicates(keep='first').copy(); d.columns=['date','state','total_samples','negative','positive']
    d['date_parsed']=dates(d['date'],'%Y-%m-%d')
    d['state'], mappings=state_map(d['state'])
    neg=d['negative'].astype('string').str.strip(); whitespace=int((neg.eq('').fillna(False) & d['negative'].notna()).sum())
    d['negative']=neg.mask(neg.eq(''))
    for c in ['total_samples','negative','positive']:
        d[c]=pd.to_numeric(d[c],errors='coerce').astype('Int64')
    d=d.sort_values(['state','date_parsed'],kind='stable')
    for c in ['total_samples','negative','positive']:
        d['change_'+c]=d.groupby('state')[c].diff().astype('Int64')
        d['negative_change_'+c]=d['change_'+c].lt(0).fillna(False)
    d['elapsed_days']=d.groupby('state')['date_parsed'].diff().dt.days.astype('Int64')
    d['negative_exceeds_total']=(d.negative>d.total_samples).fillna(False)
    d['positive_exceeds_total']=(d.positive>d.total_samples).fillna(False)
    d['invalid_date']=d.date_parsed.isna()
    d.to_csv(OUT/'testing_cleaned.csv',index=False)
    testinglog={'source_rows':n0,'output_rows':len(d),'exact_duplicates_removed':exact,'whitespace_only_negative_normalized':whitespace,'state_mappings':mappings,'negative_exceeds_total_rows':int(d.negative_exceeds_total.sum()),'positive_exceeds_total_rows':int(d.positive_exceeds_total.sum()),'negative_changes':{c:int(d['negative_change_'+c].sum()) for c in ['total_samples','negative','positive']},'invalid_dates':int(d.invalid_date.sum())}
    testinglog['duplicate_date_state_combinations_after_exact_dedup']=int(d.duplicated(['date_parsed','state'],keep=False).sum())
    day_counts={'one_day':int(d.elapsed_days.eq(1).sum()),'multi_day':int(d.elapsed_days.gt(1).sum())}
    testinglog['interval_counts']=day_counts
    write_json(OUT/'testing_cleaning_log.json',testinglog); checks['testing']={'row_count':{'expected':16335,'actual':len(d),'pass':len(d)==16335},'exact_duplicates_removed':{'expected':1,'actual':exact,'pass':exact==1},'whitespace_negative_normalized':{'expected':1,'actual':whitespace,'pass':whitespace==1},'negative_exceeds_total':{'expected':3,'actual':int(d.negative_exceeds_total.sum()),'pass':int(d.negative_exceeds_total.sum())==3},'interval_counts':{'expected':{'one_day':15964,'multi_day':335},'actual':day_counts,'pass':day_counts=={'one_day':15964,'multi_day':335}},'negative_change_flags_match_changes':{'pass':all((d['negative_change_'+c] == d['change_'+c].lt(0).fillna(False)).all() for c in ['total_samples','negative','positive'])},'date_state_unique':{'pass':not d.duplicated(['date_parsed','state']).any()}}

    # Vaccination: retain all rows including India and all-numeric-missing rows.
    d=raws['vaccination'].copy(); n0=len(d); raw_cols=list(d.columns)
    d.columns=[c.strip().lower().replace('+','plus').replace('&','and').replace('(','').replace(')','').replace('-','_').replace(' ','_') for c in d.columns]
    d=d.rename(columns={'updated_on':'updated_on','sites':'sites','covaxin_doses_administered':'covaxin_doses_administered'})
    d['updated_on_parsed']=dates(d['updated_on'],'%d/%m/%Y')
    d['state'], mappings=state_map(d['state'])
    nums=[c for c in d.columns if c not in ['updated_on','state','updated_on_parsed']]
    for c in nums: d[c]=pd.to_numeric(d[c].str.strip(),errors='coerce').astype('Int64')
    d=d.sort_values(['state','updated_on_parsed'],kind='stable')
    for c in ['total_doses_administered','first_dose_administered','second_dose_administered']:
        d['change_'+c]=d.groupby('state')[c].diff().astype('Int64')
        d['negative_change_'+c]=d['change_'+c].lt(0).fillna(False)
    d['elapsed_days']=d.groupby('state')['updated_on_parsed'].diff().dt.days.astype('Int64')
    d['all_numeric_missing']=d[nums].isna().all(axis=1)
    d['total_doses_mismatch']=((d.total_doses_administered.notna()) & (d.first_dose_administered.notna()) & (d.second_dose_administered.notna()) & (d.total_doses_administered != d.first_dose_administered+d.second_dose_administered)).fillna(False)
    d['negative_value']=d[nums].lt(0).any(axis=1).fillna(False)
    d['invalid_date']=d.updated_on_parsed.isna()
    d.to_csv(OUT/'vaccination_cleaned.csv',index=False)
    v_log={'source_rows':n0,'output_rows':len(d),'removed_rows':0,'original_columns':raw_cols,'trimmed_header_names':[c for c in raw_cols if c!=c.strip()],'state_mappings':mappings,'all_numeric_missing_rows':int(d.all_numeric_missing.sum()),'negative_values':int(d.negative_value.sum()),'total_dose_component_mismatches':int(d.total_doses_mismatch.sum()),'india_rows_retained':int(d.state.eq('India').sum()),'invalid_dates':int(d.invalid_date.sum())}
    allmissing=int(d.all_numeric_missing.sum())
    write_json(OUT/'vaccination_cleaning_log.json',v_log); results['vaccination']=profile(d); checks['vaccination']={'row_count':{'expected':7845,'actual':len(d),'pass':len(d)==7845},'all_numeric_missing_rows':{'expected':224,'actual':allmissing,'pass':allmissing==224},'india_aggregate_rows':{'expected':212,'actual':int(d.state.eq('India').sum()),'pass':int(d.state.eq('India').sum())==212},'negative_change_flags_match_changes':{'pass':all((d['negative_change_'+c] == d['change_'+c].lt(0).fillna(False)).all() for c in ['total_doses_administered','first_dose_administered','second_dose_administered'])},'dates_valid':{'invalid':int(d.invalid_date.sum()),'pass':not d.invalid_date.any()}}

    # Dictionary and aggregate validation artifacts.
    dictionary={'policy':'Original CSVs are inputs only. Missing values remain missing. Flags are diagnostic; no suspicious observations are deleted or corrected.','datasets':{
      'cases':{'source':SOURCES['cases'].name,'cleaned':'cases_cleaned.csv','columns':{c:str(t) for c,t in dtypes_for(OUT/'cases_cleaned.csv').items()}},
      'testing':{'source':SOURCES['testing'].name,'cleaned':'testing_cleaned.csv','columns':{c:str(t) for c,t in dtypes_for(OUT/'testing_cleaned.csv').items()}},
      'vaccination':{'source':SOURCES['vaccination'].name,'cleaned':'vaccination_cleaned.csv','columns':{c:str(t) for c,t in dtypes_for(OUT/'vaccination_cleaned.csv').items()}}}}
    write_json(OUT/'data_dictionary.json',dictionary)
    quality={'checks':checks,'details':{'cases':caseslog,'testing':testinglog,'vaccination':v_log},'all_checks_passed':all(item.get('pass',False) for group in checks.values() for item in group.values())}
    write_json(OUT/'quality_checks.json',quality)
    (OUT/'profile_report.md').write_text('# P39 Stage 1 profile report\n\nThe script reads the three original CSVs as inputs and writes generated files only inside `p39_stage1_final`. **Rerunning overwrites generated output filenames in this folder.** It does not write to original CSV paths. Missing values are not imputed. Derived interval changes use `change_` names and preserve negative changes. The cases `suspicious_total` flag checks only `Cured > Confirmed` or `Deaths > Confirmed` when Confirmed is present; it is not a comprehensive source-anomaly detector. The manifest hashes source and generated output files but intentionally does not hash itself.\n\n'+''.join(f"## {k.title()}\n\nRows: {v['rows']}  \nColumns: {len(v['columns'])}  \n\n| Column | Missing | Missing % |\n|---|---:|---:|\n"+''.join(f"| {c} | {v['missing'][c]} | {v['missing_percent'][c]} |\n" for c in v['columns'])+'\n' for k,v in results.items()),encoding='utf-8')
    files=[p for p in OUT.iterdir() if p.is_file() and p.name!='run_manifest.json']
    manifest={'script':'p39_stage1_clean.py','source_files':{k:{'path':p.name,'bytes':p.stat().st_size,'sha256':input_hash[k]} for k,p in SOURCES.items()},'outputs':{p.name:{'bytes':p.stat().st_size,'sha256':sha256(p)} for p in sorted(files)},'quality_checks_passed':quality['all_checks_passed']}
    write_json(OUT/'run_manifest.json',manifest)
    print(json.dumps({'quality_checks_passed':quality['all_checks_passed'],'checks':checks,'manifest_outputs':len(files)},indent=2,default=str))

def dtypes_for(path):
    return pd.read_csv(path).dtypes

if __name__=='__main__': run()
