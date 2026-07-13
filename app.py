# app.py — Parcl Buyer Intelligence Platform
# Jatin Rajpal · Unified Mentor · June 2026
# Design: PropTech SaaS · Slate-Obsidian + Cyan-Emerald accent system

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np

st.set_page_config(
    page_title="Parcl Intelligence",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── DESIGN TOKENS ────────────────────────────────────────────
# Palette: Obsidian base · Slate surfaces · Cyan primary · Emerald signal
C = {
    "bg":       "#06090f",   # obsidian base
    "surface":  "#0c1220",   # slate surface
    "raised":   "#111827",   # raised card
    "border":   "#1f2d45",   # border
    "border2":  "#243351",   # hover border
    "cyan":     "#06b6d4",   # primary accent
    "cyan_dim": "#0e7490",   # dim cyan
    "emerald":  "#10b981",   # positive / growth
    "amber":    "#f59e0b",   # warning / mid
    "violet":   "#8b5cf6",   # luxury
    "rose":     "#f43f5e",   # negative
    "text":     "#f1f5f9",   # primary text
    "muted":    "#64748b",   # muted text
    "subtle":   "#334155",   # very muted
}

SEG_COLORS = {
    "Corporate Buyers":  C["cyan"],
    "First-Time Buyers": C["amber"],
    "Luxury Investors":  C["violet"],
    "Global Investors":  C["emerald"],
}

SEG_ICONS = {
    "Corporate Buyers":  "⬡",
    "First-Time Buyers": "◈",
    "Luxury Investors":  "◆",
    "Global Investors":  "◉",
}

def pb():
    # single clean base - no xaxis/yaxis/legend to avoid conflicts
    return dict(
        paper_bgcolor=C["surface"],
        plot_bgcolor=C["raised"],
        font=dict(color=C["text"], family="'Inter', 'DM Sans', sans-serif", size=12),
        margin=dict(t=48, b=16, l=16, r=16),
        title_font=dict(color=C["text"], size=13, family="'Inter', sans-serif"),
        hoverlabel=dict(bgcolor=C["raised"], bordercolor=C["border"],
                        font=dict(color=C["text"], size=12)),
        xaxis=dict(gridcolor=C["border"], zerolinecolor=C["border"],
                   tickfont=dict(color=C["muted"], size=11)),
        yaxis=dict(gridcolor=C["border"], zerolinecolor=C["border"],
                   tickfont=dict(color=C["muted"], size=11)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=C["muted"], size=11)),
    )

# keep these for backward compat
def plot_base(): return pb()
def base():
    # for charts that define their own xaxis/yaxis/legend
    return dict(
        paper_bgcolor=C["surface"], plot_bgcolor=C["raised"],
        font=dict(color=C["text"], family="'Inter', sans-serif", size=12),
        margin=dict(t=48, b=16, l=16, r=16),
        title_font=dict(color=C["text"], size=13),
        hoverlabel=dict(bgcolor=C["raised"], font=dict(color=C["text"], size=12)),
    )
def ax(): return {}
def leg(): return {}

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap');

*, *::before, *::after {{ box-sizing: border-box; }}

.stApp {{ background-color: {C["bg"]}; font-family: 'Inter', sans-serif; }}
.main .block-container {{ padding: 1.2rem 2rem 2rem 2rem; max-width: 100%; }}

/* SIDEBAR */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, {C["surface"]} 0%, {C["bg"]} 100%) !important;
    border-right: 1px solid {C["border"]} !important;
}}
[data-testid="stSidebar"] > div:first-child {{ padding-top: 1.5rem; }}
[data-testid="stSidebar"] label {{ color: {C["muted"]} !important; font-size: 11px !important;
    text-transform: uppercase; letter-spacing: 1.2px; font-weight: 500; }}
[data-testid="stSidebar"] .stSelectbox > div > div {{
    background-color: {C["raised"]} !important; border: 1px solid {C["border"]} !important;
    color: {C["text"]} !important; border-radius: 6px !important; font-size: 13px;
}}
[data-testid="stSidebar"] .stSlider {{ padding: 0 4px; }}
[data-testid="stSidebar"] .stSlider [data-baseweb="slider"] div {{
    background-color: {C["cyan"]} !important;
}}

/* METRICS */
[data-testid="metric-container"] {{
    background: {C["raised"]} !important;
    border: 1px solid {C["border"]} !important;
    border-radius: 10px !important;
    padding: 18px 16px !important;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}}
