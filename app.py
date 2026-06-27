# app.py
# Jatin - Parcl Buyer Segmentation Dashboard
# Real estate buyer intelligence using K-Means clustering

import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Parcl Buyer Segmentation",
    page_icon="🏠",
    layout="wide"
)

@st.cache_data
def load_data():
    df = pd.read_csv("outputs/parcl_segmented.csv")
    return df

df = load_data()

# sidebar 
st.sidebar.title("🏠 Parcl Analytics")
st.sidebar.markdown("Real Estate Buyer Intelligence")
st.sidebar.markdown("---")
st.sidebar.subheader("Filters")

all_countries = ["All"] + sorted(df["country"].dropna().unique().tolist())
selected_country = st.sidebar.selectbox("Country", all_countries)

all_regions = ["All"] + sorted(df["region"].dropna().unique().tolist())
selected_region = st.sidebar.selectbox("Region", all_regions)

all_purposes = ["All"] + sorted(df["acquisition_purpose"].dropna().unique().tolist())
selected_purpose = st.sidebar.selectbox("Acquisition Purpose", all_purposes)

all_types = ["All"] + sorted(df["client_type"].dropna().unique().tolist())
selected_type = st.sidebar.selectbox("Client Type", all_types)

# apply filters
filtered = df.copy()
if selected_country != "All":
    filtered = filtered[filtered["country"] == selected_country]
if selected_region != "All":
    filtered = filtered[filtered["region"] == selected_region]
if selected_purpose != "All":
    filtered = filtered[filtered["acquisition_purpose"] == selected_purpose]
if selected_type != "All":
    filtered = filtered[filtered["client_type"] == selected_type]

# title 
st.title("🏠 Parcl - Buyer Segmentation & Investment Profiling")
st.markdown("**Real Estate Market Intelligence** | K-Means + Hierarchical Clustering")
st.markdown("---")

# top metrics 
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Buyers", len(filtered))
col2.metric("Avg Satisfaction", round(filtered["satisfaction_score"].mean(), 2))
col3.metric("Avg Spent", f"${round(filtered['total_spent'].mean()/1000, 1)}K")
col4.metric("Avg Age", round(filtered["age"].mean(), 1))

st.markdown("---")

#  SECTION 1: BUYER SEGMENTATION OVERVIEW 
st.header("📊 Buyer Segmentation Overview")

col1, col2 = st.columns(2)

with col1:
    seg_counts = filtered["segment_label"].value_counts().reset_index()
    seg_counts.columns = ["Segment", "Count"]
    fig1 = px.pie(
        seg_counts,
        names="Segment",
        values="Count",
        title="Cluster Distribution",
        color_discrete_sequence=px.colors.qualitative.Set2,
        hole=0.3
    )
    fig1.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    fig2 = px.bar(
        seg_counts,
        x="Segment",
        y="Count",
        title="Buyer Count per Segment",
        color="Segment",
        color_discrete_sequence=px.colors.qualitative.Set2,
        text="Count"
    )
    fig2.update_traces(textposition="outside")
    fig2.update_layout(showlegend=False)
    st.plotly_chart(fig2, use_container_width=True)

# SECTION 2: INVESTOR BEHAVIOR DASHBOARD
st.markdown("---")
st.header("💼 Investor Behavior Dashboard")

col1, col2 = st.columns(2)

with col1:
    loan_data = filtered.groupby("segment_label")["loan_applied_enc"].mean().reset_index()
    loan_data.columns = ["Segment", "Loan Rate"]
    loan_data["Loan Rate %"] = (loan_data["Loan Rate"] * 100).round(1)
    fig3 = px.bar(
        loan_data,
        x="Segment",
        y="Loan Rate %",
        title="Loan Application Rate by Segment",
        color="Segment",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        text="Loan Rate %"
    )
    fig3.update_traces(textposition="outside")
    fig3.update_layout(showlegend=False)
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    spend_data = filtered.groupby("segment_label")["avg_sale_price"].mean().reset_index()
    spend_data.columns = ["Segment", "Avg Sale Price"]
    spend_data["Avg Sale Price"] = spend_data["Avg Sale Price"].round(0)
    fig4 = px.bar(
        spend_data,
        x="Segment",
        y="Avg Sale Price",
        title="Average Sale Price by Segment",
        color="Segment",
        color_discrete_sequence=px.colors.qualitative.Safe,
        text="Avg Sale Price"
    )
    fig4.update_traces(textposition="outside")
    fig4.update_layout(showlegend=False)
    st.plotly_chart(fig4, use_container_width=True)

col1, col2 = st.columns(2)

