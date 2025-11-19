# Loading and exploring the uploaded Excel dataset, computing key metrics, and creating plots.
# This code runs in the notebook and will display tables and charts for the analysis report.
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc
from datetime import datetime



# Load all sheets
df = pd.read_excel("Confectionary - Data Visualisation.xlsx")
df.dropna(inplace=True)
df['Confectionary'].unique()
df['Confectionary'] = df['Confectionary'].replace({'Caramel nut': 'Caramel Nut', 'Choclate Chunk': 'Chocolate Chunk'})

# Data preprocessing
df['Date'] = pd.to_datetime(df['Date'])
df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month
df['Month_Name'] = df['Date'].dt.strftime('%B')
df['Quarter'] = df['Date'].dt.quarter
df['Profit_Margin'] = (df['Profit(£)'] / df['Revenue(£)']) * 100

# Create summary statistics
regional_summary = df.groupby('Country(UK)').agg({
    'Revenue(£)': 'sum',
    'Profit(£)': 'sum',
    'Units Sold': 'sum',
    'Cost(£)': 'sum'
}).reset_index()
regional_summary['Profit_Margin'] = (regional_summary['Profit(£)'] / regional_summary['Revenue(£)']) * 100

# Product performance by region
product_region = df.groupby(['Country(UK)', 'Confectionary']).agg({
    'Revenue(£)': 'sum',
    'Profit(£)': 'sum',
    'Units Sold': 'sum'
}).reset_index()
product_region['Profit_Margin'] = (product_region['Profit(£)'] / product_region['Revenue(£)']) * 100

# Time series analysis
monthly_sales = df.groupby(['Year', 'Month', 'Country(UK)']).agg({
    'Revenue(£)': 'sum',
    'Profit(£)': 'sum',
    'Units Sold': 'sum'
}).reset_index()

# Find highest and lowest profit margins by region
max_profit_margin = product_region.loc[product_region.groupby('Country(UK)')['Profit_Margin'].idxmax()]
min_profit_margin = product_region.loc[product_region.groupby('Country(UK)')['Profit_Margin'].idxmin()]



# Initialize Dash app
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.LUX])

# Color scheme
colors = {
    'background': '#f8f9fa',
    'text': '#2c3e50',
    'primary': '#3498db',
    'secondary': '#e74c3c',
    'success': '#2ecc71',
    'warning': '#f39c12'
}

# App layout
app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H1("British Confectionary Council", 
                   style={'textAlign': 'center', 'color': colors['text'], 'marginTop': '20px', 'fontWeight': 'bold'}),
            html.H3("Regional Distribution & Performance Dashboard", 
                   style={'textAlign': 'center', 'color': colors['primary'], 'marginBottom': '30px'})
        ])
    ]),
    
    # Key Metrics Row
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Total Revenue", className="card-title"),
                    html.H2(f"£{df['Revenue(£)'].sum():,.0f}", style={'color': colors['primary']})
                ])
            ], color="light")
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Total Profit", className="card-title"),
                    html.H2(f"£{df['Profit(£)'].sum():,.0f}", style={'color': colors['success']})
                ])
            ], color="light")
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Units Sold", className="card-title"),
                    html.H2(f"{df['Units Sold'].sum():,.0f}", style={'color': colors['warning']})
                ])
            ], color="light")
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Avg Profit Margin", className="card-title"),
                    html.H2(f"{df['Profit_Margin'].mean():.1f}%", style={'color': colors['secondary']})
                ])
            ], color="light")
        ], width=3)
    ], className="mb-4"),
    
    # Filters Row
    dbc.Row([
        dbc.Col([
            html.Label("Select Region:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='region-filter',
                options=[{'label': 'All Regions', 'value': 'All'}] + 
                        [{'label': region, 'value': region} for region in sorted(df['Country(UK)'].unique())],
                value='All',
                clearable=False
            )
        ], width=4),
        dbc.Col([
            html.Label("Select Confectionary:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='product-filter',
                options=[{'label': 'All Products', 'value': 'All'}] + 
                        [{'label': product, 'value': product} for product in sorted(df['Confectionary'].unique())],
                value='All',
                clearable=False
            )
        ], width=4),
        dbc.Col([
            html.Label("Select Year:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='year-filter',
                options=[{'label': 'All Years', 'value': 'All'}] + 
                        [{'label': str(year), 'value': year} for year in sorted(df['Year'].unique())],
                value='All',
                clearable=False
            )
        ], width=4)
    ], className="mb-4"),
    
    # Regional Performance Map and Profit Margin
    dbc.Row([
        dbc.Col([
            dcc.Graph(id='regional-revenue-map')
        ], width=6),
        dbc.Col([
            dcc.Graph(id='profit-margin-by-region')
        ], width=6)
    ], className="mb-4"),
    
    # Product Performance
    dbc.Row([
        dbc.Col([
            dcc.Graph(id='product-performance')
        ], width=12)
    ], className="mb-4"),
    
    # Time Series Analysis
    dbc.Row([
        dbc.Col([
            dcc.Graph(id='time-series-revenue')
        ], width=12)
    ], className="mb-4"),
    
    # Detailed Tables
    dbc.Row([
        dbc.Col([
            html.H4("Highest Profit Margin Products by Region", style={'color': colors['success']}),
            dcc.Graph(id='max-profit-table')
        ], width=6),
        dbc.Col([
            html.H4("Lowest Profit Margin Products by Region", style={'color': colors['secondary']}),
            dcc.Graph(id='min-profit-table')
        ], width=6)
    ], className="mb-4"),
    
    # Peak Sales Period Analysis
    dbc.Row([
        dbc.Col([
            dcc.Graph(id='seasonal-analysis')
        ], width=12)
    ], className="mb-4")
    
], fluid=True, style={'backgroundColor': colors['background']})

