import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import folium
from streamlit_folium import st_folium

st.set_page_config(
    page_title="COVID-19 Analytics Dashboard",
    layout="wide"
)

st.title("🌍 COVID-19 Global Analytics Dashboard (Jan 2020 – Jul 2020)")

# Load Dataset
df = pd.read_csv("data/covid_19_clean_complete.csv")

df['Date'] = pd.to_datetime(df['Date'])

# =========================
# KPI SECTION
# =========================

total_confirmed = df['Confirmed'].sum()
total_deaths = df['Deaths'].sum()
total_recovered = df['Recovered'].sum()
total_active = df['Active'].sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Confirmed Cases", f"{total_confirmed:,}")
col2.metric("Deaths", f"{total_deaths:,}")
col3.metric("Recovered", f"{total_recovered:,}")
col4.metric("Active Cases", f"{total_active:,}")


# =========================
# TOP COUNTRIES
# =========================

st.subheader("🌍 Top 10 Countries")

top_countries = df.groupby(
    'Country/Region'
)['Confirmed'].sum().sort_values(ascending=False).head(10)

fig2, ax2 = plt.subplots(figsize=(10,5))

top_countries.plot(kind='bar', ax=ax2)

st.pyplot(fig2)

# =========================
# GLOBAL COVID GROWTH TREND
# =========================

st.subheader("📈 Global COVID-19 Growth Trend")

daily_cases = df.groupby(
    
    'Date'
)['Confirmed'].sum()

fig2, ax2 = plt.subplots(figsize=(14,6))

ax2.plot(
    
    daily_cases,
    
    color='red',
    
    linewidth=3
)

ax2.set_xlabel("Date")

ax2.set_ylabel("Confirmed Cases")

ax2.set_title("Global COVID-19 Growth Trend")

st.pyplot(fig2)


# =========================
# GLOBAL COVID MAP
# =========================

st.subheader("🗺️ Global COVID Map")

latest = df[df['Date'] == df['Date'].max()]

covid_map = folium.Map(
    
    location=[20,0],
    
    zoom_start=2,
    
    tiles='CartoDB positron',
    
    zoom_control=True,
    
    dragging=True,
    
    scrollWheelZoom=True,
    
    doubleClickZoom=True
)

for _, row in latest.iterrows():
    
    folium.CircleMarker(
        
        location=[row['Lat'], row['Long']],
        
        radius=max(row['Confirmed'] / 500000, 3),
        
        popup=(
            f"Country: {row['Country/Region']}<br>"
            f"Confirmed: {row['Confirmed']}<br>"
            f"Deaths: {row['Deaths']}<br>"
            f"Recovered: {row['Recovered']}"
        ),
        
        color='red',
        
        fill=True,
        
        fill_color='red',
        
        fill_opacity=0.7
        
    ).add_to(covid_map)

st_folium(
    
    covid_map,
    
    width=1200,
    
    height=600,
    
    returned_objects=[]
)
# =========================
# COUNTRY COMPARISON
# =========================

st.subheader("📊 Country Comparison")

countries = ['India', 'US', 'Brazil', 'Russia']

country_df = df[df['Country/Region'].isin(countries)]

fig3, ax3 = plt.subplots(figsize=(12,5))

for country in countries:
    
    temp = country_df[
        country_df['Country/Region'] == country
    ]
    
    ax3.plot(
        temp['Date'],
        temp['Confirmed'],
        label=country,
        linewidth=3
    )

ax3.legend()

st.pyplot(fig3)

# =========================
# DAILY NEW COVID CASES
# =========================

st.subheader("📈 Daily New COVID-19 Cases Worldwide")

daily_cases = df.groupby(
    
    'Date'
)['Confirmed'].sum()

daily_new_cases = daily_cases.diff()

fig3, ax3 = plt.subplots(figsize=(14,6))

ax3.plot(
    
    daily_new_cases,
    
    color='orange',
    
    linewidth=2
)

ax3.set_xlabel("Date")

ax3.set_ylabel("Daily New Cases")

ax3.set_title("Daily New COVID-19 Cases Worldwide")

st.pyplot(fig3)

# =========================
# ANIMATED GLOBAL COVID-19 SPREAD
# =========================

st.subheader("🎬 Animated Global COVID-19 Spread")

animated_df = df.groupby(
    
    ['Date', 'Country/Region']
)[['Confirmed', 'Lat', 'Long']].sum().reset_index()

fig = px.scatter_geo(
    
    animated_df,
    
    lat='Lat',
    
    lon='Long',
    
    size='Confirmed',
    
    color='Confirmed',
    
    hover_name='Country/Region',
    
    animation_frame=animated_df['Date'].astype(str),
    
    projection='natural earth',
    
    color_continuous_scale='Reds',
    
    size_max=40,
    
    title='Animated Global COVID-19 Spread'
)

fig.update_layout(
    
    height=700,
    
    geo=dict(
        
        showcountries=True,
        
        showcoastlines=True,
        
        showland=True,
        
        landcolor='rgb(240,240,240)',
        
        coastlinecolor='black'
    )
)

st.plotly_chart(
    
    fig,
    
    use_container_width=True
)
# =========================
# COVID-19 COUNTRY-WISE GROWTH RACE
# =========================

st.subheader("🏁 COVID-19 Country-wise Growth Race")

top_dynamic = df.groupby(
    
    ['Date', 'Country/Region']
)['Confirmed'].sum().reset_index()

top_10_dynamic = top_dynamic.groupby('Date').apply(
    
    lambda x: x.nlargest(10, 'Confirmed')
).reset_index()

fig = px.bar(
    
    top_10_dynamic,
    
    x='Confirmed',
    
    y='Country/Region',
    
    color='Country/Region',
    
    animation_frame='Date',
    
    orientation='h',
    
    title='COVID-19 Country-wise Growth Race'
)

fig.update_layout(
    
    height=700,
    
    yaxis=dict(categoryorder='total ascending'),
    
    xaxis_title='Confirmed Cases',
    
    yaxis_title='Country'
)

st.plotly_chart(
    
    fig,
    
    use_container_width=True
)

# =========================
# TOP COUNTRIES BY RECOVERY RATE
# =========================

st.subheader("💚 Top Countries by Recovery Rate")

recovery_df = df.groupby(
    
    'Country/Region'
)[['Confirmed', 'Recovered']].sum()

recovery_df['Recovery Rate'] = (
    
    recovery_df['Recovered'] /
    
    recovery_df['Confirmed']
) * 100

recovery_df = recovery_df.sort_values(
    
    by='Recovery Rate',
    
    ascending=False
).head(10)

fig, ax = plt.subplots(figsize=(14,6))

bars = ax.bar(
    
    recovery_df.index,
    
    recovery_df['Recovery Rate'],
    
    color='green'
)

ax.set_title(
    
    "Top Countries by Recovery Rate",
    
    fontsize=18,
    
    fontweight='bold'
)

ax.set_xlabel("Country", fontsize=12)

ax.set_ylabel("Recovery Rate (%)", fontsize=12)

plt.xticks(rotation=45)

# VALUE LABELS
for bar in bars:
    
    height = bar.get_height()
    
    ax.text(
        
        bar.get_x() + bar.get_width()/2,
        
        height + 0.5,
        
        f'{height:.1f}%',
        
        ha='center'
    )

st.pyplot(fig)
