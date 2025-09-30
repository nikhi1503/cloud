#!/usr/bin/env python3
"""
Live Dashboard with Real Anomaly Data Display
Modified to show actual anomaly data we created
"""

import dash
from dash import dcc, html, Input, Output, callback
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os

class LiveAnomalyDashboard:
    def __init__(self):
        self.app = dash.Dash(__name__)
        self.app.title = "Live Threat Detection Dashboard"
        self.setup_layout()
        self.setup_callbacks()
    
    def load_anomaly_data(self):
        """Load the real anomaly data we created"""
        try:
            # Load CSV data
            if os.path.exists('current_anomaly_data.csv'):
                data = pd.read_csv('current_anomaly_data.csv')
                data['timestamp'] = pd.to_datetime(data['timestamp'])
                print(f"✅ Loaded {len(data)} data points from CSV")
            else:
                # Generate fallback data if file doesn't exist
                data = self.generate_fallback_data()
                print("⚠️ Using fallback data")
            
            # Load JSON status
            current_status = {}
            if os.path.exists('current_anomaly.json'):
                with open('current_anomaly.json', 'r') as f:
                    current_status = json.load(f)
                print("✅ Loaded current status from JSON")
            
            return data, current_status
            
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return self.generate_fallback_data(), {}
    
    def generate_fallback_data(self):
        """Generate fallback data if files don't exist"""
        now = datetime.now()
        timestamps = pd.date_range(start=now - timedelta(hours=2), end=now, freq='5min')
        n_points = len(timestamps)
        
        return pd.DataFrame({
            'timestamp': timestamps,
            'cpu_usage': np.random.normal(0.95, 0.02, n_points),  # High CPU
            'network_traffic': np.random.normal(5.0, 0.1, n_points),  # High network
            'failed_login_attempts': np.random.poisson(100, n_points),  # High logins
            'memory_usage': np.random.normal(0.4, 0.1, n_points),
            'disk_io': np.random.normal(0.3, 0.08, n_points),
            'anomaly_score': np.random.uniform(0.8, 1.0, n_points),  # High anomaly scores
            'is_anomaly': [True] * n_points  # All anomalies
        })
    
    def setup_layout(self):
        """Setup the live dashboard layout"""
        self.app.layout = html.Div([
            html.H1("🚨 LIVE THREAT DETECTION DASHBOARD 🚨", 
                   style={'textAlign': 'center', 'color': '#e74c3c', 'fontSize': '28px'}),
            
            html.Div([
                html.H3("🔥 ACTIVE ANOMALIES DETECTED", style={'color': '#e74c3c'}),
                html.Div(id='live-status', style={'fontSize': '18px', 'fontWeight': 'bold'})
            ], style={'textAlign': 'center', 'backgroundColor': '#fff3cd', 'padding': '15px', 'margin': '10px'}),
            
            # Real-time metrics
            html.Div([
                html.Div([
                    html.H4("🖥️ CPU Usage", style={'color': '#2c3e50'}),
                    html.Div(id='cpu-metric', style={'fontSize': '24px', 'fontWeight': 'bold'})
                ], style={'width': '24%', 'display': 'inline-block', 'padding': '10px',
                         'backgroundColor': '#ffebee', 'margin': '5px', 'textAlign': 'center'}),
                
                html.Div([
                    html.H4("🌐 Network Traffic", style={'color': '#2c3e50'}),
                    html.Div(id='network-metric', style={'fontSize': '24px', 'fontWeight': 'bold'})
                ], style={'width': '24%', 'display': 'inline-block', 'padding': '10px',
                         'backgroundColor': '#e8f5e8', 'margin': '5px', 'textAlign': 'center'}),
                
                html.Div([
                    html.H4("🔐 Login Attempts", style={'color': '#2c3e50'}),
                    html.Div(id='login-metric', style={'fontSize': '24px', 'fontWeight': 'bold'})
                ], style={'width': '24%', 'display': 'inline-block', 'padding': '10px',
                         'backgroundColor': '#fff3e0', 'margin': '5px', 'textAlign': 'center'}),
                
                html.Div([
                    html.H4("⚠️ Anomaly Score", style={'color': '#2c3e50'}),
                    html.Div(id='anomaly-metric', style={'fontSize': '24px', 'fontWeight': 'bold'})
                ], style={'width': '24%', 'display': 'inline-block', 'padding': '10px',
                         'backgroundColor': '#f3e5f5', 'margin': '5px', 'textAlign': 'center'})
            ]),
            
            # Refresh button
            html.Div([
                html.Button('🔄 Refresh Data', id='refresh-button', n_clicks=0,
                           style={'fontSize': '16px', 'padding': '10px 20px', 'backgroundColor': '#007bff',
                                 'color': 'white', 'border': 'none', 'borderRadius': '5px'})
            ], style={'textAlign': 'center', 'margin': '20px'}),
            
            # Charts
            html.Div([
                dcc.Graph(id='live-timeline-graph'),
                dcc.Graph(id='live-anomaly-distribution')
            ]),
            
            # Automatic refresh interval
            dcc.Interval(
                id='interval-component',
                interval=10*1000,  # Update every 10 seconds
                n_intervals=0
            )
        ])
    
    def setup_callbacks(self):
        """Setup dashboard callbacks"""
        @self.app.callback(
            [Output('live-status', 'children'),
             Output('cpu-metric', 'children'),
             Output('network-metric', 'children'),
             Output('login-metric', 'children'),
             Output('anomaly-metric', 'children'),
             Output('live-timeline-graph', 'figure'),
             Output('live-anomaly-distribution', 'figure')],
            [Input('interval-component', 'n_intervals'),
             Input('refresh-button', 'n_clicks')]
        )
        def update_live_dashboard(n_intervals, n_clicks):
            # Load real anomaly data
            data, current_status = self.load_anomaly_data()
            
            # Get latest metrics
            if not data.empty:
                latest = data.iloc[-1]
                cpu_pct = latest['cpu_usage'] * 100
                network_val = latest['network_traffic']
                login_val = latest['failed_login_attempts']
                anomaly_val = latest['anomaly_score']
            else:
                cpu_pct = network_val = login_val = anomaly_val = 0
            
            # Status message
            total_anomalies = len(data[data['is_anomaly']]) if 'is_anomaly' in data.columns else 0
            status_msg = [
                html.P(f"🔴 {total_anomalies} ANOMALIES DETECTED", style={'color': '#e74c3c', 'fontSize': '20px'}),
                html.P(f"📊 Monitoring {len(data)} data points", style={'color': '#666'})
            ]
            
            # Format metrics with colors
            cpu_color = '#e74c3c' if cpu_pct > 80 else '#f39c12' if cpu_pct > 50 else '#27ae60'
            network_color = '#e74c3c' if network_val > 2 else '#f39c12' if network_val > 1 else '#27ae60'
            login_color = '#e74c3c' if login_val > 50 else '#f39c12' if login_val > 20 else '#27ae60'
            anomaly_color = '#e74c3c' if anomaly_val > 0.7 else '#f39c12' if anomaly_val > 0.3 else '#27ae60'
            
            cpu_display = html.Span(f"{cpu_pct:.1f}%", style={'color': cpu_color})
            network_display = html.Span(f"{network_val:.1f}x", style={'color': network_color})
            login_display = html.Span(f"{int(login_val)}", style={'color': login_color})
            anomaly_display = html.Span(f"{anomaly_val:.2f}", style={'color': anomaly_color})
            
            # Create timeline figure
            timeline_fig = go.Figure()
            
            if not data.empty:
                # CPU Usage line
                timeline_fig.add_trace(go.Scatter(
                    x=data['timestamp'],
                    y=data['cpu_usage'] * 100,
                    mode='lines+markers',
                    name='CPU Usage (%)',
                    line=dict(color='#e74c3c', width=3),
                    marker=dict(size=6)
                ))
                
                # Network Traffic line
                timeline_fig.add_trace(go.Scatter(
                    x=data['timestamp'],
                    y=data['network_traffic'] * 20,  # Scale for visibility
                    mode='lines+markers',
                    name='Network Traffic (scaled)',
                    line=dict(color='#3498db', width=2),
                    yaxis='y2'
                ))
                
                # Mark anomalies
                if 'is_anomaly' in data.columns:
                    anomaly_points = data[data['is_anomaly']]
                    if not anomaly_points.empty:
                        timeline_fig.add_trace(go.Scatter(
                            x=anomaly_points['timestamp'],
                            y=anomaly_points['cpu_usage'] * 100,
                            mode='markers',
                            name='🚨 Anomalies',
                            marker=dict(color='red', size=12, symbol='x'),
                            showlegend=True
                        ))
            
            timeline_fig.update_layout(
                title='🔥 Real-Time Threat Detection Timeline',
                xaxis_title='Time',
                yaxis_title='CPU Usage (%)',
                yaxis2=dict(title='Network Traffic', overlaying='y', side='right'),
                height=400,
                showlegend=True
            )
            
            # Create anomaly distribution
            dist_fig = go.Figure()
            
            if not data.empty and 'is_anomaly' in data.columns:
                anomaly_hours = data[data['is_anomaly']]['timestamp'].dt.hour
                if not anomaly_hours.empty:
                    dist_fig.add_trace(go.Histogram(
                        x=anomaly_hours,
                        nbinsx=24,
                        name='Anomalies by Hour',
                        marker_color='red',
                        opacity=0.7
                    ))
            
            dist_fig.update_layout(
                title='🕐 Anomaly Distribution by Hour',
                xaxis_title='Hour of Day',
                yaxis_title='Number of Anomalies',
                height=300
            )
            
            return (status_msg, cpu_display, network_display, login_display, 
                   anomaly_display, timeline_fig, dist_fig)
    
    def run(self, debug=False, port=8052):
        """Run the live dashboard"""
        print("🚀 Starting Live Anomaly Dashboard...")
        print(f"🌐 Access at: http://localhost:{port}")
        self.app.run_server(debug=debug, host='0.0.0.0', port=port)

if __name__ == "__main__":
    dashboard = LiveAnomalyDashboard()
    dashboard.run(debug=False, port=8052)