[data-testid="metric-container"]::before {{
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, {C["cyan"]}, {C["emerald"]});
}}
[data-testid="stMetricLabel"] {{
    color: {C["muted"]} !important;
    font-size: 10px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 1.5px !important;
}}
[data-testid="stMetricValue"] {{
    color: {C["text"]} !important;
    font-size: 24px !important;
    font-weight: 700 !important;
    font-family: 'DM Mono', monospace !important;
}}

/* TABS */
.stTabs [data-baseweb="tab-list"] {{
    background-color: {C["surface"]} !important;
    border-bottom: 1px solid {C["border"]} !important;
    padding: 0 !important;
    gap: 0 !important;
}}
.stTabs [data-baseweb="tab"] {{
    background: transparent !important;
    color: {C["muted"]} !important;
    font-size: 12px !important;
    font-weight: 500 !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
    padding: 14px 22px !important;
    border-bottom: 2px solid transparent !important;
    border-radius: 0 !important;
    transition: color 0.2s ease !important;
}}
.stTabs [aria-selected="true"] {{
    color: {C["cyan"]} !important;
    border-bottom: 2px solid {C["cyan"]} !important;
    background: transparent !important;
}}

/* DATAFRAME */
[data-testid="stDataFrame"] {{
    border: 1px solid {C["border"]} !important;
    border-radius: 8px !important;
    overflow: hidden;
}}

/* HEADINGS */
h1, h2, h3 {{ font-family: 'Inter', sans-serif !important; }}
h1 {{ color: {C["text"]} !important; font-weight: 800 !important; letter-spacing: -1.5px !important; }}
h2 {{ color: {C["text"]} !important; font-weight: 700 !important; letter-spacing: -0.5px !important; }}
h3 {{ color: {C["muted"]} !important; font-weight: 500 !important; }}

/* DIVIDER */
hr {{ border: none !important; border-top: 1px solid {C["border"]} !important; margin: 24px 0 !important; }}

/* DOWNLOAD BUTTON */
.stDownloadButton > button {{
    background: {C["cyan"]} !important;
    color: {C["bg"]} !important;
    border: none !important;
    border-radius: 6px !important;
    font-weight: 700 !important;
    font-size: 12px !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
    padding: 10px 20px !important;
    transition: all 0.2s ease !important;
}}
.stDownloadButton > button:hover {{
    background: #22d3ee !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 24px rgba(6,182,212,0.3) !important;
}}

/* PLOTLY CHARTS */
.js-plotly-plot .plotly {{ border-radius: 8px; overflow: hidden; }}

