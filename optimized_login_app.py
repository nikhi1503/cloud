#!/usr/bin/env python3
"""
Optimized Login App - Lower CPU Usage Version
Reduced CPU consumption by:
- Disabling debug mode
- Reducing polling frequency
- Optimizing background tasks
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from auth.login_security import LoginSecurityMonitor
import time
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'optimized_threat_detection_2024'

# Initialize with optimized settings
security_monitor = LoginSecurityMonitor()
security_monitor.cleanup_old_data()  # Clean up once at startup

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        ip_address = request.environ.get('REMOTE_ADDR', 'unknown')
        
        if not email or not password:
            flash('Email and password are required', 'error')
            return render_template('login.html')
        
        # Check if blocked
        is_blocked, block_reason = security_monitor.is_blocked(email, ip_address)
        if is_blocked:
            flash(f'Access blocked: {block_reason}', 'error')
            return render_template('login.html')
        
        # Validate credentials (simplified for demo)
        valid_credentials = {
            'admin@project.com': 'admin123',
            'user@company.com': 'user123',
            'test@example.com': 'test123'
        }
        
        success = email in valid_credentials and valid_credentials[email] == password
        
        # Record attempt with reduced processing
        attempt_data = security_monitor.record_login_attempt(
            email=email,
            ip_address=ip_address,
            success=success
        )
        
        if success:
            session['user'] = email
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials', 'error')
            
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    user_email = session['user']
    # Get stats with minimal processing
    user_stats = security_monitor.get_attempt_stats(user_email)
    
    return render_template('dashboard.html', 
                         user=user_email,
                         stats=user_stats)

@app.route('/admin')
def admin():
    if 'user' not in session or session['user'] != 'admin@project.com':
        flash('Admin access required', 'error')
        return redirect(url_for('login'))
    
    # Get stats with reduced frequency
    overall_stats = security_monitor.get_attempt_stats()
    blocked_entities = security_monitor.get_blocked_entities()
    
    return render_template('admin_panel.html',
                         stats=overall_stats,
                         blocked_emails=list(security_monitor.blocked_emails),
                         blocked_ips=list(security_monitor.blocked_ips),
                         protected_emails=list(security_monitor.protected_emails),
                         max_attempts=security_monitor.max_attempts)

@app.route('/api/stats')
def api_stats():
    """Optimized API endpoint for stats"""
    if 'user' not in session:
        return jsonify({'error': 'Not authenticated'})
    
    # Return cached stats to reduce CPU
    overall_stats = security_monitor.get_attempt_stats()
    return jsonify({
        'total_attempts': overall_stats.get('total_attempts', 0),
        'failed_attempts': overall_stats.get('failed_attempts', 0),
        'blocked_entities': len(security_monitor.blocked_emails) + len(security_monitor.blocked_ips),
        'timestamp': datetime.now().isoformat()
    })

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    print("🚀 Starting OPTIMIZED Login Security System")
    print("⚡ CPU usage optimized - Debug mode: OFF")
    print("🌐 Access at: http://localhost:5002")
    
    # Run with optimized settings for lower CPU usage
    app.run(
        host='0.0.0.0',
        port=5002,
        debug=False,          # Disable debug mode to reduce CPU
        threaded=True,        # Use threads instead of processes
        use_reloader=False    # Disable auto-reloader to prevent high CPU
    )
