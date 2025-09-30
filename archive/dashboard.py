#!/usr/bin/env python3
"""
Interactive Dashboard for Threat Detection
Real-time monitoring and visualization of cloud environment threats
"""

import dash
from dash import dcc, html, Input, Output, callback
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from simulation.cloud_simulator import CloudEnvironmentSimulator
from anomaly_detection.temporal_models import TemporalAnomalyDetector

class ThreatDetectionDashboard:
    def __init__(self):
        self.app = dash.Dash(__name__)
        self.setup_layout()
        self.setup_callbacks()
        
    def setup_layout(self):
        """Setup the dashboard layout"""
        self.app.layout = html.Div([
            html.H1("Cloud Environment Threat Detection Dashboard", 
                   style={'textAlign': 'center', 'color': '#2c3e50'}),
            
            html.Div([
                html.Div([
                    html.H3("Control Panel"),
                    html.Label("Simulation Days:"),
                    dcc.Slider(
                        id='days-slider',
                        min=1, max=30, value=7, step=1,
                        marks={i: str(i) for i in range(1, 31, 5)}
                    ),
                    html.Br(),
                    html.Label("Anomaly Sensitivity:"),
                    dcc.Slider(
                        id='sensitivity-slider',
                        min=0.05, max=0.3, value=0.15, step=0.01,
                        marks={0.05: '0.05', 0.15: '0.15', 0.3: '0.3'}
                    ),
                    html.Br(),
                    html.Button('Generate New Data', id='generate-button', 
                               style={'width': '100%', 'padding': '10px'})
                ], style={'width': '25%', 'display': 'inline-block', 'vertical-align': 'top',
                         'padding': '20px', 'backgroundColor': '#ecf0f1'}),
                
                html.Div([
                    dcc.Graph(id='timeline-graph')
                ], style={'width': '75%', 'display': 'inline-block'})
            ]),
            
            html.Div([
                html.Div([
                    dcc.Graph(id='anomaly-distribution')
                ], style={'width': '50%', 'display': 'inline-block'}),
                
                html.Div([
                    dcc.Graph(id='metrics-correlation')
                ], style={'width': '50%', 'display': 'inline-block'})
            ]),
            
            html.Div(id='summary-stats', style={'padding': '20px', 'backgroundColor': '#f8f9fa'})
        ])
    
    def setup_callbacks(self):
        """Setup dashboard callbacks"""
        @self.app.callback(
            [Output('timeline-graph', 'figure'),
             Output('anomaly-distribution', 'figure'),
             Output('metrics-correlation', 'figure'),
             Output('summary-stats', 'children')],
            [Input('generate-button', 'n_clicks'),
             Input('days-slider', 'value'),
             Input('sensitivity-slider', 'value')]
        )
        def update_dashboard(n_clicks, days, sensitivity):
            # Generate new data
            simulator = CloudEnvironmentSimulator()
            data = simulator.generate_attack_scenario(days=days)
            
            # Detect anomalies
            detector = TemporalAnomalyDetector(contamination=sensitivity)
            results = detector.fit_predict(data)
            anomalies = results[results['anomaly'] == -1]
            
            # Create timeline figure
            timeline_fig = self.create_timeline_figure(results, anomalies)
            
            # Create anomaly distribution figure
            dist_fig = self.create_distribution_figure(anomalies)
            
            # Create correlation figure
            corr_fig = self.create_correlation_figure(results)
            
            # Create summary stats
            summary_div = self.create_summary_stats(results, anomalies)
            
            return timeline_fig, dist_fig, corr_fig, summary_div
    
    def create_timeline_figure(self, data, anomalies):
        """Create timeline visualization"""
        fig = go.Figure()
        
        # Add normal data traces
        fig.add_trace(go.Scatter(
            x=data['timestamp'], y=data['cpu_usage'],
            mode='lines', name='CPU Usage',
            line=dict(color='blue', width=2)
        ))
        
        fig.add_trace(go.Scatter(
            x=data['timestamp'], y=data['network_traffic'],
            mode='lines', name='Network Traffic',
            line=dict(color='green', width=2)
        ))
        
        # Add anomaly markers
        if len(anomalies) > 0:
            fig.add_trace(go.Scatter(
                x=anomalies['timestamp'], y=anomalies['cpu_usage'],
                mode='markers', name='CPU Anomalies',
                marker=dict(color='red', size=8, symbol='x')
            ))
            
            fig.add_trace(go.Scatter(
                x=anomalies['timestamp'], y=anomalies['network_traffic'],
                mode='markers', name='Network Anomalies',
                marker=dict(color='orange', size=8, symbol='x')
            ))
        
        fig.update_layout(
            title='Cloud Environment Metrics Timeline',
            xaxis_title='Timestamp',
            yaxis_title='Normalized Value',
            hovermode='x unified'
        )
        
        return fig
    
    def create_distribution_figure(self, anomalies):
        """Create anomaly distribution visualization"""
        if len(anomalies) == 0:
            return go.Figure().add_annotation(
                text="No anomalies detected",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
        
        # Anomalies by hour
        anomalies['hour'] = pd.to_datetime(anomalies['timestamp']).dt.hour
        hourly_counts = anomalies['hour'].value_counts().sort_index()
        
        fig = px.bar(
            x=hourly_counts.index, y=hourly_counts.values,
            title='Anomalies by Hour of Day',
            labels={'x': 'Hour', 'y': 'Number of Anomalies'}
        )
        
        return fig
    
    def create_correlation_figure(self, data):
        """Create correlation heatmap"""
        numeric_cols = ['cpu_usage', 'network_traffic', 'login_attempts']
        if 'anomaly_score' in data.columns:
            numeric_cols.append('anomaly_score')
        
        corr_matrix = data[numeric_cols].corr()
        
        fig = px.imshow(
            corr_matrix,
            title='Feature Correlation Matrix',
            color_continuous_scale='RdBu',
            aspect='auto'
        )
        
        return fig
    
    def create_summary_stats(self, data, anomalies):
        """Create summary statistics display"""
        total_points = len(data)
        total_anomalies = len(anomalies)
        anomaly_rate = (total_anomalies / total_points) * 100 if total_points > 0 else 0
        
        return html.Div([
            html.H3("Detection Summary"),
            html.P(f"Total Data Points: {total_points}"),
            html.P(f"Anomalies Detected: {total_anomalies}"),
            html.P(f"Anomaly Rate: {anomaly_rate:.2f}%"),
            html.P(f"Analysis Period: {data['timestamp'].min()} to {data['timestamp'].max()}")
        ])
    
    def run(self, debug=False, port=8050):
        """Run the dashboard"""
        print(f"🚀 Starting Threat Detection Dashboard on http://localhost:{port}")
        self.app.run(debug=debug, port=port)

if __name__ == "__main__":
    dashboard = ThreatDetectionDashboard()
    dashboard.run(debug=True)
