#!/usr/bin/env python3
"""
Enhanced Login Page with DDoS Attack Detection
Web interface for secure login with threat monitoring
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
import os
import sys
from datetime import datetime
import hashlib
import json

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import our security monitor
from auth.login_security import LoginSecurityMonitor

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'  # Change this in production

# Initialize security monitor
security_monitor = LoginSecurityMonitor()

# Demo user credentials (in production, use proper database)
# Note: Admin credentials are now loaded from .env file via security_monitor
DEMO_USERS = {
    'user@project.com': 'user123',
    'test@project.com': 'test123',
    'demo@company.com': 'demo123'
}

@app.route('/')
def index():
    """Main page redirect to login"""
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Enhanced login page with security monitoring"""
    if request.method == 'GET':
        # Show login form
        return render_template('login.html')
    
    # Handle POST request (login attempt)
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')
    ip_address = request.remote_addr
    
    # Check if email or IP is blocked (admins are never blocked)
    is_blocked, block_reason = security_monitor.is_blocked(email, ip_address)
    
    # ENHANCED: Force geographic check for ALL users before ANY login attempt
    # First check if this is a valid user email (either admin or demo user)
    is_valid_user = (email.lower() in security_monitor.protected_emails or 
                     email in DEMO_USERS)
    
    if is_valid_user:
        # For valid users, check geographic location (admins are exempt)
        if email.lower() not in security_monitor.protected_emails:
            print(f"🌍 MANDATORY geographic check for user: {email} from IP: {ip_address}")
            geographic_blocked = security_monitor.check_geographic_anomaly(email, ip_address)
            if geographic_blocked:
                print(f"🚨 BLOCKING login from foreign location for user: {email}")
                flash('Access denied: Login from unauthorized location', 'error')
                return render_template('login.html', 
                                     show_anomaly_popup=True,
                                     anomaly_message="🌍 LOGIN BLOCKED: Access from unauthorized location",
                                     location_anomaly=True,
                                     time_anomaly=False), 403
            else:
                print(f"✅ Geographic check passed for user: {email}")
        else:
            print(f"🛡️ Admin user bypassing geographic check: {email}")
    
    if is_blocked:
        flash(f'Access denied: {block_reason}', 'error')
        return render_template('login.html'), 403
    
    # Validate credentials - check admin accounts first, then demo users
    login_success = False
    is_admin_login = False
    
    # Check if this is an admin account with configured password
    admin_valid, admin_message = security_monitor.validate_admin_credentials(email, password)
    if admin_valid:
        login_success = True
        is_admin_login = True
        print(f"✅ Admin login successful: {email}")
    else:
        # Check demo users
        if email in DEMO_USERS and DEMO_USERS[email] == password:
            login_success = True
            print(f"✅ Demo user login successful: {email}")
        else:
            print(f"❌ Login failed for {email}: {admin_message if not admin_valid else 'Invalid demo user credentials'}")
    
    # Record the login attempt
    attempt_data = security_monitor.record_login_attempt(
        email=email,
        ip_address=ip_address,
        success=login_success
    )

    # Check for location and time anomalies
    location_anomaly = False
    time_anomaly = False
    anomaly_message = ""
    current_time = datetime.now().strftime('%I:%M %p IST')
    current_date = datetime.now().strftime('%B %d, %Y')
    
    if attempt_data['blocked']:
        block_reason = attempt_data.get('block_reason', 'Security violation')
        
        if 'Geographic anomaly' in block_reason:
            location_anomaly = True
            anomaly_message = f"🌍 LOGIN BLOCKED: Unexpected Location Detected"
        elif 'Time anomaly' in block_reason:
            time_anomaly = True
            anomaly_message = f"⏰ LOGIN BLOCKED: Access Outside Business Hours"
        elif 'All IPs are blocked' in str(attempt_data.get('reason', '')):
            anomaly_message = f"🚫 LOGIN BLOCKED: All non-admin IPs are blocked by security policy"
        else:
            # Check if both anomalies might be present
            location_anomaly = 'Geographic' in block_reason or 'location' in block_reason.lower()
            time_anomaly = 'Time' in block_reason or 'time' in block_reason.lower()
            if location_anomaly and time_anomaly:
                anomaly_message = f"🌍⏰ LOGIN BLOCKED: Different Location & Time Violation"
            else:
                anomaly_message = f"🚫 LOGIN BLOCKED: Security Policy Violation"
        
        if attempt_data.get('protected_account'):
            flash('Admin account protection enabled - login recorded but not blocked', 'warning')
        else:
            flash(f'Access denied for security: {block_reason}', 'error')
            # Pass anomaly info to template for popup
            return render_template('login.html', 
                                 show_anomaly_popup=True,
                                 anomaly_message=anomaly_message,
                                 location_anomaly=location_anomaly,
                                 time_anomaly=time_anomaly,
                                 current_time=current_time,
                                 current_date=current_date,
                                 user_ip=ip_address), 403

    if login_success:
        session['user_email'] = email
        session['login_time'] = datetime.now().isoformat()
        session['is_admin'] = is_admin_login or email.lower() in security_monitor.protected_emails
        session['admin_type'] = 'Admin' if is_admin_login else 'Demo User'
        
        if is_admin_login:
            flash(f'Admin login successful! Welcome {email}', 'success')
        else:
            flash('Login successful!', 'success')
        return redirect(url_for('dashboard'))
    else:
        if attempt_data.get('protected_account'):
            flash('Invalid password for admin account - login attempt recorded', 'warning')
        else:
            flash('Invalid email or password', 'error')
        return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    """User dashboard (after successful login)"""
    if 'user_email' not in session:
        return redirect(url_for('login'))
    
    user_email = session['user_email']
    ip_address = request.remote_addr
    
    # ENHANCED: Check geographic location on every dashboard access for non-admin users
    if user_email.lower() not in security_monitor.protected_emails:
        print(f"🌍 Dashboard access check for non-admin user: {user_email} from {ip_address}")
        geographic_blocked = security_monitor.check_geographic_anomaly(user_email, ip_address)
        if geographic_blocked:
            session.clear()  # Clear session to force re-login
            flash('Session terminated: Unauthorized location detected', 'error')
            return redirect(url_for('login'))
    
    login_time = session.get('login_time', 'Unknown')
    
    # Get user's login statistics
    user_stats = security_monitor.get_attempt_stats(user_email)
    
    return render_template('dashboard.html', 
                         user_email=user_email,
                         login_time=login_time,
                         user_stats=user_stats)