# Single Callback for all outputs
@app.callback(
    [Output('regional-revenue-map', 'figure'),
     Output('profit-margin-by-region', 'figure'),
     Output('product-performance', 'figure'),
     Output('time-series-revenue', 'figure'),
     Output('max-profit-table', 'figure'),
     Output('min-profit-table', 'figure'),
     Output('seasonal-analysis', 'figure')],
    [Input('region-filter', 'value'),
     Input('product-filter', 'value'),
     Input('year-filter', 'value')]
)
def update_dashboard(selected_region, selected_product, selected_year):
    # Filter data
    filtered_df = df.copy()
    if selected_region != 'All':
        filtered_df = filtered_df[filtered_df['Country(UK)'] == selected_region]
    if selected_product != 'All':
        filtered_df = filtered_df[filtered_df['Confectionary'] == selected_product]
    if selected_year != 'All':
        filtered_df = filtered_df[filtered_df['Year'] == selected_year]
    
    # 1. Regional Revenue Map (Bar Chart)
    regional_data = filtered_df.groupby('Country(UK)').agg({
        'Revenue(£)': 'sum',
        'Profit(£)': 'sum',
        'Units Sold': 'sum'
    }).reset_index()
    
    fig1 = px.bar(regional_data, x='Country(UK)', y='Revenue(£)', 
                  title='Revenue by Region',
                  color='Revenue(£)',
                  color_continuous_scale='RdYlGn',
                  labels={'Revenue(£)': 'Revenue (£)'})
    fig1.update_layout(showlegend=False, template='plotly_white')
    
    # 2. Profit Margin by Region
    regional_margin = filtered_df.groupby('Country(UK)').agg({
        'Revenue(£)': 'sum',
        'Profit(£)': 'sum'
    }).reset_index()
    regional_margin['Profit_Margin'] = (regional_margin['Profit(£)'] / regional_margin['Revenue(£)']) * 100
    
    fig2 = px.bar(regional_margin, x='Country(UK)', y='Profit_Margin',
                  title='Profit Margin by Region (%)',
                  color='Profit_Margin',
                  color_continuous_scale='RdYlGn',
                  labels={'Profit_Margin': 'Profit Margin (%)'})
    fig2.update_layout(showlegend=False, template='plotly_white')
    
    # 3. Product Performance
    product_perf = filtered_df.groupby('Confectionary').agg({
        'Revenue(£)': 'sum',
        'Profit(£)': 'sum',
        'Units Sold': 'sum'
    }).reset_index()
    product_perf['Profit_Margin'] = (product_perf['Profit(£)'] / product_perf['Revenue(£)']) * 100
    product_perf = product_perf.sort_values('Revenue(£)', ascending=False)
    
    fig3 = make_subplots(specs=[[{"secondary_y": True}]])
    fig3.add_trace(
        go.Bar(name='Revenue', x=product_perf['Confectionary'], y=product_perf['Revenue(£)'],
               marker_color=colors['primary']),
        secondary_y=False
    )
    fig3.add_trace(
        go.Scatter(name='Profit Margin', x=product_perf['Confectionary'], y=product_perf['Profit_Margin'],
                   mode='lines+markers', marker_color=colors['secondary'], line=dict(width=3)),
        secondary_y=True
    )
    fig3.update_layout(title_text='Product Performance: Revenue & Profit Margin', template='plotly_white')
    fig3.update_xaxes(title_text="Confectionary Type")
    fig3.update_yaxes(title_text="Revenue (£)", secondary_y=False)
    fig3.update_yaxes(title_text="Profit Margin (%)", secondary_y=True)
    
    # 4. Time Series Revenue
    time_data = filtered_df.groupby(['Year', 'Month', 'Country(UK)']).agg({
        'Revenue(£)': 'sum'
    }).reset_index()
    time_data['Date'] = pd.to_datetime(time_data[['Year', 'Month']].assign(Day=1))
    
    fig4 = px.line(time_data, x='Date', y='Revenue(£)', color='Country(UK)',
                   title='Revenue Trends Over Time by Region',
                   labels={'Revenue(£)': 'Revenue (£)', 'Date': 'Date'})
    fig4.update_layout(hovermode='x unified', template='plotly_white')
    
    # 5. Max Profit Margin Table
    max_pm_data = filtered_df.groupby(['Country(UK)', 'Confectionary']).agg({
        'Revenue(£)': 'sum',
        'Profit(£)': 'sum'
    }).reset_index()
    max_pm_data['Profit_Margin'] = (max_pm_data['Profit(£)'] / max_pm_data['Revenue(£)']) * 100
    max_pm_by_region = max_pm_data.loc[max_pm_data.groupby('Country(UK)')['Profit_Margin'].idxmax()]
    
    fig5 = go.Figure(data=[go.Table(
        header=dict(values=['Region', 'Confectionary', 'Profit Margin (%)', 'Revenue (£)'],
                    fill_color=colors['success'],
                    font=dict(color='white', size=12),
                    align='left'),
        cells=dict(values=[max_pm_by_region['Country(UK)'], 
                          max_pm_by_region['Confectionary'],
                          max_pm_by_region['Profit_Margin'].round(2),
                          max_pm_by_region['Revenue(£)'].apply(lambda x: f'£{x:,.0f}')],
                   fill_color='lavender',
                   align='left'))
    ])
    fig5.update_layout(title='Highest Profit Margin Products by Region', template='plotly_white')
    
    # 6. Min Profit Margin Table
    min_pm_by_region = max_pm_data.loc[max_pm_data.groupby('Country(UK)')['Profit_Margin'].idxmin()]
    
    fig6 = go.Figure(data=[go.Table(
        header=dict(values=['Region', 'Confectionary', 'Profit Margin (%)', 'Revenue (£)'],
                    fill_color=colors['secondary'],
                    font=dict(color='white', size=12),
                    align='left'),
        cells=dict(values=[min_pm_by_region['Country(UK)'], 
                          min_pm_by_region['Confectionary'],
                          min_pm_by_region['Profit_Margin'].round(2),
                          min_pm_by_region['Revenue(£)'].apply(lambda x: f'£{x:,.0f}')],
                   fill_color='mistyrose',
                   align='left'))
    ])
    fig6.update_layout(title='Lowest Profit Margin Products by Region', template='plotly_white')
    
    # 7. Seasonal Analysis - Peak Sales Period
    seasonal_data = filtered_df.groupby(['Month_Name', 'Country(UK)']).agg({
        'Revenue(£)': 'sum',
        'Units Sold': 'sum'
    }).reset_index()
    
    month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    seasonal_data['Month_Name'] = pd.Categorical(seasonal_data['Month_Name'], 
                                                  categories=month_order, 
                                                  ordered=True)
    seasonal_data = seasonal_data.sort_values('Month_Name')
    
    fig7 = px.bar(seasonal_data, x='Month_Name', y='Revenue(£)', color='Country(UK)',
                  title='Seasonal Sales Pattern: Peak Sales Periods by Region',
                  labels={'Month_Name': 'Month', 'Revenue(£)': 'Revenue (£)'},
                  barmode='group')
    fig7.update_layout(template='plotly_white')
    
    return fig1, fig2, fig3, fig4, fig5, fig6, fig7


# Run the app
if __name__ == '__main__':
    app.run(debug=True, port=8050)
    
    