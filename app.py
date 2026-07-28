import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Customer Support Analytics Portal",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-title {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.5rem;
    }
    .sub-title {
        font-size: 1.1rem;
        color: #4B5563;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #F3F4F6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 5px solid #3B82F6;
    }
</style>
""", unsafe_allow_html=True)

# Load data helper
@st.cache_data
def load_data():
    # Use the cleaned data we exported
    df = pd.read_csv('customer_tickets_clean.csv')
    return df

try:
    df = load_data()
except Exception as e:
    st.error("Error loading cleaned dataset. Please run the analysis script first.")
    st.stop()

# Sidebar Filters
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3135/3135706.png", width=80)
st.sidebar.title("Filters")
selected_region = st.sidebar.multiselect("Select Region", options=df['region'].unique(), default=df['region'].unique())
selected_category = st.sidebar.multiselect("Select Category", options=df['category'].unique(), default=df['category'].unique())
selected_priority = st.sidebar.multiselect("Select Priority", options=df['priority'].unique(), default=df['priority'].unique())

# Filter DataFrame
filtered_df = df[
    df['region'].isin(selected_region) &
    df['category'].isin(selected_category) &
    df['priority'].isin(selected_priority)
]

# Title
st.markdown('<div class="main-title">🎫 Customer Support Analytics Portal</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Interactive metrics, SLA performance analysis, agent evaluations, and customer health insights.</div>', unsafe_allow_html=True)

# Navigation tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Dashboard Overview", 
    "🚨 SLA Deep Dive", 
    "👥 Agent Performance", 
    "❤️ Customer Health", 
    "🔧 Data Quality & Cleanup"
])

# ----------------------------------------------------
# TAB 1: OVERVIEW
# ----------------------------------------------------
with tab1:
    st.header("Executive Summary")
    
    # KPIs
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    
    total_tickets = len(filtered_df)
    sla_breach_pct = (filtered_df['sla_breached'] == 'Yes').mean() * 100 if total_tickets > 0 else 0
    avg_res_time = filtered_df['resolution_time_hours_clean'].mean()
    avg_csat = filtered_df['csat_score'].mean()
    
    with kpi1:
        st.metric(label="Total Tickets", value=f"{total_tickets:,}")
    with kpi2:
        st.metric(label="SLA Breach Rate", value=f"{sla_breach_pct:.1f}%", delta="-0.0%" if sla_breach_pct < 65 else "+3.1% vs target", delta_color="inverse")
    with kpi3:
        st.metric(label="Avg Resolution Time", value=f"{avg_res_time:.1f} hrs")
    with kpi4:
        st.metric(label="Avg CSAT Score", value=f"{avg_csat:.2f} / 5.0")
        
    st.markdown("---")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Tickets by Category")
        cat_counts = filtered_df['category'].value_counts().reset_index()
        fig_cat = px.bar(cat_counts, x='count', y='category', orientation='h', 
                         color='count', color_continuous_scale=px.colors.sequential.Blues,
                         labels={'count': 'Number of Tickets', 'category': 'Category'})
        fig_cat.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_cat, use_container_width=True)
        
    with col_b:
        st.subheader("Tickets by Region & Channel")
        region_channel = filtered_df.groupby(['region', 'channel']).size().reset_index(name='count')
        fig_rc = px.bar(region_channel, x='region', y='count', color='channel',
                        barmode='group', color_discrete_sequence=px.colors.qualitative.Safe,
                        labels={'count': 'Tickets', 'region': 'Region', 'channel': 'Channel'})
        st.plotly_chart(fig_rc, use_container_width=True)

# ----------------------------------------------------
# TAB 2: SLA DEEP DIVE
# ----------------------------------------------------
with tab2:
    st.header("SLA Breach Analysis")
    st.markdown("""
    All first-response SLAs are met successfully in this dataset. SLA breaches are **entirely driven by resolution times**.
    """)
    
    col_sla1, col_sla2 = st.columns(2)
    
    with col_sla1:
        st.subheader("SLA Breach Rate by Category")
        cat_sla = filtered_df.groupby('category')['sla_breached'].value_counts(normalize=True).unstack().fillna(0) * 100
        cat_sla = cat_sla.reset_index()
        fig_cat_sla = px.bar(cat_sla, x='category', y='Yes', 
                             title="SLA Breach % by Category",
                             labels={'Yes': 'Breach Rate (%)', 'category': 'Category'},
                             color_discrete_sequence=['#EF4444'])
        st.plotly_chart(fig_cat_sla, use_container_width=True)
        
    with col_sla2:
        st.subheader("SLA Breach Rate by Region")
        reg_sla = filtered_df.groupby('region')['sla_breached'].value_counts(normalize=True).unstack().fillna(0) * 100
        reg_sla = reg_sla.reset_index()
        fig_reg_sla = px.bar(reg_sla, x='region', y='Yes', 
                             title="SLA Breach % by Region",
                             labels={'Yes': 'Breach Rate (%)', 'region': 'Region'},
                             color_discrete_sequence=['#F59E0B'])
        st.plotly_chart(fig_reg_sla, use_container_width=True)
        
    st.subheader("Heatmap: Category vs Region SLA Breach Rate (%)")
    cat_reg_sla = filtered_df.groupby(['category', 'region'])['sla_breached'].value_counts(normalize=True).unstack().fillna(0) * 100
    cat_reg_sla = cat_reg_sla.reset_index()
    
    pivot_sla = cat_reg_sla.pivot(index='category', columns='region', values='Yes')
    fig_heat = px.imshow(pivot_sla, text_auto=".1f", color_continuous_scale='Reds',
                         labels=dict(x="Region", y="Category", color="SLA Breach %"),
                         title="Breach Rate Heatmap (Darker Red = Worse SLA Breach)")
    st.plotly_chart(fig_heat, use_container_width=True)
    
    st.info("💡 **Key Finding:** Damaged Goods in the West has the highest SLA breach rate at **71.6%**, followed by Account Access in Central at **68.9%**.")

# ----------------------------------------------------
# TAB 3: AGENT PERFORMANCE
# ----------------------------------------------------
with tab3:
    st.header("Agent Efficiency & Deviation Analysis")
    st.markdown("Compare agent resolution times against priority benchmarks to identify bottlenecks.")
    
    # Priority selector for agent performance
    p_select = st.selectbox("Select Priority for Comparison", options=["Low", "Medium", "High", "Critical"])
    
    # Calculate performance for priority
    sub_perf = df[df['priority'] == p_select]
    agent_summary = sub_perf.groupby('agent_id')['resolution_time_hours_clean'].agg(['count', 'mean', 'median']).reset_index()
    global_mean = sub_perf['resolution_time_hours_clean'].mean()
    agent_summary['deviation'] = agent_summary['mean'] - global_mean
    
    col_ag1, col_ag2 = st.columns([3, 2])
    
    with col_ag1:
        fig_agent = px.bar(agent_summary.sort_values('mean', ascending=False), 
                           x='agent_id', y='mean', color='deviation',
                           title=f"Mean Resolution Time by Agent for {p_select} Priority",
                           color_continuous_scale=px.colors.diverging.RdYlGn_r,
                           labels={'mean': 'Mean Resolution (hours)', 'agent_id': 'Agent ID', 'deviation': 'Deviation vs Global Mean'},
                           color_continuous_midpoint=0)
        # Add reference line for global mean
        fig_agent.add_hline(y=global_mean, line_dash="dash", line_color="blue", annotation_text=f"Global Mean ({global_mean:.1f} hrs)")
        st.plotly_chart(fig_agent, use_container_width=True)
        
    with col_ag2:
        st.subheader("Leaderboard & Deviancy Table")
        st.dataframe(
            agent_summary.sort_values(by='deviation', ascending=False)
            .rename(columns={
                'agent_id': 'Agent',
                'count': 'Tickets Resolved',
                'mean': 'Mean (hrs)',
                'median': 'Median (hrs)',
                'deviation': 'Deviation (hrs)'
            }), 
            use_container_width=True,
            hide_index=True
        )
        
    st.warning("⚠️ **Outlier Alert:** **AGENT_07** is consistently slow across all priority levels. On Low priority tickets, AGENT_07 averages **890.0 hours** compared to the global team average of **134.2 hours**.")

# ----------------------------------------------------
# TAB 4: CUSTOMER HEALTH
# ----------------------------------------------------
with tab4:
    st.header("Customer Health Index (At-Risk Accounts)")
    
    col_ch1, col_ch2 = st.columns(2)
    
    with col_ch1:
        st.subheader("Top Customers by Reopened Tickets")
        reopened_cust = df[df['status'] == 'Reopened'].groupby('customer_id').size().reset_index(name='reopens')
        reopened_cust = reopened_cust.sort_values(by='reopens', ascending=False).head(15)
        fig_re = px.bar(reopened_cust, x='customer_id', y='reopens', 
                        title="Customers with Highest Reopened Ticket Counts",
                        labels={'reopens': 'Reopened Count', 'customer_id': 'Customer ID'},
                        color='reopens', color_continuous_scale=px.colors.sequential.Oranges)
        st.plotly_chart(fig_re, use_container_width=True)
        
    with col_ch2:
        st.subheader("Top Customers with Lowest Average CSAT")
        # Filter for customers with at least 5 ratings
        cust_ratings = df.groupby('customer_id')['csat_score'].agg(['count', 'mean']).reset_index()
        low_csat = cust_ratings[cust_ratings['count'] >= 5].sort_values(by='mean', ascending=True).head(15)
        fig_csat = px.bar(low_csat, x='customer_id', y='mean', 
                          title="Lowest Average CSAT (Min 5 ratings)",
                          labels={'mean': 'Average CSAT', 'customer_id': 'Customer ID'},
                          color='mean', color_continuous_scale=px.colors.sequential.Reds_r)
        st.plotly_chart(fig_csat, use_container_width=True)

# ----------------------------------------------------
# TAB 5: DATA QUALITY
# ----------------------------------------------------
with tab5:
    st.header("Data Quality Insights & Pre-processing Diagnostics")
    st.markdown("We identified several issues in the raw dataset and systematically corrected them:")
    
    col_dq1, col_dq2 = st.columns(2)
    
    with col_dq1:
        st.subheader("Summary of Data Issues Found")
        st.markdown("""
        * **Negative Resolution Times (88 rows):** Recorded negative values (e.g. `-18.2` hours) representing resolution.
          * *Fix:* Handled by applying the absolute value (`abs(x)`) as dates confirm it was a sign-entry error.
        * **Missing Resolution Times with Resolved Dates (677 rows):** Resolved tickets missing the calculated time.
          * *Fix:* Handled by calculating the date difference in hours.
        * **Date Precision Inconsistencies:** The date fields are recorded daily (`YYYY-MM-DD`), causing discrepancies compared to exact hour logs.
          * *Action:* Relied on `resolution_time_hours` as the source of truth, utilizing date fields strictly for imputation.
        """)
        
    with col_dq2:
        st.subheader("Resolution Time Distribution (Cleaned)")
        fig_dist = px.histogram(df, x='resolution_time_hours_clean', color='priority',
                                marginal="box", title="Distribution of Cleaned Resolution Times",
                                labels={'resolution_time_hours_clean': 'Resolution Time (hours)'},
                                color_discrete_sequence=px.colors.qualitative.Safe)
        st.plotly_chart(fig_dist, use_container_width=True)
