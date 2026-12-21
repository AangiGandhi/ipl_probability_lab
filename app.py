"""IPL Probability Lab: run with `streamlit run app.py`."""
from pathlib import Path
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title='IPL Probability Lab', page_icon='🏏', layout='wide', initial_sidebar_state='expanded')
BASE = Path(__file__).resolve().parent
COLORS = {'green':'#00E5A8','blue':'#38BDF8','yellow':'#FACC15','muted':'#94A3B8'}
st.markdown('''<style>
.stApp {background:linear-gradient(125deg,#080F1F,#0c1830);color:#F8FAFC}
[data-testid="stSidebar"] {background:#101c31}
/* High-contrast sidebar: headings, captions, radio labels and info panels */
[data-testid="stSidebar"] * {color:#E8F2FF;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *,
[data-testid="stSidebar"] .stCaption {color:#B9CCE3!important;}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
[data-testid="stSidebar"] [role="radiogroup"] label,
[data-testid="stSidebar"] [role="radiogroup"] label * {color:#F1F7FF!important;opacity:1!important;}
[data-testid="stSidebar"] [role="radiogroup"] label {border-radius:9px;padding:6px 9px;transition:background .15s ease;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#203953;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#1A3D46;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * {color:#7CFFD6!important;font-weight:700;}
[data-testid="stSidebar"] [data-testid="stAlert"] {background:#17334A;border:1px solid #3B6882;border-radius:12px;}
[data-testid="stSidebar"] [data-testid="stAlert"] * {color:#D9F3FF!important;opacity:1!important;}
[data-testid="stSidebar"] hr {border-color:#36516C;}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2 {color:#FFFFFF!important;}
.block-container {padding-top:1.7rem;max-width:1450px}
h1,h2,h3 {color:#f8fafc!important}
.hero {padding:26px 30px;border:1px solid #24425a;border-radius:20px;background:linear-gradient(110deg,#152a43,#0e2234);margin-bottom:20px}
.hero h1 {margin:0;font-size:2.35rem}.hero p{color:#b6c9d8;margin:9px 0 0}
.kpi {background:#111D32;border:1px solid #294159;border-radius:16px;padding:19px 20px;min-height:128px}
.kpi .label{font-size:.86rem;color:#b7c8db}.kpi .value{font-size:2rem;font-weight:800;color:#00E5A8;margin:8px 0}.kpi .hint{font-size:.77rem;color:#94A3B8}
.note{background:#12283a;border-left:4px solid #00E5A8;border-radius:8px;padding:13px 17px;margin:10px 0 22px}
[data-testid="stMetricValue"]{color:#00E5A8}
</style>''',unsafe_allow_html=True)

@st.cache_data
def load_data():
    p = BASE / 'toss_winner_prob_input.csv'
    if not p.exists():
        raise FileNotFoundError(f'Missing {p.name}. Place it beside app.py.')
    raw = pd.read_csv(p)
    required = {'venue','toss_winner','toss_decision','match_winner','First batting','First bowling'}
    if not required.issubset(raw.columns):
        raise ValueError('Input CSV is missing columns: '+', '.join(sorted(required-set(raw.columns))))
    for c in required:
        raw[c] = raw[c].astype('string').str.strip()
    raw['toss_decision'] = raw['toss_decision'].str.lower()
    # Original model excludes Tied outcomes from every probability denominator.
    valid = raw[raw['match_winner'].notna() & (raw['match_winner'] != 'Tied') &
                raw['toss_winner'].notna() & raw['venue'].notna()].copy()
    valid['toss_win_match'] = valid['toss_winner'].eq(valid['match_winner']).fillna(False)
    valid['bat_win_match'] = valid['First batting'].eq(valid['match_winner']).fillna(False)
    valid['bowl_win_match'] = valid['First bowling'].eq(valid['match_winner']).fillna(False)
    return raw, valid

try:
    raw, valid = load_data()
except (FileNotFoundError, ValueError) as exc:
    st.error(str(exc)); st.stop()


def rate(frame, col):
    return (100 * frame[col].sum() / len(frame)) if len(frame) else None

def fmt(v):
    return 'N/A' if v is None or pd.isna(v) else f'{v:.1f}%'

def card(label, value, hint=''):
    st.markdown(f'<div class="kpi"><div class="label">{label}</div><div class="value">{value}</div><div class="hint">{hint}</div></div>',unsafe_allow_html=True)