@app.route('/security-status')
def security_status():
    """Security monitoring status page"""
    overall_stats = security_monitor.get_attempt_stats()
    
    return render_template('security_status.html', stats=overall_stats)

@app.route('/api/security-stats')
def api_security_stats():
    """API endpoint for security statistics"""
    stats = security_monitor.get_attempt_stats()
    return jsonify(stats)

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

@app.route('/simulate-attack')
def simulate_attack():
    """Simulate DDoS attack for demonstration (remove in production)"""
    target_email = request.args.get('email', 'demo@attack.com')
    
    # Simulate multiple failed attempts
    for i in range(6):
        security_monitor.record_login_attempt(
            email=target_email,
            ip_address=request.remote_addr,
            success=False
        )
    
    flash(f'DDoS attack simulation completed on {target_email}', 'warning')
    return redirect(url_for('security_status'))

@app.route('/admin')
def admin_panel():
    """Admin panel for security management"""
    if 'user_email' not in session:
        return redirect(url_for('login'))
    
    # Check if user is admin
    if not session.get('is_admin', False):
        flash('Access denied: Admin privileges required', 'error')
        return redirect(url_for('dashboard'))
    
    # Force reload configuration to get latest changes
    security_monitor.load_config()
    
    # Get comprehensive statistics
    overall_stats = security_monitor.get_attempt_stats()
    
    # Get recent incidents
    try:
        if os.path.exists('security_incidents.json'):
            with open('security_incidents.json', 'r') as f:
                incidents = json.load(f)
                recent_incidents = incidents[-10:]  # Last 10 incidents
        else:
            recent_incidents = []
    except:
        recent_incidents = []
    
    return render_template('admin_panel.html', 
                         stats=overall_stats,
                         incidents=recent_incidents,
                         protected_emails=list(security_monitor.protected_emails),
                         blocked_emails=list(security_monitor.blocked_emails),
                         blocked_ips=list(security_monitor.blocked_ips),
                         max_attempts=security_monitor.max_attempts)  # Add current threshold

@app.route('/admin/config')
def admin_config():
    """Show admin configuration from .env file"""
    if 'user_email' not in session:
        return redirect(url_for('login'))
    
    # Check if user is admin
    if not session.get('is_admin', False):
        flash('Access denied: Admin privileges required', 'error')
        return redirect(url_for('dashboard'))
    
    # Force reload configuration to get latest changes
    security_monitor.load_config()
    
    # Get admin account information
    admin_accounts = security_monitor.get_admin_accounts_info()
    
    config_info = {
        'protected_emails': list(security_monitor.protected_emails),
        'protected_ip_ranges': security_monitor.protected_ip_ranges,
        'admin_accounts': admin_accounts,
        'total_admin_accounts': len(security_monitor.protected_emails),
        'total_configured_passwords': len(security_monitor.admin_passwords),
        'business_hours': f"{security_monitor.business_hours[0]}:00 - {security_monitor.business_hours[1]}:00",
        'timezone': security_monitor.timezone
    }
    
    return render_template('admin_config.html', config=config_info)