/* SCROLLBAR */
::-webkit-scrollbar {{ width: 4px; height: 4px; }}
::-webkit-scrollbar-track {{ background: {C["bg"]}; }}
::-webkit-scrollbar-thumb {{ background: {C["border2"]}; border-radius: 2px; }}
</style>
""", unsafe_allow_html=True)

# ── DATA ─────────────────────────────────────────────────────
@st.cache_data
def load():
    return pd.read_csv("outputs/parcl_segmented.csv")

df = load()

# ── SIDEBAR ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div style="padding:0 4px 24px 4px;">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
            <span style="font-size:24px;color:{C['cyan']};">⬡</span>
            <span style="font-size:18px;font-weight:800;color:{C['text']};letter-spacing:-0.5px;">PARCL</span>
        </div>
        <div style="font-size:10px;color:{C['muted']};text-transform:uppercase;letter-spacing:2px;">
            Buyer Intelligence Platform
        </div>
        <div style="margin-top:12px;padding:8px 10px;background:{C['raised']};border:1px solid {C['border']};
        border-radius:6px;border-left:2px solid {C['emerald']};">
            <span style="font-size:10px;color:{C['emerald']};font-weight:600;">● LIVE</span>
            <span style="font-size:10px;color:{C['muted']};margin-left:8px;">2,000 Buyers · 10K Records</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"<div style='font-size:10px;color:{C['muted']};text-transform:uppercase;letter-spacing:1.5px;margin-bottom:10px;'>Filters</div>", unsafe_allow_html=True)

    c = st.selectbox("Country",  ["All"] + sorted(df["country"].dropna().unique().tolist()))
    s = st.selectbox("Segment",  ["All"] + sorted(df["segment_label"].dropna().unique().tolist()))
    p = st.selectbox("Purpose",  ["All"] + sorted(df["acquisition_purpose"].dropna().unique().tolist()))
    t = st.selectbox("Client Type", ["All"] + sorted(df["client_type"].dropna().unique().tolist()))
    a = st.slider("Age Range", int(df["age"].min()), int(df["age"].max()), (int(df["age"].min()), int(df["age"].max())))

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background:{C['raised']};border:1px solid {C['border']};border-radius:8px;padding:14px 12px;">
        <div style="font-size:10px;color:{C['muted']};text-transform:uppercase;letter-spacing:1.5px;margin-bottom:12px;font-weight:600;">Model</div>
        <div style="display:grid;gap:8px;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <span style="font-size:12px;color:{C['muted']};">Algorithm</span>
                <span style="font-size:12px;color:{C['cyan']};font-weight:600;font-family:'DM Mono',monospace;">K-Means</span>
            </div>
            <div style="display:flex;justify-content:space-between;">
                <span style="font-size:12px;color:{C['muted']};">Clusters</span>
                <span style="font-size:12px;color:{C['text']};font-weight:600;font-family:'DM Mono',monospace;">K = 4</span>
            </div>
            <div style="display:flex;justify-content:space-between;">
                <span style="font-size:12px;color:{C['muted']};">Validation</span>
                <span style="font-size:12px;color:{C['emerald']};font-weight:600;">Hierarchical</span>
            </div>
            <div style="display:flex;justify-content:space-between;">
                <span style="font-size:12px;color:{C['muted']};">Features</span>
                <span style="font-size:12px;color:{C['text']};font-weight:600;font-family:'DM Mono',monospace;">16</span>
            </div>
        </div>
    </div>
    <div style="margin-top:16px;text-align:center;color:{C['muted']};font-size:10px;letter-spacing:0.5px;">
        Unified Mentor · Jatin Rajpal · 2026
    </div>
    """, unsafe_allow_html=True)

# apply filters
flt = df.copy()
if c != "All": flt = flt[flt["country"] == c]
if s != "All": flt = flt[flt["segment_label"] == s]
if p != "All": flt = flt[flt["acquisition_purpose"] == p]
if t != "All": flt = flt[flt["client_type"] == t]
flt = flt[(flt["age"] >= a[0]) & (flt["age"] <= a[1])]

if flt.empty:
    st.warning("No records match the selected filters. Please change the filters.")
    st.stop()

segs = sorted(flt["segment_label"].dropna().unique().tolist())

# ── HEADER ──────────────────────────────────────────────────
st.markdown(f"""
<div style="margin-bottom:24px;padding-bottom:20px;border-bottom:1px solid {C['border']};">
    <div style="display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;">
        <h1 style="margin:0;font-size:26px;font-weight:800;color:{C['text']};letter-spacing:-1px;">
            Buyer Segmentation & Investment Profiling
        </h1>
        <span style="font-size:10px;font-weight:700;color:{C['bg']};background:{C['cyan']};
        padding:3px 10px;border-radius:4px;text-transform:uppercase;letter-spacing:1.5px;white-space:nowrap;">
            Parcl Co. Limited
        </span>
    </div>
    <div style="margin-top:6px;font-size:12px;color:{C['muted']};letter-spacing:0.3px;">
        Real Estate Market Intelligence · K-Means + Hierarchical Clustering · {len(flt):,} buyers in view
    </div>
</div>
""", unsafe_allow_html=True)

# ── KPI ROW ─────────────────────────────────────────────────
k1,k2,k3,k4,k5,k6 = st.columns(6)
k1.metric("Buyers", f"{len(flt):,}")
k2.metric("Avg Satisfaction", f"{flt['satisfaction_score'].mean():.2f} / 5")
k3.metric("Avg Total Spent", f"${flt['total_spent'].mean()/1000:.1f}K")
k4.metric("Avg Age", f"{flt['age'].mean():.1f} yrs")
k5.metric("Loan Rate", f"{flt['loan_applied_enc'].mean()*100:.1f}%")
k6.metric("Avg Properties", f"{flt['total_properties'].mean():.2f}")

st.markdown("<br>", unsafe_allow_html=True)

# ── TABS ────────────────────────────────────────────────────
t1,t2,t3,t4,t5 = st.tabs(["Overview","Behavior","Geographic","ML Insights","Deep Dive"])

# helper: render a plotly chart with border
def pchart(fig, key=None):
    fig.update_layout(**pb())
    st.plotly_chart(fig, use_container_width=True, key=key)

