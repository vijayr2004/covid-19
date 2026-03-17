import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Global COVID-19 Analysis", layout="wide")

st.title("🌍 Global COVID-19 Data Analysis")
st.markdown("This project analyzes global COVID-19 data to identify trends, compare countries, and evaluate death and recovery rates.")

@st.cache_data
def load_data():
    # URL for COVID-19 dataset containing Confirmed, Recovered, and Deaths
    url = "https://raw.githubusercontent.com/datasets/covid-19/main/data/countries-aggregated.csv"
    try:
        df = pd.read_csv(url, parse_dates=['Date'])
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

with st.spinner("Loading COVID-19 dataset..."):
    df = load_data()

if df.empty:
    st.warning("No data loaded. Please check your internet connection or the data source.")
else:
    # Calculate Recovery Rate and Death Rate
    df['Recovery Rate (%)'] = (df['Recovered'] / df['Confirmed']) * 100
    df['Death Rate (%)'] = (df['Deaths'] / df['Confirmed']) * 100
    
    # Fill NaN values with 0
    df.fillna(0, inplace=True)

    # Sidebar for filtering
    st.sidebar.header("Filter Data")
    
    # Date range selection
    min_date = df['Date'].min().date()
    max_date = df['Date'].max().date()
    start_date = st.sidebar.date_input("Start Date", min_date, min_value=min_date, max_value=max_date)
    end_date = st.sidebar.date_input("End Date", max_date, min_value=min_date, max_value=max_date)
    
    if start_date > end_date:
        st.sidebar.error("Error: End Date must fall after Start Date.")
    
    # Country selection
    countries = sorted(df['Country'].unique())
    default_countries = ['US', 'India', 'Brazil', 'United Kingdom', 'France']
    # ensure default countries are in dataset
    default_countries = [c for c in default_countries if c in countries]
    
    selected_countries = st.sidebar.multiselect("Select Countries", countries, default=default_countries)
    
    # Filter dataset
    mask = (df['Date'].dt.date >= start_date) & (df['Date'].dt.date <= end_date) & (df['Country'].isin(selected_countries))
    filtered_df = df.loc[mask]
    
    if filtered_df.empty:
        st.write("No data available for the selected filters.")
    else:
        st.subheader("📊 Key Metrics (Latest available in selected range)")
        # Get the latest date for each selected country within the range
        latest_data = filtered_df.sort_values('Date').groupby('Country').tail(1)
        
        col1, col2, col3, col4 = st.columns(4)
        total_confirmed = latest_data['Confirmed'].sum()
        total_recovered = latest_data['Recovered'].sum()
        total_deaths = latest_data['Deaths'].sum()
        
        col1.metric("Total Confirmed", f"{total_confirmed:,.0f}")
        col2.metric("Total Recovered", f"{total_recovered:,.0f}")
        col3.metric("Total Deaths", f"{total_deaths:,.0f}")
        
        avg_recovery = (total_recovered / total_confirmed * 100) if total_confirmed > 0 else 0
        avg_death = (total_deaths / total_confirmed * 100) if total_confirmed > 0 else 0
        col4.metric("Avg Rates", f"Rec: {avg_recovery:.1f}% | Death: {avg_death:.1f}%")

        st.markdown("---")
        
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            # Trend Over Time
            st.subheader("📈 Infection Trends Over Time")
            fig_trend = px.line(filtered_df, x='Date', y='Confirmed', color='Country', title="Confirmed Cases Over Time")
            st.plotly_chart(fig_trend, use_container_width=True)
            
        with col_chart2:
            # Deaths vs Recoveries
            st.subheader("⚕️ Death & Recovery Rates Over Time")
            rate_type = st.radio("Select Rate to View:", ['Recovery Rate (%)', 'Death Rate (%)'], horizontal=True)
            fig_rates = px.line(filtered_df, x='Date', y=rate_type, color='Country', title=f"{rate_type} Over Time")
            st.plotly_chart(fig_rates, use_container_width=True)
            
        st.markdown("---")
        
        # Compare Countries - Bar Chart
        st.subheader("⚖️ Country Comparison")
        # Melting the dataframe for grouped bar chart
        melted_df = pd.melt(latest_data, id_vars=['Country'], value_vars=['Confirmed', 'Recovered', 'Deaths'], 
                            var_name='Status', value_name='Count')
        fig_bar = px.bar(melted_df, x='Country', y='Count', color='Status', barmode='group',
                         title="Total Cases Breakdown by Country", text_auto='.2s')
        st.plotly_chart(fig_bar, use_container_width=True)
        
        # Raw Data explorer
        with st.expander("View Raw Data"):
            st.dataframe(filtered_df)
