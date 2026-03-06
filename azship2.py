import streamlit as st
import pandas as pd
import plotly.express as px
from fpdf import FPDF
import io

# Page configuration
st.set_page_config(page_title="Sales Geography Dashboard", layout="wide")

st.title("Sales Geography Dashboard")

# 1. File Uploader
uploaded_file = st.sidebar.file_uploader("Upload 'Sales_by_Geography' CSV", type="csv")

if uploaded_file:
    # Read CSV
    df = pd.read_csv(uploaded_file)
    
    # Coordinates for Indian States (Approximate Centers)
    state_coords = {
        'MAHARASHTRA': [19.75, 75.71], 'WEST BENGAL': [22.98, 87.85], 'DELHI': [28.61, 77.20],
        'KARNATAKA': [15.31, 75.71], 'TAMIL NADU': [11.12, 78.65], 'TELANGANA': [18.11, 79.01],
        'UTTAR PRADESH': [26.84, 80.94], 'GUJARAT': [22.25, 71.19], 'KERALA': [10.85, 76.27],
        'HARYANA': [29.05, 76.08], 'RAJASTHAN': [27.02, 74.21], 'ODISHA': [20.95, 85.09],
        'CHATTISGARH': [21.27, 81.86], 'MADHYA PRADESH': [23.47, 77.94], 'PUNJAB': [31.14, 75.34],
        'ANDHRA PRADESH': [15.91, 79.74], 'BIHAR': [25.09, 85.31], 'ASSAM': [26.20, 92.93],
        'JHARKHAND': [23.61, 85.27], 'UTTARAKHAND': [30.06, 79.01], 'JAMMU & KASHMIR': [33.27, 75.34],
        'HIMACHAL PRADESH': [31.10, 77.17], 'GOA': [15.29, 74.12], 'CHANDIGARH': [30.73, 76.77],
        'PUDUCHERRY': [11.94, 79.80], 'MANIPUR': [24.66, 93.90], 'TRIPURA': [23.94, 91.98],
        'MEGHALAYA': [25.46, 91.36], 'NAGALAND': [26.15, 94.56], 'GOA': [15.29, 74.12]
    }

    # Sidebar Controls
    st.sidebar.header("Dashboard Controls")
    
    # ASIN Dropdown (Default to "All")
    asin_options = ["All"] + sorted(df['asin'].unique().tolist())
    selected_asin = st.sidebar.selectbox("Filter by ASIN", options=asin_options, index=0)
    
    # Metric Selection (Amount and Quantity)
    metric = st.sidebar.radio("Primary Metric", ["orderAmt", "orderQuantity"], format_func=lambda x: "Order Amount" if x == "orderAmt" else "Order Quantity")
    metric_label = "Total Sales (Amount)" if metric == "orderAmt" else "Total Units (Quantity)"

    # Filter Data
    filtered_df = df.copy()
    if selected_asin != "All":
        filtered_df = filtered_df[filtered_df['asin'] == selected_asin]

    # Aggregation for Table and Maps
    state_data = filtered_df.groupby('stateName').agg({
        'orderAmt': 'sum',
        'orderQuantity': 'sum'
    }).reset_index().sort_values(by=metric, ascending=False)

    # Visualizations
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader(f"State Summary: {metric_label}")
        st.dataframe(state_data[['stateName', 'orderAmt', 'orderQuantity']], use_container_width=True, hide_index=True)

    with col2:
        st.subheader(f"Top 10 States ({metric_label})")
        fig_bar = px.bar(state_data.head(10), x='stateName', y=metric, color=metric, color_continuous_scale='Blues')
        st.plotly_chart(fig_bar, use_container_width=True)

    # Large Map Section
    st.markdown("---")
    st.subheader("Geographic Sales Distribution")
    
    # Add coordinates to the aggregated data
    state_data['lat'] = state_data['stateName'].str.upper().map(lambda x: state_coords.get(x, [None, None])[0])
    state_data['lon'] = state_data['stateName'].str.upper().map(lambda x: state_coords.get(x, [None, None])[1])
    map_df = state_data.dropna(subset=['lat', 'lon'])

    fig_map = px.scatter_geo(
        map_df,
        lat='lat',
        lon='lon',
        size=metric,
        hover_name='stateName',
        hover_data={'lat': False, 'lon': False, 'orderAmt': True, 'orderQuantity': True},
        scope='asia',
        template='plotly_white',
        height=700  # Increased map height
    )
    
    # Focus map on India
    fig_map.update_geos(
        lataxis_range=[5, 38], 
        lonaxis_range=[65, 100],
        resolution=50,
        showcoastlines=True, 
        coastlinecolor="RebeccaPurple",
        showland=True, 
        landcolor="LightGreen",
        showocean=True, 
        oceancolor="LightBlue",
        showlakes=True, 
        lakecolor="Blue",
        showcountries=True
    )
    
    st.plotly_chart(fig_map, use_container_width=True)

    # PDF Download Section
    st.sidebar.markdown("---")
    if st.sidebar.button("Generate PDF Report"):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="Sales Geography Summary Report", ln=True, align='C')
        pdf.ln(10)
        
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(80, 10, "State Name", border=1)
        pdf.cell(50, 10, "Order Amt", border=1)
        pdf.cell(50, 10, "Order Qty", border=1)
        pdf.ln()
        
        pdf.set_font("Arial", '', 10)
        for _, row in state_data.iterrows():
            pdf.cell(80, 10, str(row['stateName']), border=1)
            pdf.cell(50, 10, f"{row['orderAmt']:,.2f}", border=1)
            pdf.cell(50, 10, str(row['orderQuantity']), border=1)
            pdf.ln()
        
        pdf_bytes = pdf.output(dest='S')
        st.sidebar.download_button(
            label="Download PDF",
            data=pdf_bytes,
            file_name="sales_report.pdf",
            mime="application/pdf"
        )

else:
    st.info("Please upload the CSV file to view the dashboard.")