def plot_bar(labels, values, title, colors=None):
    colors = colors or [COLORS['green'],COLORS['blue'],COLORS['yellow']]
    fig=go.Figure(go.Bar(x=labels,y=[v if v is not None else 0 for v in values],marker_color=[colors[i%len(colors)] for i in range(len(values))],text=[fmt(v) for v in values],textposition='outside',customdata=[['No eligible matches' if v is None else fmt(v)] for v in values],hovertemplate='%{x}<br>%{customdata[0]}<extra></extra>'))
    fig.update_layout(title=title,template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',yaxis=dict(title='Win rate (%)',range=[0,112]),margin=dict(l=20,r=20,t=60,b=45),height=380,showlegend=False)
    st.plotly_chart(fig,use_container_width=True)

def gauge(value,title):
    fig=go.Figure(go.Indicator(mode='gauge+number',value=value or 0,number={'suffix':'%','font':{'color':'#00E5A8'}},title={'text':title,'font':{'color':'#e2e8f0','size':16}},gauge={'axis':{'range':[0,100]},'bar':{'color':'#00E5A8'},'bgcolor':'#1a3047','steps':[{'range':[0,50],'color':'#193147'},{'range':[50,100],'color':'#1b4050'}]}))
    fig.update_layout(height=300,margin=dict(l=30,r=30,t=55,b=15),paper_bgcolor='rgba(0,0,0,0)',font={'color':'#f8fafc'})
    st.plotly_chart(fig,use_container_width=True)
    if value is None: st.caption('N/A: no eligible matches for this selection.')

def subset(venue='All venues',decision='All decisions'):
    d=valid
    if venue!='All venues':d=d[d['venue']==venue]
    if decision!='All decisions':d=d[d['toss_decision']==decision]
    return d

def venue_metrics(name):
    r=raw[raw['venue']==name]
    v=subset(name)
    b=subset(name,'bat')
    f=subset(name,'field')
    return {'venue':name,'total_matches':len(r),'eligible_matches':len(v),
            'toss':rate(v,'toss_win_match'),'batting':rate(v,'bat_win_match'),
            'bowling':rate(v,'bowl_win_match'),'toss_bat':rate(b,'toss_win_match'),
            'toss_field':rate(f,'toss_win_match'),'bat_n':len(b),'field_n':len(f)}

def team_metrics(team, venue='All venues'):
    """Team-conditional historical win rates, with distinct denominators."""
    d = subset(venue)
    # A team participated when it appears as the first batting or first bowling side.
    played = d[(d['First batting'] == team).fillna(False) | (d['First bowling'] == team).fillna(False)]
    tossed = played[played['toss_winner'] == team]
    batting = played[played['First batting'] == team]
    bowling = played[played['First bowling'] == team]
    chose_bat = tossed[tossed['toss_decision'] == 'bat']
    chose_field = tossed[tossed['toss_decision'] == 'field']
    def result(group):
        n = len(group)
        wins = int((group['match_winner'] == team).fillna(False).sum())
        return {'n': n, 'wins': wins, 'pct': 100 * wins / n if n else None}
    return {
        'played': result(played),
        'toss': result(tossed),
        'batting': result(batting),
        'bowling': result(bowling),
        'toss_bat': result(chose_bat),
        'toss_field': result(chose_field),
    }

teams = sorted(set(valid['First batting'].dropna()) | set(valid['First bowling'].dropna()))

venues=sorted(raw['venue'].dropna().unique().tolist())
st.sidebar.title('🏏 IPL Probability Lab')
st.sidebar.caption('Historical cricket decision intelligence')
page=st.sidebar.radio('Explore', ['🏠 Overview','🪙 Toss Analysis','🏆 Team Intelligence','🏟️ Venue Intelligence','⚖️ Strategy Comparison','📚 Probability Theory'])
st.sidebar.divider()
st.sidebar.caption(f'{len(raw):,} total records | {len(valid):,} eligible matches | {len(venues)} venues')
st.sidebar.info('Historical frequencies are descriptive, not forecasts. Tied outcomes are excluded from probability denominators.')
st.markdown('<div class="hero"><h1>🏏 IPL Probability Lab</h1><p>Discovering the mathematics behind cricket decisions | Interactive historical IPL analysis</p></div>',unsafe_allow_html=True)

if page=='🏠 Overview':
    st.header('At a glance')
    c=st.columns(4)
    metrics=[('Total Matches',f'{len(raw):,}','Including tied matches'),('Toss Winner Wins',fmt(rate(valid,'toss_win_match')),f'{len(valid):,} eligible matches'),('Batting First Wins',fmt(rate(valid,'bat_win_match')),'Historical win frequency'),('Bowling First Wins',fmt(rate(valid,'bowl_win_match')),'Historical win frequency')]
    for col,(a,b,h) in zip(c,metrics):
        with col:card(a,b,h)
    a,b=st.columns(2)
    with a:plot_bar(['Toss winner wins','Toss winner loses'],[rate(valid,'toss_win_match'),100-rate(valid,'toss_win_match')],'Does winning the toss matter?')
    with b:
        bat=subset(decision='bat');field=subset(decision='field')
        plot_bar(['Choose bat','Choose field'],[rate(bat,'toss_win_match'),rate(field,'toss_win_match')],'Toss winner success by decision')
        st.caption(f'Bat: {len(bat)} matches | Field: {len(field)} matches')
    st.markdown('<div class="note">Winning the toss does not guarantee winning the match. These values describe observed outcomes in the supplied data.</div>',unsafe_allow_html=True)

elif page=='🪙 Toss Analysis':
    st.header('The Toss Advantage: Luck or Strategy?')
    a,b=st.columns(2)
    with a: venue=st.selectbox('Select venue',['All venues']+venues)
    with b: decision=st.selectbox('Toss decision',['All decisions','bat','field'],format_func=lambda x:{'bat':'Bat first','field':'Field first'}.get(x,x))
    team=st.selectbox('Team filter',['All teams']+teams,help='When a team is selected, probability is that the selected team wins after winning the toss.')
    if team=='All teams':
        d=subset(venue,decision);p=rate(d,'toss_win_match');wins=int(d['toss_win_match'].sum())
    else:
        d=subset(venue,decision)
        d=d[((d['First batting']==team).fillna(False)) | ((d['First bowling']==team).fillna(False))]
        d=d[d['toss_winner']==team]
        wins=int((d['match_winner']==team).fillna(False).sum())
        p=100*wins/len(d) if len(d) else None
    left,right=st.columns([1,1.3])
    with left:gauge(p,'Selected team wins after toss' if team!='All teams' else 'Toss winner also wins the match')
    with right:
        c1,c2=st.columns(2)
        with c1:card('Eligible matches',len(d),'Excludes Tied')
        with c2:card('Favorable outcomes',wins,'Selected team wins' if team!='All teams' else 'Toss winner = match winner')
        st.markdown(f'<div class="note">Observed probability: <b>{wins} / {len(d)} = {fmt(p)}</b></div>' if len(d) else '<div class="note">No eligible matches for these filters.</div>',unsafe_allow_html=True)
    plot_bar(['Toss winner wins','Toss winner loses'],[p,100-p if p is not None else None],'Toss outcome split')
    with st.expander('How is this calculated?'):
        st.latex(r'P(\mathrm{MatchWin}\mid\mathrm{TossWin},\mathrm{Filters})=\frac{\mathrm{TossWinnerMatchWins}}{\mathrm{EligibleMatches}}')
        st.write('Filter matches by venue and decision, remove tied results, count matches where toss_winner equals match_winner, and divide by eligible matches. When a team is selected, only matches where that team won the toss are included.')

elif page=='🏆 Team Intelligence':
    st.header('Team Intelligence: Toss, Batting & Bowling')
    st.caption('Five team-conditional scenarios, with optional ground filtering. Historical team names are preserved exactly as in the CSV.')
    c1,c2=st.columns(2)
    with c1: team=st.selectbox('Select team',teams)
    with c2: venue=st.selectbox('Select ground',['All venues']+venues)
    m=team_metrics(team,venue)
    st.markdown(f'<div class="note"><b>{team}</b> | <b>{venue}</b> | {m["played"]["n"]} eligible matches involving this team.</div>',unsafe_allow_html=True)
    labels=[('Toss won → Match won','toss'),('Batting first → Match won','batting'),('Bowling first → Match won','bowling'),('Toss won + chose bat → Win','toss_bat'),('Toss won + chose field → Win','toss_field')]
    for start in (0,3):
        chunk=labels[start:start+3]
        for col,(label,key) in zip(st.columns(len(chunk)),chunk):
            v=m[key]
            with col:card(label,fmt(v['pct']),f"{v['wins']} wins / {v['n']} eligible matches")
    plot_bar([label for label,key in labels],[m[key]['pct'] for label,key in labels],'Selected team: historical success by scenario')
    st.subheader('Exact calculations')
    detail=pd.DataFrame([{'Scenario':label,'Wins (numerator)':m[key]['wins'],'Eligible matches (denominator)':m[key]['n'],'Probability':fmt(m[key]['pct'])} for label,key in labels])
    st.dataframe(detail,hide_index=True,use_container_width=True)
    with st.expander('Calculation definitions'):
        st.markdown('''- **Toss won → Match won:** selected team wins / matches where selected team won the toss.
- **Batting first → Match won:** selected team wins / matches where selected team batted first.
- **Bowling first → Match won:** selected team wins / matches where selected team bowled first.
- **Toss won + chose bat → Win:** selected team wins / matches where selected team won the toss and chose to bat.
- **Toss won + chose field → Win:** selected team wins / matches where selected team won the toss and chose to field.

All scenarios exclude matches marked **Tied**. A zero denominator displays **N/A**, not 0%.''')
    st.subheader('Compare another team at the same ground')
    opponent=st.selectbox('Comparison team',[t for t in teams if t!=team])
    other=team_metrics(opponent,venue)
    fig=go.Figure()
    for name,vals,color in [(team,m,COLORS['green']),(opponent,other,COLORS['blue'])]:
        fig.add_bar(name=name,x=[label for label,key in labels],y=[vals[key]['pct'] for label,key in labels],marker_color=color,
                    text=[fmt(vals[key]['pct']) for label,key in labels],textposition='outside',
                    customdata=[[vals[key]['wins'],vals[key]['n']] for label,key in labels],
                    hovertemplate='%{x}<br>%{text}<br>%{customdata[0]} wins / %{customdata[1]} matches<extra></extra>')
    fig.update_layout(barmode='group',template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',height=440,yaxis=dict(title='Win rate (%)',range=[0,115]),margin=dict(l=20,r=20,t=25,b=60))
    st.plotly_chart(fig,use_container_width=True)
    st.info('The comparison describes each team’s historical matches at this venue, not necessarily head-to-head matches. Small samples may produce extreme percentages.')

elif page=='🏟️ Venue Intelligence':
    st.header('Every Stadium Has a Story')
    search=st.text_input('Search stadium',placeholder='e.g. Wankhede')
    matches=[v for v in venues if search.casefold() in v.casefold()]
    if not matches:st.warning('No stadium matches your search.');st.stop()
    venue=st.selectbox('Select venue',matches)
    m=venue_metrics(venue)
    entries=[('Total matches',m['total_matches'],f"{m['eligible_matches']} eligible"),('Toss winner wins',fmt(m['toss']),f"n={m['eligible_matches']}"),('Batting first wins',fmt(m['batting']),'All eligible matches'),('Bowling first wins',fmt(m['bowling']),'All eligible matches'),('Toss + choose bat',fmt(m['toss_bat']),f"n={m['bat_n']}"),('Toss + choose field',fmt(m['toss_field']),f"n={m['field_n']}")]
    for start in (0,3):
        for col,(label,val,hint) in zip(st.columns(3),entries[start:start+3]):
            with col:card(label,val,hint)
    plot_bar(['Toss winner','Batting first','Bowling first','Toss + bat','Toss + field'],[m[k] for k in ['toss','batting','bowling','toss_bat','toss_field']],'Venue probability profile')
    if m['batting'] is not None and m['bowling'] is not None:
        stronger='bowling' if m['bowling']>m['batting'] else 'batting' if m['batting']>m['bowling'] else 'neither side'
        st.markdown(f'<div class="note">Historical tendency: <b>{stronger}</b> first performed better at this venue (or both were equal). Difference: <b>{abs(m["bowling"]-m["batting"]):.1f} percentage points</b>.</div>',unsafe_allow_html=True)
    st.subheader('Venue rankings')
    min_n=st.select_slider('Minimum total matches',options=[0,10,20,50],value=10)
    table=pd.DataFrame([venue_metrics(v) for v in venues]);table=table[table['total_matches']>=min_n]
    table=table.rename(columns={'venue':'Venue','total_matches':'Total matches','eligible_matches':'Eligible matches','toss':'Toss winner %','batting':'Batting first %','bowling':'Bowling first %','toss_bat':'Toss + bat %','toss_field':'Toss + field %'})
    st.dataframe(table.drop(columns=['bat_n','field_n']),hide_index=True,use_container_width=True,column_config={k:st.column_config.NumberColumn(k,format='%.1f%%') for k in ['Toss winner %','Batting first %','Bowling first %','Toss + bat %','Toss + field %']})

elif page=='⚖️ Strategy Comparison':
    st.header('Bat or Bowl? Let the Data Speak')
    a,b=st.columns(2)
    with a:venue_a=st.selectbox('Stadium A',venues,index=venues.index('Wankhede Stadium, Mumbai') if 'Wankhede Stadium, Mumbai' in venues else 0)
    with b:venue_b=st.selectbox('Stadium B',venues,index=venues.index('Eden Gardens, Kolkata') if 'Eden Gardens, Kolkata' in venues else min(1,len(venues)-1))
    ma,mb=venue_metrics(venue_a),venue_metrics(venue_b)
    categories=['Toss winner','Batting first','Bowling first','Toss + bat','Toss + field']
    keys=['toss','batting','bowling','toss_bat','toss_field']
    fig=go.Figure()
    for m,name,color in [(ma,venue_a,COLORS['blue']),(mb,venue_b,COLORS['green'])]:
        fig.add_bar(name=name,x=categories,y=[m[k] if m[k] is not None else 0 for k in keys],marker_color=color,text=[fmt(m[k]) for k in keys],textposition='outside')
    fig.update_layout(barmode='group',template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',height=440,yaxis=dict(title='Win rate (%)',range=[0,115]),margin=dict(l=20,r=20,t=25,b=30))
    st.plotly_chart(fig,use_container_width=True)
    st.caption(f'{venue_a}: {ma["total_matches"]} total, {ma["eligible_matches"]} eligible | {venue_b}: {mb["total_matches"]} total, {mb["eligible_matches"]} eligible')
    for m in [ma,mb]:
        if m['batting'] is not None and m['bowling'] is not None:
            preferred='Bat first' if m['batting']>m['bowling'] else 'Bowl first' if m['bowling']>m['batting'] else 'No difference'
            st.markdown(f'<div class="note"><b>{m["venue"]}</b><br>Historical stronger side: <b>{preferred}</b> | Difference: {abs(m["batting"]-m["bowling"]):.1f} percentage points | Eligible matches: {m["eligible_matches"]}</div>',unsafe_allow_html=True)

else:
    st.header('The Mathematics Behind the Game')
    st.subheader('1. Basic empirical probability')
    st.latex(r'P(A)=\frac{\mathrm{Favorable\ outcomes}}{\mathrm{Eligible\ outcomes}}')
    st.write('A is the event that the toss winner also wins the match. The denominator excludes tied outcomes.')
    st.subheader('2. Conditional probability')
    st.latex(r'P(A\mid B)=\frac{P(A\cap B)}{P(B)}')
    st.write('B may be choosing to bat or field after winning the toss, and can additionally include a venue filter.')
    st.subheader('3. Work through a real stadium')
    venue=st.selectbox('Select stadium for worked example',venues)
    decision=st.radio('Toss decision', ['All decisions','bat','field'],horizontal=True)
    d=subset(venue,decision);n=len(d);w=int(d['toss_win_match'].sum());p=rate(d,'toss_win_match')
    st.write(f'**Venue:** {venue} | **Decision:** {decision}')
    st.write(f'Eligible matches: **{n}** | Favorable outcomes: **{w}**')
    st.latex(r'\hat p=\frac{%d}{%d}=%.3f' % (w,n,w/n) if n else r'\hat p=\mathrm{undefined\ (no\ eligible\ matches)}')
    if n:
        st.success(f'Historical toss winner win rate: {fmt(p)}')
    else:
        st.warning('No eligible matches in this group.')
    st.info('Interpretation: these are empirical proportions, not causal effects of the toss or calibrated predictions of future matches. Small samples are less reliable.')

st.divider()
st.caption('IPL Probability Lab | Local CSV analysis | No external data requests')
