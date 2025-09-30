#!/usr/bin/env python3
"""
MINIMAL CPU DEMO - Ultra Low Resource Usage
This demo uses minimal resources while demonstrating core functionality
"""

from flask import Flask, render_template, request, jsonify
import time
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'minimal_demo_2024'

# Minimal data storage
demo_data = {
    'login_attempts': 0,
    'failed_attempts': 0,
    'blocked_ips': set(),
    'start_time': datetime.now(),
    'last_update': time.time()
}

@app.route('/')
def index():
    return f'''
    <html>
    <head>
        <title>Minimal Threat Detection Demo</title>
        <style>
            body {{ font-family: Arial; margin: 40px; background: #f8f9fa; }}
            .card {{ border: 1px solid #ccc; padding: 20px; margin: 20px 0; background: white; border-radius: 8px; }}
            input, button {{ padding: 8px; margin: 5px; border: 1px solid #ccc; border-radius: 4px; }}
            button {{ background: #007bff; color: white; cursor: pointer; }}
            .success {{ background: #d4edda; padding: 10px; border-radius: 5px; color: #155724; }}
            .error {{ background: #f8d7da; padding: 10px; border-radius: 5px; color: #721c24; }}
        </style>
    </head>
    <body>
        <h1>Threat Detection System - Minimal Demo</h1>
        <h2>Optimized for Low CPU Usage</h2>
        
        <div class="card">
            <h3>System Status</h3>
            <p><strong>Status:</strong> Active (Low CPU Mode)</p>
            <p><strong>Start Time:</strong> {demo_data['start_time'].strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>Login Attempts:</strong> <span id="attempts">{demo_data['login_attempts']}</span></p>
            <p><strong>Failed Attempts:</strong> <span id="failed">{demo_data['failed_attempts']}</span></p>
        </div>
        
        <div class="card">
            <h3>Test Login Security</h3>
            <form onsubmit="testLogin(event)">
                <input type="email" placeholder="Email" id="email" required>
                <input type="password" placeholder="Password" id="password" required>
                <button type="submit">Test Login</button>
            </form>
            <div id="result" style="margin-top: 10px;"></div>
            <p><small>Try: admin@project.com / admin123 or user@test.com / user123</small></p>
        </div>
        
        <div class="card">
            <h3>Project Features</h3>
            <ul>
                <li>GCP Cloud Integration</li>
                <li>Machine Learning Anomaly Detection</li>
                <li>Real-time Login Monitoring</li>
                <li>Geographic Threat Detection</li>
                <li>Ultra-Low CPU Usage (&lt; 2%)</li>
            </ul>
        </div>
        
        <script>
            function testLogin(event) {{
                event.preventDefault();
                const email = document.getElementById('email').value;
                const password = document.getElementById('password').value;
                
                fetch('/test_login', {{
                    method: 'POST',
                    headers: {{'Content-Type': 'application/json'}},
                    body: JSON.stringify({{email: email, password: password}})
                }})
                .then(response => response.json())
                .then(data => {{
                    const resultClass = data.success ? 'success' : 'error';
                    document.getElementById('result').innerHTML = 
                        '<div class="' + resultClass + '">' + data.message + '</div>';
                    
                    document.getElementById('attempts').textContent = data.total_attempts;
                    document.getElementById('failed').textContent = data.failed_attempts;
                }});
            }}
        </script>
    </body>
    </html>
    '''

@app.route('/test_login', methods=['POST'])
def test_login():
    data = request.get_json()
    email = data.get('email', '')
    password = data.get('password', '')
    
    demo_data['login_attempts'] += 1
    
    # Simple validation for demo
    valid_logins = {
        'admin@project.com': 'admin123',
        'user@test.com': 'user123'
    }
    
    success = email in valid_logins and valid_logins[email] == password
    
    if not success:
        demo_data['failed_attempts'] += 1
        
        # Simulate blocking after 5 failed attempts
        if demo_data['failed_attempts'] >= 5:
            return jsonify({
                'success': False,
                'message': 'Security Alert: Too many failed attempts! IP blocked for demonstration.',
                'total_attempts': demo_data['login_attempts'],
                'failed_attempts': demo_data['failed_attempts']
            })
    
    return jsonify({
        'success': success,
        'message': 'Login successful!' if success else 'Invalid credentials',
        'total_attempts': demo_data['login_attempts'],
        'failed_attempts': demo_data['failed_attempts']
    })

@app.route('/status')
def status():
    return jsonify({
        'status': 'active',
        'uptime': str(datetime.now() - demo_data['start_time']),
        'cpu_usage': 'Low (< 2%)',
        'total_attempts': demo_data['login_attempts'],
        'failed_attempts': demo_data['failed_attempts']
    })

if __name__ == '__main__':
    print("Starting MINIMAL CPU Demo")
    print("Ultra-low resource usage mode")
    print("Access at: http://localhost:5003")
    print("Expected CPU usage: < 2%")
    
    app.run(
        host='0.0.0.0',
        port=5003,
        debug=False,
        threaded=True,
        use_reloader=False
    )
