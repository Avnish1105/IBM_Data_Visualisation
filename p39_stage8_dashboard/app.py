from pathlib import Path
import json
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
S1, S2, S3, S4, S5, S6 = [ROOT / x for x in (
    'p39_stage1_final', 'p39_stage2_analysis', 'p39_stage3_distribution',
    'p39_stage4_statistics', 'p39_stage5_correlation', 'p39_stage6_visualisation')]

st.set_page_config(page_title='COVID-19 India | P39', page_icon='🦠', layout='wide')
st.markdown('''<style>
.stApp{background:#f5f7fb}.block-container{padding-top:1.4rem;padding-right:310px;max-width:1700px}
[data-testid="stMetric"]{background:white;border:1px solid #e4e9f2;padding:16px;border-radius:12px}
h1,h2,h3{color:#17324d} .note{padding:12px 16px;background:#eaf2f8;border-left:4px solid #2c7da0;border-radius:5px}
.profile-rail{position:fixed;z-index:999;right:18px;top:82px;bottom:18px;width:270px;overflow-y:auto;background:#f0ebf8;border:1px solid #ddd2e8;border-radius:16px;padding:18px 15px;box-shadow:0 8px 24px #18324d18;color:#344054;font-family:inherit}
.profile-avatar{width:58px;height:58px;border-radius:50%;background:linear-gradient(135deg,#6b4f7e,#c084b8);color:#fff;font-weight:800;font-size:22px;display:flex;align-items:center;justify-content:center;margin:0 auto 9px}
.profile-name{text-align:center;font-size:17px;font-weight:750;color:#263b53}.profile-reg{text-align:center;color:#79678a;font-size:12px;margin-bottom:14px}
.profile-card{background:#fff;border:1px solid #e5dced;border-radius:11px;padding:11px;margin:9px 0}
.profile-label{font-size:10px;letter-spacing:.8px;text-transform:uppercase;font-weight:750;color:#9275a1;margin-bottom:5px}
.profile-value{font-size:12px;line-height:1.5;color:#344054}.summary-item{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid #eee8f2;padding:5px 0;font-size:11px}.summary-item:last-child{border:0}.summary-item b{color:#47335a;text-align:right}
@media(max-width:1050px){.block-container{padding-right:1.5rem}.profile-rail{position:static;width:auto;max-height:none;margin:12px 1rem 20px}.profile-card.summary{display:inline-block;vertical-align:top;width:48%;margin:1%}}
@media(max-width:600px){.profile-card.summary{width:100%}}
</style>''', unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def load_csv(path):
    return pd.read_csv(path, low_memory=False)

def csv(path):
    if not path.exists():
        st.warning(f'Input unavailable: {path.relative_to(ROOT)}')
        return pd.DataFrame()
    return load_csv(path)

def chart_gallery():
    cat = csv(S6 / 'stage6_chart_catalogue.csv')
    if cat.empty: return
    cat = cat.drop_duplicates(subset=['chart_filename'], keep='first')
    groups = cat['chart_category'].dropna().drop_duplicates().tolist()
    mode = st.radio('Gallery view', ['Browse all charts', 'Open one chart'], horizontal=True, key='gallery_mode')
    if mode == 'Browse all charts':
        st.caption(f"{len(cat)} catalogue charts · grouped by their Stage 6 category")
        for group in groups:
            st.subheader(group)
            rows = cat[cat.chart_category == group]
            for _, meta in rows.iterrows():
                image = (S6 / str(meta['chart_filename'])).resolve()
                st.markdown(f"**{Path(meta['chart_filename']).stem.replace('_',' ').title()}**")
                if not image.is_file():
                    st.error(f'Chart image is missing: {image}')
                    continue
                try:
                    st.image(str(image), use_container_width=True)
                except Exception as exc:
                    st.error(f'Could not render {image.name}: {exc}')
                st.caption(f"{group} · {meta['chart_type']} · {meta['observation_count']} observations · {meta['units']} · {meta['important_limitations']}")
        return
    group = st.selectbox('Chart category', groups, key='gallery_category')
    rows = cat[cat.chart_category == group]
    labels = rows['chart_filename'].tolist()
    selected = st.selectbox('Chart', labels, format_func=lambda x: Path(x).stem.replace('_',' ').title(), key='gallery_chart')
    meta = rows[rows.chart_filename == selected].iloc[0]
    image = (S6 / selected).resolve()
    if image.is_file():
        try: st.image(str(image), use_container_width=True)
        except Exception as exc: st.error(f'Could not render {image.name}: {exc}')
    else: st.error(f'Chart file missing: {image}')
    st.caption(f"{meta['chart_type']} · {meta['observation_count']} observations · {meta['units']}")
    st.caption(f"Source: {meta['data_source']} | Filters: {meta['filters_applied']} | Limitation: {meta['important_limitations']}")

@st.cache_data(show_spinner=False)
def chart_mapping():
    return pd.read_csv(Path(__file__).resolve().parent / 'chart_section_mapping.csv')

def render_section_charts(section):
    mapping=chart_mapping(); entries=mapping[mapping.primary_dashboard_section.eq(section)]
    if entries.empty:
        st.info('No Stage 6 chart was created specifically for this section.'); return
    for _, item in entries.iterrows():
        meta=catalogue[catalogue.chart_filename.eq(item.chart_filename)]
        path=(S6 / str(item.chart_filename)).resolve()
        st.subheader(item.actual_chart_title)
        if meta.empty or not path.is_file():
            st.error(f'Chart missing or not catalogued: {path}'); continue
        m=meta.iloc[0]; st.image(str(path),use_container_width=True)
        st.caption(f"{m.chart_category} · {m.chart_type} · {m.observation_count} observations · {m.units}")
        st.caption(f"{item.placement_reason} {m.important_limitations}")

def render_gallery_category(category):
    entries=catalogue[catalogue.chart_category.eq(category)]
    for _, item in entries.iterrows():
        path=(S6 / str(item.chart_filename)).resolve()
        st.markdown(f"**{Path(item.chart_filename).stem.replace('_',' ').title()}**")
        if not path.is_file(): st.error(f'Chart file missing: {path}'); continue
        st.image(str(path),use_container_width=True)
        st.caption(f"{item.chart_type} · {item.observation_count} observations · {item.units} · {item.important_limitations}")

daily = csv(S2 / 'cases_daily_features.csv')
testing = csv(S2 / 'testing_case_interval_comparison.csv')
monthly = csv(S2 / 'cases_monthly_state_summary.csv')
latest = csv(S2 / 'cases_latest_by_area.csv')
stats = csv(S4 / 'stage4_descriptive_statistics.csv')
ci = csv(S4 / 'stage4_confidence_intervals.csv')
growth = csv(S4 / 'stage4_growth_analysis.csv')
corr = csv(S5 / 'stage5_correlation_results.csv')
state_corr = csv(S5 / 'stage5_state_correlations.csv')
autocorr = csv(S5 / 'stage5_temporal_autocorrelation.csv')
numeric = csv(S3 / 'stage3_numeric_summary.csv')
catalogue = csv(S6 / 'stage6_chart_catalogue.csv')
checks = {}
for stage, path in [('Stage 1',S1/'quality_checks.json'),('Stage 2',S2/'stage2_quality_checks.json'),('Stage 3',S3/'stage3_quality_checks.json'),('Stage 4',S4/'stage4_quality_checks.json'),('Stage 5',S5/'stage5_quality_checks.json'),('Stage 6',S6/'stage6_quality_checks.json')]:
    try: checks[stage]=json.loads(path.read_text(encoding='utf-8'))
    except Exception: checks[stage]={}

pages=['Project Overview','Dataset Overview','Data Cleaning','Distribution Analysis','Statistical Analysis','Correlation Analysis','Key Visualisations','State Comparisons','Key Findings','Conclusion']
page=st.sidebar.radio('Navigate',pages,index=6)
st.sidebar.markdown('---')
st.sidebar.caption('P39 · COVID-19 in India')
st.title('COVID-19 in India: Waves, States and Testing')
st.markdown('**Research question:** How did the waves differ between states, and did testing explain case counts?')
st.caption('Evidence status: stages have prior verification or conditional-verification status; Stage 6 final independent re-audit is pending.')
st.markdown('''<aside class="profile-rail">
<div class="profile-avatar">AR</div><div class="profile-name">Avnish Rao</div><div class="profile-reg">Register No. 26250121</div>
<div class="profile-card"><div class="profile-label">Student</div><div class="profile-value">MCA, 1st Year<br>Academic Year 2026–28<br>St Aloysius Deemed to be University<br>18-12-2026</div></div>
<div class="profile-card"><div class="profile-label">Project · Data Analytics</div><div class="profile-value"><b>COVID-19 in India: Waves, States and Testing</b><br>How did the waves differ between states, and did testing explain case counts?</div></div>
<div class="profile-card"><div class="profile-label">Dataset · Kaggle</div><div class="profile-value">COVID-19 in India<br>covid_19_india.csv<br>StatewiseTestingDetails.csv<br>covid_vaccine_statewise.csv</div></div>
<div class="profile-card summary"><div class="profile-label">Section summary</div>
<div class="summary-item"><span>Datasets</span><b>18,110×20 · 16,335×16 · 7,845×36</b></div>
<div class="summary-item"><span>Cleaning</span><b>1 testing duplicate removed</b></div>
<div class="summary-item"><span>Distribution</span><b>43 variables · 37,147 outlier flags</b></div>
<div class="summary-item"><span>Statistics</span><b>901 summaries · 4 cluster CIs · 35 growth fits</b></div>
<div class="summary-item"><span>Correlation</span><b>Testing/case rate: r=.572, n=16,066</b></div>
<div class="summary-item"><span>Visualisations</span><b>40 existing charts</b></div>
<div class="summary-item"><span>Conclusion</span><b>No official wave boundaries; association ≠ causation</b></div></div>
<div class="profile-card"><div class="profile-label">Verification status</div><div class="profile-value">Stage 6 final independent re-audit is pending. Interpret results with the stated stage limitations.</div></div>
</aside>''',unsafe_allow_html=True)

if page=='Project Overview':
    st.header(page)
    st.markdown('<div class="note">This dashboard presents existing analysis outputs. No official wave boundaries were supplied or established; trends are descriptive and are not labeled as official waves.</div>',unsafe_allow_html=True)
    a,b,c=st.columns(3); a.metric('Case records','18,110'); b.metric('Testing records','16,335'); c.metric('Vaccination records','7,845')
    st.write('Explore the cleaning decisions, distributions, statistical summaries, correlations and the 40 final visualisations using the sidebar.')
    st.info('Stage 1 was reported PASS after targeted quality-check corrections, but the later full independent re-audit was not completed. Stages 2–5 are conditionally verified. Stage 6 targeted corrections were reported as passing, but its final independent re-audit deliverables are absent.')
    render_section_charts(page)
elif page=='Dataset Overview':
    st.header(page)
    rows=[('Cases','cases_cleaned.csv',18110,20,'State/area-date cumulative observations'),('Testing','testing_cleaned.csv',16335,16,'State-date cumulative testing snapshots'),('Vaccination','vaccination_cleaned.csv',7845,36,'State/India aggregate-date observations')]
    st.dataframe(pd.DataFrame(rows,columns=['Dataset','File','Rows','Columns','Granularity']),hide_index=True,use_container_width=True)
    st.caption('Source datasets reside in Stage 1. This app reads Stage 1–6 outputs; it does not alter them.')
    render_section_charts(page)
elif page=='Data Cleaning':
    st.header(page)
    for title, path in [('Cases cleaning log',S1/'cases_cleaning_log.json'),('Testing cleaning log',S1/'testing_cleaning_log.json'),('Vaccination cleaning log',S1/'vaccination_cleaning_log.json')]:
        st.subheader(title)
        try: st.json(json.loads(path.read_text(encoding='utf-8')))
        except Exception: st.warning(f'Could not load {path.name}')
    st.caption('Missing values are preserved; negative cumulative revisions and flagged anomalies are not silently zeroed or dropped.')
elif page=='Distribution Analysis':
    st.header(page)
    render_section_charts(page)
    if not numeric.empty:
        st.dataframe(numeric,use_container_width=True,hide_index=True)
    st.caption('Outliers are shown, not removed. Distribution summaries depend on the documented stage-specific populations.')
elif page=='Statistical Analysis':
    st.header(page)
    render_section_charts(page)
    tabs=st.tabs(['Descriptive statistics','Sampling & intervals','Early growth'])
    with tabs[0]:
        if not stats.empty:
            variables=sorted(stats.variable.dropna().unique()) if 'variable' in stats else []
            sel=st.multiselect('Variables',variables,default=variables[:5])
            view=stats[stats.variable.isin(sel)] if sel else stats.iloc[0:0]
            st.dataframe(view,use_container_width=True,hide_index=True)
    with tabs[1]:
        st.subheader('Confidence intervals'); st.dataframe(ci,use_container_width=True,hide_index=True)
        st.caption('Intervals use the methods and cluster definitions recorded in Stage 4; interpret with its stated assumptions.')
    with tabs[2]:
        st.dataframe(growth,use_container_width=True,hide_index=True)
        st.caption('Exploratory early-growth fits are not wave definitions; weak fits and nonpositive estimates remain visible.')
elif page=='Correlation Analysis':
    st.header(page)
    render_section_charts(page)
    st.dataframe(corr,use_container_width=True,hide_index=True)
    st.subheader('State-level correlations'); st.dataframe(state_corr,use_container_width=True,hide_index=True)
    st.subheader('Lag-1 autocorrelation'); st.dataframe(autocorr,use_container_width=True,hide_index=True)
    st.warning('Repeated observations are temporally autocorrelated; nominal iid p-values and intervals may overstate precision. Correlation does not establish causation. More testing can detect more cases without causing infections.')
elif page=='Key Visualisations':
    st.header(page)
    st.caption('All original Stage 6 images, grouped by their catalogue categories.')
    for category in catalogue.chart_category.dropna().drop_duplicates():
        with st.expander(f'{category} · {int(catalogue.chart_category.eq(category).sum())} charts', expanded=False):
            render_gallery_category(category)
elif page=='State Comparisons':
    st.header(page)
    render_section_charts(page)
    if latest.empty: st.warning('Latest-by-area data is unavailable.')
    else:
        choices=sorted(latest.state_or_area.dropna().unique())
        selected=st.multiselect('State/area labels',choices,default=choices[:min(8,len(choices))])
        filtered=latest[latest.state_or_area.isin(selected)] if selected else latest.iloc[0:0]
        cols=[c for c in ['state_or_area','date','confirmed','deaths','cured','cfr_percent','analysis_included','special_category'] if c in filtered]
        st.dataframe(filtered[cols].sort_values('confirmed',ascending=False) if 'confirmed' in cols else filtered[cols],use_container_width=True,hide_index=True)
        st.caption('Special, starred and historically ambiguous labels remain identifiable. Use Stage 6 comparable-state charts for documented exclusions/common periods; rankings are not population-adjusted.')
elif page=='Key Findings':
    st.header(page)
    if not corr.empty:
        pooled=corr[corr.scope.eq('pooled')] if 'scope' in corr else corr
        st.dataframe(pooled,use_container_width=True,hide_index=True)
    st.markdown('''- Testing volume and matched-interval case rates are positively associated in pooled descriptive analysis; this does not show that testing caused infections.\n- Interval positivity is calculated per testing interval, not as daily positivity.\n- Vaccination-to-subsequent-case associations are exploratory and do not establish a protective causal effect.\n- Stage 6 reports 35 early-growth fits, including 26 weak fits (R² < 0.5) and 9 nonpositive estimates; these are not wave boundaries.''')
    st.info('Stage 6 targeted corrections have reported passing checks. Its requested final independent re-audit was not completed, so treat those visualisations as not finally verified.')
elif page=='Conclusion':
    st.header(page)
    st.write('The available outputs support descriptive comparisons of reported cases, testing intervals, vaccination observations and state-level patterns. Testing volume is associated with detected case rates in pooled data, but the analysis cannot establish causation. Differences in reporting, testing practice, population size, timing and temporal dependence limit interpretation.')
    st.markdown('<div class="note"><b>Wave limitation:</b> No documented wave boundaries were provided or established. This dashboard therefore does not assign official wave periods or claim definitive wave-to-wave state comparisons.</div>',unsafe_allow_html=True)
    st.write('Use the findings as exploratory evidence. Validation status is shown transparently; the final Stage 6 re-audit remains pending.')