def section(label):
    st.markdown(f"<div style='font-size:10px;color:{C['muted']};text-transform:uppercase;letter-spacing:1.5px;font-weight:600;margin:20px 0 10px 0;border-top:1px solid {C['border']};padding-top:16px;'>{label}</div>", unsafe_allow_html=True)

# ══ OVERVIEW ════════════════════════════════════════════════
with t1:
    # segment cards
    cols = st.columns(4)
    for i, seg in enumerate(["Corporate Buyers","First-Time Buyers","Luxury Investors","Global Investors"]):
        sdf = flt[flt["segment_label"]==seg] if seg in flt["segment_label"].values else pd.DataFrame()
        clr = SEG_COLORS[seg]
        ico = SEG_ICONS[seg]
        n   = len(sdf)
        pct = n/len(flt)*100 if len(flt) else 0
        with cols[i]:
            st.markdown(f"""
            <div style="background:{C['raised']};border:1px solid {C['border']};border-radius:10px;
            padding:20px;position:relative;overflow:hidden;height:100%;">
                <div style="position:absolute;top:0;left:0;right:0;height:3px;background:{clr};"></div>
                <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:16px;">
                    <div>
                        <div style="font-size:10px;color:{C['muted']};text-transform:uppercase;
                        letter-spacing:1.5px;font-weight:600;margin-bottom:4px;">{seg}</div>
                        <div style="font-size:26px;font-weight:800;color:{C['text']};
                        font-family:'DM Mono',monospace;line-height:1;">{n:,}</div>
                    </div>
                    <div style="font-size:22px;color:{clr};opacity:0.8;">{ico}</div>
                </div>
                <div style="font-size:11px;color:{clr};font-weight:700;margin-bottom:12px;">
                    {pct:.1f}% of buyers
                </div>
                <div style="display:grid;gap:5px;">
                    {''.join([
                        f'<div style="display:flex;justify-content:space-between;"><span style="font-size:11px;color:{C["muted"]};">{k}</span><span style="font-size:11px;color:{C["text"]};font-weight:600;font-family:\'DM Mono\',monospace;">{v}</span></div>'
                        for k,v in [
                            ("Avg Age", f"{sdf['age'].mean():.1f}" if n else "—"),
                            ("Satisfaction", f"{sdf['satisfaction_score'].mean():.2f}/5" if n else "—"),
                            ("Loan Rate", f"{sdf['loan_applied_enc'].mean()*100:.1f}%" if n else "—"),
                            ("Avg Spent", f"${sdf['total_spent'].mean()/1000:.0f}K" if n else "—"),
                        ]
                    ])}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    sc = flt["segment_label"].value_counts().reset_index()
    sc.columns = ["Segment","Count"]
    clrs = [SEG_COLORS.get(x,"#888") for x in sc["Segment"]]

    col1,col2,col3 = st.columns([1.3,0.9,0.8])

    with col1:
        fig = go.Figure(go.Bar(
            y=sc["Segment"], x=sc["Count"], orientation="h",
            marker=dict(color=clrs, opacity=0.9, line=dict(color="rgba(0,0,0,0)", width=0)),
            text=sc["Count"], textposition="outside",
            textfont=dict(color=C["text"], size=13, family="DM Mono"),
        ))
        fig.update_layout(title="Buyer Count per Segment", **base(),
            xaxis=dict(showgrid=True, gridcolor=C["border"], tickfont=dict(color=C["muted"])),
            yaxis=dict(showgrid=False, tickfont=dict(color=C["text"], size=12)))
        pchart(fig)

    with col2:
        fig = go.Figure(go.Pie(
            labels=sc["Segment"], values=sc["Count"], hole=0.62,
            marker=dict(colors=clrs, line=dict(color=C["bg"], width=3)),
            textinfo="percent", textfont=dict(size=11, color=C["text"]),
        ))
        fig.add_annotation(text=f"<b style='font-size:18px'>{len(flt):,}</b><br>buyers",
            x=0.5, y=0.5, showarrow=False, font=dict(size=13, color=C["text"]),
            align="center")
        fig.update_layout(title="Cluster Share", **base(),
            showlegend=False, xaxis=dict(visible=False), yaxis=dict(visible=False))
        pchart(fig)

    with col3:
        fig = px.treemap(sc, path=["Segment"], values="Count",
            color="Segment", color_discrete_map=SEG_COLORS, title="Treemap")
        fig.update_traces(textfont=dict(size=12), marker_line_width=2, marker_line_color=C["bg"])
        fig.update_layout(**base())
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)
        pchart(fig)

# ══ BEHAVIOR ════════════════════════════════════════════════
with t2:
    col1,col2 = st.columns(2)
    with col1:
        ld = flt.groupby("segment_label")["loan_applied_enc"].mean().reset_index()
        ld.columns = ["Segment","Rate"]
        ld["Pct"] = (ld["Rate"]*100).round(1)
        c_ = [SEG_COLORS.get(x,"#888") for x in ld["Segment"]]
        fig = go.Figure(go.Bar(x=ld["Segment"], y=ld["Pct"],
            marker=dict(color=c_, opacity=0.85),
            text=ld["Pct"].astype(str)+"%", textposition="outside",
            textfont=dict(color=C["text"], size=12, family="DM Mono")))
        fig.update_layout(title="Loan Application Rate (%)", **pb())
        pchart(fig)

    with col2:
        pd_ = flt.groupby("segment_label")["avg_sale_price"].mean().reset_index()
        pd_.columns = ["Segment","Price"]
        c_ = [SEG_COLORS.get(x,"#888") for x in pd_["Segment"]]
        fig = go.Figure(go.Bar(x=pd_["Segment"], y=pd_["Price"].round(0),
            marker=dict(color=c_, opacity=0.85),
            text=("$"+(pd_["Price"]/1000).round(1).astype(str)+"K"),
            textposition="outside", textfont=dict(color=C["text"], size=12, family="DM Mono")))
        fig.update_layout(title="Average Sale Price by Segment", **pb())
        pchart(fig)

    col1,col2 = st.columns(2)
    with col1:
        fig = go.Figure()
        for seg in segs:
            sd = flt[flt["segment_label"]==seg]
            fig.add_trace(go.Violin(y=sd["satisfaction_score"], name=seg,
                box_visible=True, meanline_visible=True,
                fillcolor=SEG_COLORS.get(seg,"#888"), opacity=0.5,
                line_color="rgba(255,255,255,0.4)", width=0.8))
        fig.update_layout(title="Satisfaction Score Distribution", **base())
        fig.update_layout(showlegend=False)
        pchart(fig)

    with col2:
        pud = flt.groupby(["segment_label","acquisition_purpose"]).size().reset_index()
        pud.columns = ["Segment","Purpose","Count"]
        fig = px.bar(pud, x="Segment", y="Count", color="Purpose",
            barmode="stack", title="Acquisition Purpose by Segment",
            color_discrete_sequence=[C["cyan"], C["amber"]])
        fig.update_layout(**base())
        fig.update_layout(legend=dict(bgcolor="rgba(0,0,0,0)"))
        pchart(fig)

    col1,col2 = st.columns(2)
    with col1:
        fig = go.Figure()
        for seg in segs:
            sd = flt[flt["segment_label"]==seg]
            fig.add_trace(go.Histogram(x=sd["age"], name=seg, opacity=0.7,
                marker_color=SEG_COLORS.get(seg,"#888"), nbinsx=22))
        fig.update_layout(title="Age Distribution by Segment",
            barmode="overlay", **pb())
        pchart(fig)

    with col2:
        rd = flt.groupby(["referral_channel","segment_label"]).size().reset_index()
        rd.columns = ["Channel","Segment","Count"]
        fig = px.sunburst(rd, path=["Channel","Segment"], values="Count",
            color="Segment", color_discrete_map=SEG_COLORS,
            title="Referral Channel → Segment")
        fig.update_layout(**base())
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)
        pchart(fig)

    col1,col2 = st.columns(2)
    with col1:
        ppd = flt.groupby("segment_label")["total_properties"].mean().reset_index()
        ppd.columns = ["Segment","Avg"]
        c_ = [SEG_COLORS.get(x,"#888") for x in ppd["Segment"]]
        fig = go.Figure(go.Bar(x=ppd["Segment"], y=ppd["Avg"].round(2),
            marker=dict(color=c_, opacity=0.85),
            text=ppd["Avg"].round(2), textposition="outside",
            textfont=dict(color=C["text"], size=12, family="DM Mono")))
        fig.update_layout(title="Avg Properties Owned per Segment", **pb())
        pchart(fig)

    with col2:
        gd = flt.groupby(["segment_label","gender"]).size().reset_index()
        gd.columns = ["Segment","Gender","Count"]
        fig = px.bar(gd, x="Segment", y="Count", color="Gender",
            barmode="group", title="Gender Distribution",
            color_discrete_sequence=[C["cyan"], "#f472b6", C["muted"]])
        fig.update_layout(**base())
        fig.update_layout(legend=dict(bgcolor="rgba(0,0,0,0)"))
        pchart(fig)

# ══ GEOGRAPHIC ═══════════════════════════════════════════════
with t3:
    col1,col2 = st.columns(2)
    with col1:
        cd = flt.groupby("country")["client_id"].count().reset_index()
        cd.columns = ["Country","Buyers"]
        fig = px.choropleth(cd, locations="Country", locationmode="country names",
            color="Buyers", title="Buyer Distribution by Country",
            color_continuous_scale=[[0,C["surface"]],[0.3,C["cyan_dim"]],[1,C["cyan"]]])
        fig.update_layout(paper_bgcolor=C["surface"],
            geo=dict(bgcolor=C["surface"], showframe=False, showcoastlines=True,
                coastlinecolor=C["border"], showland=True, landcolor=C["raised"],
                showocean=True, oceancolor=C["bg"], showlakes=False,
                projection_type="natural earth"),
            font=dict(color=C["text"]),
            margin=dict(t=48,b=8,l=8,r=8),
            coloraxis_colorbar=dict(tickfont=dict(color=C["muted"]), title=""))
        pchart(fig)

    with col2:
        cs = flt.groupby(["country","segment_label"]).size().reset_index()
        cs.columns = ["Country","Segment","Count"]
        fig = px.bar(cs, x="Country", y="Count", color="Segment",
            barmode="stack", title="Segments by Country",
            color_discrete_map=SEG_COLORS)
        fig.update_layout(**base())
        fig.update_layout(legend=dict(bgcolor="rgba(0,0,0,0)"))
        pchart(fig)

    col1,col2 = st.columns(2)
    with col1:
        csat = flt.groupby(["country","segment_label"])["satisfaction_score"].mean().reset_index()
        pvt = csat.pivot(index="country",columns="segment_label",values="satisfaction_score").fillna(0)
        fig = go.Figure(go.Heatmap(
            z=pvt.values, x=pvt.columns.tolist(), y=pvt.index.tolist(),
            colorscale=[[0,C["raised"]],[0.5,C["cyan_dim"]],[1,C["cyan"]]],
            text=np.round(pvt.values,2), texttemplate="%{text}",
            textfont={"size":11,"color":C["text"]}
        ))
        fig.update_layout(title="Avg Satisfaction: Country × Segment", **pb())
        pchart(fig)

    with col2:
        lc = flt.groupby("country")["loan_applied_enc"].mean().reset_index()
        lc.columns = ["Country","Rate"]
        lc["Pct"] = (lc["Rate"]*100).round(1)
        lc = lc.sort_values("Pct", ascending=True)
        fig = go.Figure(go.Bar(
            x=lc["Pct"], y=lc["Country"], orientation="h",
            marker=dict(color=lc["Pct"],
                colorscale=[[0,C["surface"]],[1,C["cyan"]]], opacity=0.9),
            text=lc["Pct"].astype(str)+"%", textposition="outside",
            textfont=dict(color=C["text"], size=11, family="DM Mono")))
        fig.update_layout(title="Loan Rate by Country", **base(),
            yaxis=dict(showgrid=False, tickfont=dict(color=C["text"])))
        pchart(fig)

# ══ ML INSIGHTS ══════════════════════════════════════════════
with t4:
    col1,col2 = st.columns(2)
    with col1:
        st.markdown(f"<div style='font-size:10px;color:{C['muted']};text-transform:uppercase;letter-spacing:1.5px;font-weight:600;margin-bottom:8px;'>Elbow Plot</div>", unsafe_allow_html=True)
        try:
            from PIL import Image
            st.image(Image.open("outputs/elbow_plot.png"), use_container_width=True)
        except: st.info("Run pipeline.py first")

    with col2:
        st.markdown(f"<div style='font-size:10px;color:{C['muted']};text-transform:uppercase;letter-spacing:1.5px;font-weight:600;margin-bottom:8px;'>Silhouette Scores</div>", unsafe_allow_html=True)
        try:
            from PIL import Image
            st.image(Image.open("outputs/silhouette_plot.png"), use_container_width=True)
        except: st.info("Run pipeline.py first")

    col1,col2 = st.columns(2)
    with col1:
        st.markdown(f"<div style='font-size:10px;color:{C['muted']};text-transform:uppercase;letter-spacing:1.5px;font-weight:600;margin-bottom:8px;'>PCA Cluster Visualization</div>", unsafe_allow_html=True)
        try:
            from PIL import Image
            st.image(Image.open("outputs/pca_clusters.png"), use_container_width=True)
        except: st.info("Run pipeline.py first")

    with col2:
        st.markdown(f"<div style='font-size:10px;color:{C['muted']};text-transform:uppercase;letter-spacing:1.5px;font-weight:600;margin-bottom:8px;'>Dendrogram</div>", unsafe_allow_html=True)
        try:
            from PIL import Image
            st.image(Image.open("outputs/dendrogram.png"), use_container_width=True)
        except: st.info("Run pipeline.py first")

    section("Radar Chart — Segment Profile Comparison")
    col1,col2 = st.columns([1.2,0.8])

    with col1:
        cats = ["Age","Satisfaction","Loan Rate","Avg Spent","Properties"]
        ss = flt.groupby("segment_label").agg(
            a=("age","mean"), b=("satisfaction_score","mean"),
            c=("loan_applied_enc","mean"), d=("total_spent","mean"), e=("total_properties","mean")
        ).reset_index()
        def norm(v,mn,mx): return 0.5 if mx==mn else (v-mn)/(mx-mn)
        fig = go.Figure()
        for _,row in ss.iterrows():
            seg = row["segment_label"]
            vals = [norm(row[x], ss[x].min(), ss[x].max()) for x in ["a","b","c","d","e"]]
            vals += [vals[0]]
            fig.add_trace(go.Scatterpolar(r=vals, theta=cats+[cats[0]],
                fill="toself", name=seg,
                line=dict(color=SEG_COLORS.get(seg,"#888"), width=2),
                fillcolor=SEG_COLORS.get(seg,"#888"), opacity=0.15))
        fig.update_layout(
            polar=dict(bgcolor=C["raised"],
                radialaxis=dict(visible=True, range=[0,1], gridcolor=C["border"],
                    color=C["muted"], tickfont=dict(size=9, color=C["muted"])),
                angularaxis=dict(gridcolor=C["border"], color=C["text"],
                    tickfont=dict(size=11, color=C["text"]))),
            paper_bgcolor=C["surface"], font=dict(color=C["text"]),
            legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=C["muted"])),
            margin=dict(t=30,b=30,l=30,r=30))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown(f"<div style='font-size:10px;color:{C['muted']};text-transform:uppercase;letter-spacing:1.5px;font-weight:600;margin-bottom:10px;'>Silhouette Score Table</div>", unsafe_allow_html=True)
        sil = pd.DataFrame({
            "K": [2,3,4,5,6,7,8,9,10],
            "Score": [0.1150,0.1229,0.1295,0.1254,0.1417,0.1693,0.1991,0.1801,0.1957],
            "": ["","","✅","","","","","",""]
        })
        st.dataframe(sil, use_container_width=True, hide_index=True)

        st.markdown(f"""
        <div style="margin-top:16px;background:{C['raised']};border:1px solid {C['border']};
        border-left:3px solid {C['cyan']};border-radius:8px;padding:14px 16px;">
            <div style="font-size:10px;color:{C['cyan']};font-weight:700;text-transform:uppercase;
            letter-spacing:1px;margin-bottom:8px;">Why K = 4?</div>
            <div style="font-size:12px;color:{C['muted']};line-height:1.8;">
            Elbow Method showed inflection at K=4. Combined with the four distinct buyer archetypes
            in Parcl's market, K=4 was selected. Hierarchical clustering independently confirmed the result.
            </div>
        </div>
        """, unsafe_allow_html=True)

# ══ DEEP DIVE ════════════════════════════════════════════════
with t5:
    segl = sorted(flt["segment_label"].dropna().unique().tolist())

    if not segl:
        st.warning("No buyer segments match the selected filters.")
    else:
        stabs = st.tabs([f"{SEG_ICONS.get(s,'◉')}  {s}" for s in segl])

        for i,seg in enumerate(segl):
            with stabs[i]:
                sdf = flt[flt["segment_label"]==seg]
                clr = SEG_COLORS.get(seg,"#888")
                m1,m2,m3,m4,m5 = st.columns(5)
                m1.metric("Buyers",        f"{len(sdf):,}")
                m2.metric("Avg Age",       f"{sdf['age'].mean():.1f}")
                m3.metric("Satisfaction",  f"{sdf['satisfaction_score'].mean():.2f}")
                m4.metric("Loan Rate",     f"{sdf['loan_applied_enc'].mean()*100:.1f}%")
                m5.metric("Avg Spent",     f"${sdf['total_spent'].mean()/1000:.1f}K")

                st.markdown("<br>", unsafe_allow_html=True)
                col1,col2,col3 = st.columns(3)

                with col1:
                    tc = sdf["country"].value_counts().head(6).reset_index()
                    tc.columns = ["Country","Count"]
                    fig = go.Figure(go.Bar(x=tc["Count"], y=tc["Country"], orientation="h",
                        marker=dict(color=clr, opacity=0.8),
                        text=tc["Count"], textposition="outside",
                        textfont=dict(color=C["text"], size=11, family="DM Mono")))
                    fig.update_layout(title="Top Countries", **base(),
                        yaxis=dict(showgrid=False, tickfont=dict(color=C["text"])))
                    pchart(fig, key=f"tc_{seg}")

                with col2:
                    pur = sdf["acquisition_purpose"].value_counts().reset_index()
                    pur.columns = ["Purpose","Count"]
                    fig = go.Figure(go.Pie(labels=pur["Purpose"], values=pur["Count"], hole=0.58,
                        marker=dict(colors=[C["cyan"],C["amber"]], line=dict(color=C["bg"], width=3)),
                        textinfo="percent+label", textfont=dict(size=11, color=C["text"])))
                    fig.update_layout(title="Acquisition Purpose", **base(),
                        showlegend=False, xaxis=dict(visible=False), yaxis=dict(visible=False))
                    pchart(fig, key=f"pur_{seg}")

                with col3:
                    ref = sdf["referral_channel"].value_counts().reset_index()
                    ref.columns = ["Channel","Count"]
                    fig = go.Figure(go.Pie(labels=ref["Channel"], values=ref["Count"], hole=0.58,
                        marker=dict(colors=[C["emerald"],C["violet"],C["rose"]],
                            line=dict(color=C["bg"], width=3)),
                        textinfo="percent+label", textfont=dict(size=11, color=C["text"])))
                    fig.update_layout(title="Referral Channel", **base(),
                        showlegend=False, xaxis=dict(visible=False), yaxis=dict(visible=False))
                    pchart(fig, key=f"ref_{seg}")

                section("Descriptive Statistics")
                stats = sdf[["age","satisfaction_score","loan_applied_enc","avg_sale_price","total_properties","total_spent"]].describe().round(2)
                stats.columns = ["Age","Satisfaction","Loan","Avg Price","Properties","Total Spent"]
                st.dataframe(stats, use_container_width=True)

                section("Sample Records")
                show = ["client_id","client_type","gender","country","age","satisfaction_score","loan_applied_enc","avg_sale_price"]
                st.dataframe(sdf[show].head(10).reset_index(drop=True), use_container_width=True, hide_index=True)

# ── EXPORT ───────────────────────────────────────────────────
st.markdown("<hr>", unsafe_allow_html=True)
st.markdown(f"<div style='font-size:10px;color:{C['muted']};text-transform:uppercase;letter-spacing:1.5px;font-weight:600;margin-bottom:12px;'>Export</div>", unsafe_allow_html=True)
col1,col2,col3 = st.columns([1,1,2])
with col1:
    st.download_button("⬇ Download Filtered Data",
        data=flt.to_csv(index=False).encode(), file_name="parcl_filtered.csv", mime="text/csv")
with col2:
    st.download_button("⬇ Download Full Dataset",
        data=df.to_csv(index=False).encode(), file_name="parcl_full.csv", mime="text/csv")

# ── FOOTER ───────────────────────────────────────────────────
st.markdown(f"""
<div style="text-align:center;padding:20px 0 8px 0;border-top:1px solid {C['border']};margin-top:8px;">
    <span style="font-size:11px;color:{C['subtle']};letter-spacing:1px;">
        ⬡ PARCL CO. LIMITED · BUYER SEGMENTATION & INVESTMENT PROFILING ·
        UNIFIED MENTOR · JATIN RAJPAL · 2026
    </span>
</div>
""", unsafe_allow_html=True)