with col1:
    fig5 = px.box(
        filtered,
        x="segment_label",
        y="satisfaction_score",
        color="segment_label",
        title="Satisfaction Score by Segment",
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig5.update_layout(showlegend=False, xaxis_title="Segment", yaxis_title="Score")
    st.plotly_chart(fig5, use_container_width=True)

with col2:
    fig6 = px.histogram(
        filtered,
        x="age",
        color="segment_label",
        title="Age Distribution by Segment",
        barmode="overlay",
        opacity=0.7,
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig6.update_layout(xaxis_title="Age", yaxis_title="Count")
    st.plotly_chart(fig6, use_container_width=True)

col1, col2 = st.columns(2)

with col1:
    prop_data = filtered.groupby("segment_label")["total_properties"].mean().reset_index()
    prop_data.columns = ["Segment", "Avg Properties"]
    prop_data["Avg Properties"] = prop_data["Avg Properties"].round(2)
    fig7 = px.bar(
        prop_data,
        x="Segment",
        y="Avg Properties",
        title="Avg Properties Owned by Segment",
        color="Segment",
        color_discrete_sequence=px.colors.qualitative.Vivid,
        text="Avg Properties"
    )
    fig7.update_traces(textposition="outside")
    fig7.update_layout(showlegend=False)
    st.plotly_chart(fig7, use_container_width=True)

with col2:
    purpose_data = filtered.groupby(["segment_label", "acquisition_purpose"]).size().reset_index()
    purpose_data.columns = ["Segment", "Purpose", "Count"]
    fig8 = px.bar(
        purpose_data,
        x="Segment",
        y="Count",
        color="Purpose",
        title="Acquisition Purpose by Segment",
        barmode="group",
        color_discrete_sequence=px.colors.qualitative.Safe
    )
    st.plotly_chart(fig8, use_container_width=True)

#  SECTION 3: GEOGRAPHIC BUYER ANALYSIS 
st.markdown("---")
st.header("🌍 Geographic Buyer Analysis")

col1, col2 = st.columns(2)

with col1:
    country_data = filtered.groupby("country")["client_id"].count().reset_index()
    country_data.columns = ["Country", "Buyers"]
    fig9 = px.choropleth(
        country_data,
        locations="Country",
        locationmode="country names",
        color="Buyers",
        title="Buyer Distribution by Country",
        color_continuous_scale="Blues"
    )
    st.plotly_chart(fig9, use_container_width=True)

with col2:
    region_seg = filtered.groupby(["country", "segment_label"]).size().reset_index()
    region_seg.columns = ["Country", "Segment", "Count"]
    fig10 = px.bar(
        region_seg,
        x="Country",
        y="Count",
        color="Segment",
        title="Buyer Segments by Country",
        barmode="stack",
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    st.plotly_chart(fig10, use_container_width=True)

col1, col2 = st.columns(2)

with col1:
    referral_data = filtered.groupby("referral_channel")["client_id"].count().reset_index()
    referral_data.columns = ["Channel", "Count"]
    fig11 = px.bar(
        referral_data,
        x="Count",
        y="Channel",
        orientation="h",
        title="Buyers by Referral Channel",
        color="Count",
        color_continuous_scale="Teal"
    )
    st.plotly_chart(fig11, use_container_width=True)

with col2:
    gender_data = filtered.groupby(["segment_label", "gender"]).size().reset_index()
    gender_data.columns = ["Segment", "Gender", "Count"]
    fig12 = px.bar(
        gender_data,
        x="Segment",
        y="Count",
        color="Gender",
        title="Gender Distribution by Segment",
        barmode="group",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    st.plotly_chart(fig12, use_container_width=True)

#  SECTION 4: SEGMENT INSIGHTS PANEL 
st.markdown("---")
st.header("🔍 Segment Insights Panel")

segments = sorted(filtered["segment_label"].dropna().unique().tolist())
tabs = st.tabs(segments)

for i, seg in enumerate(segments):
    with tabs[i]:
        seg_df = filtered[filtered["segment_label"] == seg]

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Buyers", len(seg_df))
        c2.metric("Avg Age", round(seg_df["age"].mean(), 1))
        c3.metric("Avg Satisfaction", round(seg_df["satisfaction_score"].mean(), 2))
        c4.metric("Loan Rate", f"{round(seg_df['loan_applied_enc'].mean()*100, 1)}%")

        col1, col2 = st.columns(2)

        with col1:
            top_countries = seg_df["country"].value_counts().head(5).reset_index()
            top_countries.columns = ["Country", "Count"]
            fig_c = px.bar(
                top_countries,
                x="Country",
                y="Count",
                title=f"Top Countries - {seg}",
                color="Count",
                color_continuous_scale="Blues"
            )
            st.plotly_chart(fig_c, use_container_width=True)

        with col2:
            purpose_dist = seg_df["acquisition_purpose"].value_counts().reset_index()
            purpose_dist.columns = ["Purpose", "Count"]
            fig_p = px.pie(
                purpose_dist,
                names="Purpose",
                values="Count",
                title=f"Acquisition Purpose - {seg}",
                hole=0.3
            )
            st.plotly_chart(fig_p, use_container_width=True)

        st.subheader("Descriptive Statistics")
        st.dataframe(
            seg_df[["age", "satisfaction_score", "loan_applied_enc", "avg_sale_price", "total_properties"]].describe().round(2),
            use_container_width=True
        )

# --- footer ---
st.markdown("---")
st.markdown("**Parcl Co. Limited** | Buyer Segmentation Project | Unified Mentor | Jatin")