@app.route('/admin/cleanup', methods=['POST'])
def admin_cleanup():
    """Admin function to clean up old data"""
    if 'user_email' not in session or not session.get('is_admin', False):
        return jsonify({'error': 'Unauthorized'}), 403
    
    action = request.form.get('action')
    
    if action == 'cleanup_old':
        security_monitor.cleanup_old_data()
        flash('Old data cleaned up successfully', 'success')
    elif action == 'clear_all':
        security_monitor.clear_all_history()
        flash('All login history cleared', 'success')
    elif action == 'unblock_protected':
        count = security_monitor.unblock_all_protected_accounts()
        flash(f'Unblocked {count} protected accounts', 'success')
    elif action == 'unblock_email':
        email = request.form.get('email')
        if email and security_monitor.unblock_email(email):
            flash(f'Email {email} has been unblocked', 'success')
        else:
            flash(f'Failed to unblock email {email}', 'error')
    elif action == 'unblock_ip':
        ip = request.form.get('ip')
        if ip and security_monitor.unblock_ip(ip):
            flash(f'IP {ip} has been unblocked', 'success')
        else:
            flash(f'Failed to unblock IP {ip}', 'error')
    elif action == 'update_max_attempts':  # New: Update login attempts threshold
        new_max = request.form.get('max_attempts')
        if new_max:
            success, message = security_monitor.update_max_attempts(new_max)
            if success:
                flash(message, 'success')
            else:
                flash(message, 'error')
        else:
            flash('Invalid max attempts value', 'error')
    elif action == 'unblock_all_emails':
        count = len(security_monitor.blocked_emails)
        security_monitor.blocked_emails.clear()
        security_monitor.save_attempts_data()
        flash(f'Unblocked all {count} emails', 'success')
    elif action == 'unblock_all_ips':
        count = len(security_monitor.blocked_ips)
        security_monitor.blocked_ips.clear()
        security_monitor.save_attempts_data()
        flash(f'Unblocked all {count} IPs', 'success')
    elif action == 'unblock_all_entities':
        count = security_monitor.unblock_all_entities()
        flash(f'Unblocked all {count} entities (emails and IPs)', 'success')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/add_account', methods=['POST'])
def add_admin_account():
    """Add a new admin account"""
    if 'user_email' not in session or not session.get('is_admin', False):
        return jsonify({'error': 'Unauthorized'}), 403
    
    email = request.form.get('email')
    password = request.form.get('password')
    ip_ranges = request.form.get('ip_ranges', '')
    
    if not email or not password:
        flash('Email and password are required', 'error')
        return redirect(url_for('admin_config'))
    
    success, message = security_monitor.add_admin_account(email, password, ip_ranges)
    flash(message, 'success' if success else 'error')
    return redirect(url_for('admin_config'))

@app.route('/admin/remove_account', methods=['POST'])
def remove_admin_account():
    """Remove an admin account"""
    if 'user_email' not in session or not session.get('is_admin', False):
        return jsonify({'error': 'Unauthorized'}), 403
    
    email = request.form.get('email')
    if not email:
        flash('Email is required', 'error')
        return redirect(url_for('admin_config'))
    
    success, message = security_monitor.remove_admin_account(email)
    flash(message, 'success' if success else 'error')
    return redirect(url_for('admin_config'))

@app.route('/admin/change_password', methods=['POST'])
def change_admin_password():
    """Change password for an admin account"""
    if 'user_email' not in session or not session.get('is_admin', False):
        return jsonify({'error': 'Unauthorized'}), 403
    
    email = request.form.get('email')
    new_password = request.form.get('new_password')
    
    if not email or not new_password:
        flash('Email and new password are required', 'error')
        return redirect(url_for('admin_config'))
    
    success, message = security_monitor.change_admin_password(email, new_password)
    flash(message, 'success' if success else 'error')
    return redirect(url_for('admin_config'))

@app.route('/admin/update_ip_ranges', methods=['POST'])
def update_admin_ip_ranges():
    """Update IP ranges for an admin account"""
    if 'user_email' not in session or not session.get('is_admin', False):
        return jsonify({'error': 'Unauthorized'}), 403
    
    email = request.form.get('email')
    ip_ranges = request.form.get('ip_ranges', '')
    
    if not email:
        flash('Email is required', 'error')
        return redirect(url_for('admin_config'))
    
    success, message = security_monitor.update_admin_ip_ranges(email, ip_ranges)
    flash(message, 'success' if success else 'error')
    return redirect(url_for('admin_config'))

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    print("🚀 Starting Enhanced Login Security System")
    print("🔒 DDoS attack detection enabled")
    print("�️ Phone number attack detection enabled")
    print("☁️ GCP Alert Policy integration enabled")
    print("�📧 Email alerts configured")
    print("🌐 Access at: http://localhost:5002")
    
    app.run(debug=True, host='0.0.0.0', port=5002)
