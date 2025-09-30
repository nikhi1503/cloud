#!/usr/bin/env python3
"""
Enhanced Login Security System with DDoS Attack Detection
Monitors login attempts and triggers alerts for potential attacks
"""

import json
import os
from datetime import datetime, timedelta
from collections import defaultdict
import hashlib
import time
import sys
import requests
import socket
from dotenv import load_dotenv
import tkinter as tk
from tkinter import messagebox
import threading
import pytz

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
load_dotenv()

try:
    from email_notifications import ThreatAlertEmailer
    EMAIL_AVAILABLE = True
except ImportError:
    EMAIL_AVAILABLE = False
    print("⚠️ Email notifications not available")

# Import local email notifier as fallback
try:
    from local_email_notifier import LocalEmailNotifier
    LOCAL_EMAIL_AVAILABLE = True
except ImportError:
    LOCAL_EMAIL_AVAILABLE = False
    print("⚠️ Local email notifier not available")

try:
    from auth.gcp_alert_manager import GCPAlertManager
    GCP_AVAILABLE = True
except ImportError:
    GCP_AVAILABLE = False
    print("⚠️ GCP Alert Manager not available")

try:
    from admin_ip_manager import AdminIPManager
    ADMIN_IP_MANAGER_AVAILABLE = True
except ImportError:
    ADMIN_IP_MANAGER_AVAILABLE = False
    print("⚠️ Admin IP Manager not available")

class LoginSecurityMonitor:
    def __init__(self, data_file='auth_attempts.json'):
        """Initialize login security monitoring with environment configuration"""
        self.data_file = data_file
        
        # Load configuration from environment variables
        self.max_attempts = int(os.getenv('MAX_LOGIN_ATTEMPTS', '5'))
        self.time_window = int(os.getenv('TIME_WINDOW_MINUTES', '5')) * 60  # Convert to seconds
        self.blocked_ips = set()
        self.blocked_emails = set()
        
        # Enhanced alert thresholds from .env
        self.warning_threshold = int(os.getenv('PROGRESSIVE_WARNING_THRESHOLD', '3'))
        self.critical_threshold = int(os.getenv('PROGRESSIVE_CRITICAL_THRESHOLD', '4'))
        
        # Geographic tracking with default location from .env
        self.user_locations = {}  # Track normal locations for users
        self.location_cache = {}  # Cache IP location lookups
        self.default_location = {
            'country': os.getenv('DEFAULT_COUNTRY', 'India'),
            'city': os.getenv('DEFAULT_CITY', 'Bangalore'),
            'region': os.getenv('DEFAULT_REGION', 'Karnataka')
        }
        
        # Load admin configuration from .env file FIRST
        admin_emails_str = os.getenv('ADMIN_EMAILS', 'admin@project.com,administrator@company.com')
        protected_accounts_str = os.getenv('PROTECTED_ACCOUNTS', 'admin@system.local,test@admin.com')
        admin_ips_str = os.getenv('ADMIN_IPS', '127.0.0.1,192.168.1.0/24')
        
        # Protected admin accounts (never block these)
        self.protected_emails = set()
        
        # Add emails from ADMIN_EMAILS
        if admin_emails_str:
            admin_emails = [email.strip().lower() for email in admin_emails_str.split(',') if email.strip()]
            self.protected_emails.update(admin_emails)
        
        # Add emails from PROTECTED_ACCOUNTS  
        if protected_accounts_str:
            protected_accounts = [email.strip().lower() for email in protected_accounts_str.split(',') if email.strip()]
            self.protected_emails.update(protected_accounts)
        
        # Protected admin IP ranges
        self.protected_ip_ranges = []
        if admin_ips_str:
            self.protected_ip_ranges = [ip.strip() for ip in admin_ips_str.split(',') if ip.strip()]
        
        # Load admin passwords from .env file
        admin_passwords_str = os.getenv('ADMIN_PASSWORDS', '')
        self.admin_passwords = {}
        
        if admin_passwords_str:
            for entry in admin_passwords_str.split(','):
                if ':' in entry:
                    email, password = entry.strip().split(':', 1)
                    self.admin_passwords[email.strip().lower()] = password.strip()
        
        # Set default passwords for admin emails if not specified
        for email in self.protected_emails:
            if email not in self.admin_passwords:
                self.admin_passwords[email] = 'admin123'  # Default password
        
        # Time-based tracking with configurable business hours from .env
        self.user_login_times = {}  # Track normal login times for users
        business_start = int(os.getenv('BUSINESS_HOURS_START', '9'))
        business_end = int(os.getenv('BUSINESS_HOURS_END', '17'))
        self.business_hours = (business_start, business_end)
        self.business_days = [0, 1, 2, 3, 4]  # Monday to Friday
        self.timezone = os.getenv('BUSINESS_TIMEZONE', 'Asia/Kolkata')
        
        print(f"📋 Login Security Configuration:")
        print(f"   Max attempts: {self.max_attempts}")
        print(f"   Time window: {self.time_window//60} minutes")
        print(f"   Warning threshold: {self.warning_threshold}")
        print(f"   Critical threshold: {self.critical_threshold}")
        print(f"   Business hours: {business_start}:00 - {business_end}:00")
        print(f"   Default location: {self.default_location['city']}, {self.default_location['country']}")
        print(f"   Timezone: {self.timezone}")
        print(f"   Protected emails: {len(self.protected_emails)} accounts")
        print(f"   Protected IP ranges: {len(self.protected_ip_ranges)} ranges")
        print(f"   Admin passwords configured: {len(self.admin_passwords)} accounts")
        
        # Initialize Admin IP Manager
        self.admin_ip_manager = None
        if ADMIN_IP_MANAGER_AVAILABLE:
            try:
                self.admin_ip_manager = AdminIPManager()
                print("✅ Admin IP Manager initialized")
            except Exception as e:
                print(f"⚠️ Admin IP Manager initialization failed: {e}")
        
        # Email alert system
        self.emailer = None
        self.local_emailer = None
        
        if EMAIL_AVAILABLE:
            try:
                self.emailer = ThreatAlertEmailer()
                print("✅ SMTP email system initialized")
            except Exception as e:
                print(f"⚠️ SMTP email system initialization failed: {e}")
                
        # Fallback to local email notifier if SMTP fails
        if not self.emailer and LOCAL_EMAIL_AVAILABLE:
            try:
                self.local_emailer = LocalEmailNotifier()
                print("✅ Local email notifier initialized as fallback")
            except Exception as e:
                print(f"⚠️ Local email notifier initialization failed: {e}")
        
        if not self.emailer and not self.local_emailer:
            print("❌ No email notification system available")
        
        # GCP Alert Manager
        self.gcp_manager = None
        if GCP_AVAILABLE:
            try:
                credentials_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'gcp-credentials.json')
                self.gcp_manager = GCPAlertManager(credentials_path=credentials_path)
            except Exception as e:
                print(f"⚠️ GCP Alert Manager initialization failed: {e}")
        
        # Load existing data
        self.load_attempts_data()
        
        # Clean old data on startup
        self.cleanup_old_data()
        
        # Real-time popup configuration
        self.demo_mode = False  # Use real-time mode for VPN detection
        self.show_popup_alerts = True
        self.real_time_location_check = False
        self.allowed_countries = ["India"]
        
        # System location cache
        self.system_location = None
        self.location_detection_enabled = False
    
    def is_protected_ip(self, ip_address):
        """Check if IP address is in protected admin ranges"""
        import ipaddress
        
        try:
            # Convert IP to ipaddress object
            ip = ipaddress.ip_address(ip_address)
            
            # Check against each protected range
            for ip_range in self.protected_ip_ranges:
                try:
                    # Handle CIDR notation (e.g., 192.168.1.0/24)
                    if '/' in ip_range:
                        network = ipaddress.ip_network(ip_range, strict=False)
                        if ip in network:
                            return True
                    # Handle single IP
                    else:
                        if ip == ipaddress.ip_address(ip_range):
                            return True
                except ValueError:
                    continue
            
            return False
            
        except ValueError:
            # Invalid IP address format
            return False
    
    def validate_admin_credentials(self, email, password):
        """Validate admin email and password from .env configuration"""
        try:
            email_lower = email.strip().lower()
            
            # Check if this is a protected admin account
            if email_lower not in self.protected_emails:
                return False, "Not an admin account"
            
            # Check if password is configured for this admin
            if email_lower not in self.admin_passwords:
                return False, "Admin password not configured"
            
            # Validate password
            configured_password = self.admin_passwords[email_lower]
            if password == configured_password:
                return True, "Admin credentials valid"
            else:
                return False, "Invalid admin password"
                
        except Exception as e:
            print(f"❌ Error validating admin credentials: {e}")
            return False, f"Validation error: {e}"
    
    def get_admin_accounts_info(self):
        """Get information about configured admin accounts"""
        admin_info = []
        
        for email in self.protected_emails:
            info = {
                'email': email,
                'has_password': email in self.admin_passwords,
                'password_configured': '✅' if email in self.admin_passwords else '❌'
            }
            admin_info.append(info)
        
        return admin_info
    
    def load_attempts_data(self):
        """Load login attempts from file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.login_attempts = data.get('attempts', {})
                    self.blocked_ips = set(data.get('blocked_ips', []))
                    self.blocked_emails = set(data.get('blocked_emails', []))
                    # Load configurable max_attempts if saved
                    self.max_attempts = data.get('max_attempts', 5)
            except Exception as e:
                print(f"Error loading attempts data: {e}")
                self.login_attempts = {}
        else:
            self.login_attempts = {}
    
    def save_attempts_data(self):
        """Save login attempts to file"""
        try:
            data = {
                'attempts': self.login_attempts,
                'blocked_ips': list(self.blocked_ips),
                'blocked_emails': list(self.blocked_emails),
                'max_attempts': self.max_attempts,  # Save configurable threshold
                'last_updated': datetime.now().isoformat()
            }
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving attempts data: {e}")
    
    def get_client_ip(self, request=None):
        """Get client IP address (simulate for demo)"""
        # In a real web application, this would extract IP from request
        # For demo purposes, we'll simulate different IPs
        import random
        demo_ips = ['192.168.1.100', '10.0.0.50', '172.16.0.25', '203.0.113.1']
        return random.choice(demo_ips)
    
    def record_login_attempt(self, email, ip_address=None, success=False, password_attempt=None):
        """Record a login attempt and check for DDoS patterns"""
        if ip_address is None:
            ip_address = self.get_client_ip()
        
        timestamp = datetime.now().isoformat()
        attempt_id = hashlib.md5(f"{email}{ip_address}{timestamp}".encode()).hexdigest()[:8]
        
        # Check if this is a protected admin account or IP
        is_protected_email = email.lower() in self.protected_emails
        is_protected_ip = self.is_protected_ip(ip_address)
        is_protected = is_protected_email or is_protected_ip
        
        # Log protection status
        if is_protected_email:
            print(f"🛡️ Protected admin email detected: {email}")
        if is_protected_ip:
            print(f"🛡️ Protected admin IP detected: {ip_address}")
        
        # Block all IPs except protected/admin IPs and local IPs
        if not is_protected:
            # Allow local/localhost IPs but still check for geographic anomalies
            if (ip_address.startswith('127.') or 
                ip_address.startswith('192.168.') or 
                ip_address.startswith('10.') or 
                ip_address.startswith('172.') or
                ip_address == 'localhost'):
                # For local IPs, skip IP blocking but still do anomaly checks below
                print(f"🏠 Local IP detected: {ip_address} - allowing but checking for anomalies")
            else:
                # For external IPs (VPN), let geographic anomaly detection handle it
                print(f"🌐 External IP detected: {ip_address} - checking geographic anomaly")
                # Don't block here, let geographic anomaly detection handle it
        
        # Initialize tracking structures
        if email not in self.login_attempts:
            self.login_attempts[email] = []
        
        # Record the attempt
        attempt_data = {
            'attempt_id': attempt_id,
            'timestamp': timestamp,
            'ip_address': ip_address,
            'success': success,
            'blocked': False,
            'protected_account': is_protected
        }
        
        self.login_attempts[email].append(attempt_data)
        
        # Clean old attempts (outside time window)
        self.cleanup_old_attempts(email)
        
        # Enhanced monitoring checks
        current_attempt_count = len(self.login_attempts[email])
        
        # Check for progressive alerts (only for non-protected accounts)
        if not is_protected and not success:
            self.check_progressive_alerts(email, ip_address, current_attempt_count)
        
        # Check geographic anomalies (blocks if suspicious location)
        geographic_blocked = False
        if not is_protected:  # Don't block protected accounts for location
            geographic_blocked = self.check_geographic_anomaly(email, ip_address)
            if geographic_blocked:
                attempt_data['blocked'] = True
                attempt_data['block_reason'] = 'Geographic anomaly'
        
        # Check time-based anomalies (blocks if off-hours)
        time_blocked = False
        if not is_protected and not geographic_blocked:  # Only check if not already blocked
            time_blocked = self.check_time_anomaly(email, timestamp)
            if time_blocked:
                attempt_data['blocked'] = True
                attempt_data['block_reason'] = 'Time anomaly'
        
        # Unified popup for both anomalies
        if not is_protected and geographic_blocked and time_blocked:
            self.show_combined_anomaly_popup(email, ip_address)
        
        # Check for successful login after previous attacks
        if success and current_attempt_count > 0:
            self.alert_successful_login_after_attempts(email, ip_address, current_attempt_count)
        
        # Only check for DDoS if not a protected account and not already blocked
        attack_detected = False
        if not is_protected and not geographic_blocked and not time_blocked:
            attack_detected = self.check_ddos_pattern(email, ip_address)
        
        if attack_detected:
            attempt_data['blocked'] = True
            attempt_data['block_reason'] = 'DDoS attack'
            self.handle_ddos_attack(email, ip_address)
        elif is_protected and not success:
            print(f"🛡️ Protected admin account login attempt: {email}")
        
        # Save updated data
        self.save_attempts_data()
        
        return {'blocked': False, 'reason': None}
    
    def cleanup_old_attempts(self, email):
        """Remove attempts outside the time window"""
        current_time = datetime.now()
        cutoff_time = current_time - timedelta(seconds=self.time_window)
        
        self.login_attempts[email] = [
            attempt for attempt in self.login_attempts[email]
            if datetime.fromisoformat(attempt['timestamp']) > cutoff_time
        ]
    
    def check_ddos_pattern(self, email, ip_address):
        """Check if login attempts indicate a DDoS attack"""
        if email not in self.login_attempts:
            return False
        
        recent_attempts = self.login_attempts[email]
        
        # Check attempts within time window
        current_time = datetime.now()
        cutoff_time = current_time - timedelta(seconds=self.time_window)
        
        recent_count = len([
            attempt for attempt in recent_attempts
            if datetime.fromisoformat(attempt['timestamp']) > cutoff_time
        ])
        
        # DDoS detected if more than max_attempts in time window
        return recent_count >= self.max_attempts
    
    def handle_ddos_attack(self, email, ip_address):
        """Handle detected DDoS attack with event-driven popup"""
        attempt_count = len(self.login_attempts.get(email, []))
        
        print(f"🚨 DDoS ATTACK DETECTED!")
        print(f"   Email: {email}")
        print(f"   IP: {ip_address}")
        print(f"   Attempts: {attempt_count}")
        print(f"   Threshold: {self.max_attempts} attempts")
        
        # Check if this is a protected admin account
        if email.lower() in self.protected_emails:
            print(f"🛡️ Protected account - NOT blocking: {email}")
            self.log_security_incident(email, ip_address, blocked=False)
            return
        
        # Check if this is a protected admin IP
        if self.admin_ip_manager and self.admin_ip_manager.is_ip_whitelisted(ip_address):
            print(f"🛡️ Protected admin IP - NOT blocking: {ip_address}")
            if email.lower() not in self.protected_emails:
                self.blocked_emails.add(email)
            self.log_security_incident(email, ip_address, blocked=False)
            return
        
        # Show popup only when account is actually being blocked
        reason = f"Too many failed login attempts ({attempt_count}/{self.max_attempts} max)"
        if self.should_show_popup('account_blocked', email, ip_address):
            self.show_account_blocked_popup(email, ip_address, reason)
        
        # Block the email and IP
        self.blocked_emails.add(email)
        self.blocked_ips.add(ip_address)
        
        # Send email alert and trigger GCP alert
        if self.emailer:
            self.send_ddos_alert(email, ip_address)
        
        # Trigger GCP Alert Policy
        self.trigger_gcp_alert(email, ip_address)
        
        # Log the incident
        self.log_security_incident(email, ip_address, blocked=True)
    
    def trigger_gcp_alert(self, email, ip_address):
        """Trigger GCP Alert Policy for DDoS detection"""
        try:
            if self.gcp_manager:
                # Get attempt count for the alert
                attempt_count = len(self.login_attempts.get(email, []))
                
                # Trigger the GCP alert
                success = self.gcp_manager.trigger_login_alert(
                    email=email,
                    ip_address=ip_address,
                    phone_number=None,
                    attempt_count=attempt_count
                )
                
                if success:
                    print(f"✅ GCP Alert triggered successfully")
                else:
                    print(f"⚠️ GCP Alert trigger failed")
            else:
                print(f"⚠️ GCP Alert Manager not available")
                
        except Exception as e:
            print(f"❌ Error triggering GCP alert: {e}")
    
    def send_ddos_alert(self, target_email, attacker_ip):
        """Send DDoS attack alert via email"""
        try:
            print(f"📧 Sending DDoS alert for {target_email} from {attacker_ip}")
            
            # Get attempt count and create realistic simulation values
            attempt_count = len(self.login_attempts.get(target_email, []))
            alert_sent = False
            
            # Try SMTP email first
            if self.emailer:
                try:
                    self.emailer.send_ddos_alert(
                        max_network_traffic=attempt_count * 100,  # Simulated network traffic
                        max_cpu_usage=85.0,  # Simulated CPU usage
                        attack_duration=self.time_window,  # Attack duration in seconds
                        timestamp=datetime.now()
                    )
                    print("✅ SMTP DDoS alert email sent successfully")
                    alert_sent = True
                except Exception as email_error:
                    print(f"⚠️ SMTP email failed: {email_error}")
            
            # Fallback to local email notifier
            if not alert_sent and self.local_emailer:
                try:
                    self.local_emailer.send_login_security_alert(
                        target_email=target_email,
                        attacker_ip=attacker_ip,
                        attempt_count=attempt_count,
                        max_attempts=self.max_attempts,
                        time_window=self.time_window
                    )
                    alert_sent = True
                    print("✅ Local email notification created successfully")
                except Exception as local_error:
                    print(f"⚠️ Local email notification failed: {local_error}")
            
            if not alert_sent:
                print("❌ No email notification system available")
                
            return alert_sent
            
            # Also send a custom login security alert
            self.send_login_security_alert(target_email, attacker_ip, attempt_count)
            
        except Exception as e:
            print(f"❌ Failed to send DDoS alert email: {e}")
    
    def send_login_security_alert(self, target_email, attacker_ip, attempt_count):
        """Send a custom login security alert"""
        try:
            subject = f"🚨 LOGIN SECURITY ALERT: {attempt_count} Failed Attempts on {target_email}"
            
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
        .container {{ max-width: 600px; margin: 0 auto; background-color: white; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
        .header {{ background: linear-gradient(135deg, #e74c3c, #c0392b); color: white; padding: 20px; border-radius: 10px 10px 0 0; text-align: center; }}
        .content {{ padding: 20px; }}
        .alert-box {{ background-color: #fee; border: 2px solid #e74c3c; border-radius: 5px; padding: 15px; margin: 15px 0; }}
        .details {{ background-color: #f8f9fa; border-radius: 5px; padding: 15px; margin: 15px 0; }}
        .actions {{ background-color: #e8f5e8; border-radius: 5px; padding: 15px; margin: 15px 0; }}
        .footer {{ background-color: #34495e; color: white; padding: 15px; border-radius: 0 0 10px 10px; text-align: center; }}
        ul {{ list-style-type: none; padding-left: 0; }}
        li {{ margin: 5px 0; }}
        .icon {{ margin-right: 8px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚨 LOGIN SECURITY ALERT</h1>
            <p>Enhanced Threat Detection System</p>
        </div>
        
        <div class="content">
            <div class="alert-box">
                <h2>⚠️ Multiple Failed Login Attempts Detected</h2>
                <p>Suspicious login activity detected on your system.</p>
            </div>
            
            <div class="details">
                <h3>📊 Attack Details:</h3>
                <ul>
                    <li><span class="icon">🎯</span><strong>Target Email:</strong> {target_email}</li>
                    <li><span class="icon">🌐</span><strong>Attacker IP:</strong> {attacker_ip}</li>
                    <li><span class="icon">🔢</span><strong>Failed Attempts:</strong> {attempt_count}</li>
                    <li><span class="icon">⚠️</span><strong>Threshold:</strong> {self.max_attempts} attempts</li>
                    <li><span class="icon">⏱️</span><strong>Time Window:</strong> {self.time_window//60} minutes</li>
                    <li><span class="icon">🕒</span><strong>Detection Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
                </ul>
            </div>
            
            <div class="actions">
                <h3>🛡️ Security Actions Taken:</h3>
                <ul>
                    <li><span class="icon">🚫</span>Email address temporarily blocked</li>
                    <li><span class="icon">🔒</span>IP address blacklisted</li>
                    <li><span class="icon">📝</span>Security incident logged</li>
                    <li><span class="icon">☁️</span>GCP alert triggered</li>
                    <li><span class="icon">📧</span>Email notifications sent</li>
                </ul>
            </div>
            
            <div class="details">
                <h3>📈 Security Status:</h3>
                <ul>
                    <li><span class="icon">📊</span>Total blocked emails: {len(self.blocked_emails)}</li>
                    <li><span class="icon">🌐</span>Total blocked IPs: {len(self.blocked_ips)}</li>
                    <li><span class="icon">🛡️</span>System protection: ACTIVE</li>
                </ul>
            </div>
        </div>
        
        <div class="footer">
            <p>🔒 Enhanced Threat Detection System - Final Year Project</p>
            <p>Enhancing Threat Detection in Cloud Environments Through Temporal Anomaly Modeling</p>
        </div>
    </div>
</body>
</html>
            """
            
            # Send using existing email system
            msg = self.emailer._create_message(subject, html_content)
            self.emailer._send_message(msg)
            
            print("✅ Login security alert email sent successfully")
            
        except Exception as e:
            print(f"❌ Failed to send login security alert: {e}")

    def log_security_incident(self, email, ip_address, blocked=False, incident_type="Login Attack"):
        """Log security incident to file"""
        try:
            incident = {
                "timestamp": datetime.now().isoformat(),
                "type": incident_type,
                "email": email,
                "ip_address": ip_address,
                "blocked": blocked,
                "max_attempts": self.max_attempts,
                "time_window": self.time_window
            }
            
            incidents_file = "security_incidents.json"
            incidents = []
            
            # Load existing incidents
            if os.path.exists(incidents_file):
                with open(incidents_file, 'r') as f:
                    incidents = json.load(f)
            
            # Add new incident
            incidents.append(incident)
            
            # Keep only the last 1000 incidents
            if len(incidents) > 1000:
                incidents = incidents[-1000:]
            
            # Save to file
            with open(incidents_file, 'w') as f:
                json.dump(incidents, f, indent=2)
            
            print(f"✅ Security incident logged to {incidents_file}")
            
        except Exception as e:
            print(f"❌ Error logging security incident: {e}")

    # ...existing code...
    
    def get_attempt_stats(self, email=None):
        """Get login attempt statistics"""
        if email:
            attempts = self.login_attempts.get(email, [])
            return {
                'total_attempts': len(attempts),
                'recent_attempts': len([
                    a for a in attempts
                    if datetime.fromisoformat(a['timestamp']) > datetime.now() - timedelta(seconds=self.time_window)
                ]),
                'blocked': email in self.blocked_emails
            }
        else:
            total_attempts = sum(len(attempts) for attempts in self.login_attempts.values())
            return {
                'total_emails_tracked': len(self.login_attempts),
                'total_attempts': total_attempts,
                'blocked_emails': len(self.blocked_emails),
                'blocked_ips': len(self.blocked_ips)
            }
    
    def unblock_email(self, email):
        """Manually unblock an email address"""
        if email in self.blocked_emails:
            self.blocked_emails.remove(email)
            self.save_attempts_data()
            print(f"✅ Email {email} has been unblocked")
            return True
        return False
    
    def unblock_ip(self, ip_address):
        """Manually unblock an IP address"""
        if ip_address in self.blocked_ips:
            self.blocked_ips.remove(ip_address)
            self.save_attempts_data()
            print(f"✅ IP {ip_address} has been unblocked")
            return True
        return False
    
    def is_blocked(self, email, ip_address):
        """Check if an email or IP address is currently blocked"""
        # Check if this is a protected admin IP from .env config (never blocked)
        if ip_address and self.is_protected_ip(ip_address):
            return False, "Protected admin IP address (from .env config)"
        
        # Check if this is a protected admin IP via AdminIPManager (never blocked)
        if ip_address and self.admin_ip_manager and self.admin_ip_manager.is_ip_whitelisted(ip_address):
            return False, "Protected admin IP address (from AdminIPManager)"
        
        # Check if this is a protected admin account (never blocked)
        if email and email.lower() in self.protected_emails:
            return False, "Protected admin account (from .env config)"
        
        # Check if email is blocked
        if email and email in self.blocked_emails:
            return True, "Email address is blocked due to suspicious activity"
        
        # Check if IP is blocked  
        if ip_address and ip_address in self.blocked_ips:
            return True, "IP address is blocked due to suspicious activity"
        
        return False, "Not blocked"
    
    def update_max_attempts(self, new_max_attempts):
        """Update the maximum login attempts threshold"""
        try:
            new_max_attempts = int(new_max_attempts)
            if new_max_attempts < 1:
                return False, "Max attempts must be at least 1"
            if new_max_attempts > 50:
                return False, "Max attempts cannot exceed 50"
            
            old_value = self.max_attempts
            self.max_attempts = new_max_attempts
            self.save_attempts_data()
            
            print(f"✅ Updated max attempts from {old_value} to {new_max_attempts}")
            return True, f"Successfully updated threshold to {new_max_attempts} attempts"
            
        except ValueError:
            return False, "Invalid number format"
        except Exception as e:
            return False, f"Error updating threshold: {e}"
    
    def cleanup_old_data(self):
        """Clean up old login attempts and incidents on startup"""
        print("🧹 Cleaning up old login history...")
        
        # Clean old login attempts
        current_time = datetime.now()
        cutoff_time = current_time - timedelta(seconds=self.time_window * 2)  # Keep 2x time window
        
        emails_to_remove = []
        for email in self.login_attempts:
            old_count = len(self.login_attempts[email])
            self.login_attempts[email] = [
                attempt for attempt in self.login_attempts[email]
                if datetime.fromisoformat(attempt['timestamp']) > cutoff_time
            ]
            new_count = len(self.login_attempts[email])
            
            if new_count == 0:
                emails_to_remove.append(email)
            elif old_count != new_count:
                print(f"   Cleaned {old_count - new_count} old attempts for {email}")
        
        # Remove empty email entries
        for email in emails_to_remove:
            del self.login_attempts[email]
        
        if emails_to_remove:
            print(f"   Removed {len(emails_to_remove)} empty email entries")
        
        # Clean old incidents
        self.cleanup_old_incidents()
        
        # Save cleaned data
        self.save_attempts_data()
        print("✅ Old data cleanup completed")
    
    def cleanup_old_incidents(self):
        """Clean up old security incidents"""
        incident_file = 'security_incidents.json'
        
        if not os.path.exists(incident_file):
            return
        
        try:
            with open(incident_file, 'r') as f:
                incidents = json.load(f)
            
            if not incidents:
                return
            
            # Keep incidents from last 24 hours only
            current_time = datetime.now()
            cutoff_time = current_time - timedelta(hours=24)
            
            old_count = len(incidents)
            incidents = [
                incident for incident in incidents
                if datetime.fromisoformat(incident['timestamp']) > cutoff_time
            ]
            new_count = len(incidents)
            
            if old_count != new_count:
                print(f"   Cleaned {old_count - new_count} old security incidents")
                
                with open(incident_file, 'w') as f:
                    json.dump(incidents, f, indent=2)
        
        except Exception as e:
            print(f"⚠️ Failed to clean old incidents: {e}")
    
    def clear_all_history(self):
        """Clear all login attempt history (admin function)"""
        print("🗑️ Clearing all login history...")
        self.login_attempts = {}
        
        # Clear security incidents
        incident_file = 'security_incidents.json'
        if os.path.exists(incident_file):
            with open(incident_file, 'w') as f:
                json.dump([], f)
            print("   Security incidents cleared")
        
        # Save empty data
        self.save_attempts_data()
        print("✅ All login history cleared")
    
    def unblock_all_protected_accounts(self):
        """Unblock any protected accounts that might have been blocked"""
        unblocked_count = 0
        for email in list(self.blocked_emails):
            if email.lower() in self.protected_emails:
                self.blocked_emails.remove(email)
                unblocked_count += 1
                print(f"🛡️ Unblocked protected account: {email}")
        
        if unblocked_count > 0:
            self.save_attempts_data()
            print(f"✅ Unblocked {unblocked_count} protected accounts")
        
        return unblocked_count
    
    def get_blocked_entities(self):
        """Get all blocked emails and IPs"""
        return {
            'blocked_emails': list(self.blocked_emails),
            'blocked_ips': list(self.blocked_ips),
            'total_blocked': len(self.blocked_emails) + len(self.blocked_ips)
        }
    
    def unblock_all_entities(self):
        """Unblock all emails and IPs (DISABLED: IP block list is persistent)"""
        print("⚠️ unblock_all_entities is disabled: IP block list is persistent and cannot be cleared.")
        return 0
    
    # ============================================================================
    # POPUP ALERT SYSTEM: Visual alerts for location and timezone errors
    # ============================================================================
    
    def show_location_error_popup(self, email, ip_address, detected_location, expected_location):
        """Show alert for location mismatch (console-based for terminal compatibility)"""
        try:
            # Console-based alert system (works in all environments)
            print("\n" + "="*80)
            print("🚨 SECURITY ALERT - LOCATION MISMATCH 🚨")
            print("="*80)
            print(f"📧 Email: {email}")
            print(f"🌐 IP Address: {ip_address}")
            print("\n📍 DETECTED LOCATION:")
            print(f"   • Country: {detected_location.get('country', 'Unknown')}")
            print(f"   • City: {detected_location.get('city', 'Unknown')}")
            print(f"   • Region: {detected_location.get('region', 'Unknown')}")
            print("\n🎯 EXPECTED LOCATION:")
            print(f"   • Country: {expected_location.get('country', 'Unknown')}")
            print(f"   • City: {expected_location.get('city', 'Unknown')}")
            print(f"   • Region: {expected_location.get('region', 'Unknown')}")
            print("\n⚠️  LOGIN BLOCKED FOR SECURITY REASONS ⚠️")
            print("This login attempt has been blocked because it originated")
            print("from an unexpected geographic location.")
            print("="*80)
            
            # Optional: Try GUI popup if available (won't block if fails)
            try:
                import tkinter as tk
                from tkinter import messagebox
                root = tk.Tk()
                root.withdraw()
                title = "🚨 SECURITY ALERT - Location Mismatch"
                message = f"SUSPICIOUS LOGIN: {email}\nIP: {ip_address}\nDetected: {detected_location.get('country', 'Unknown')}\nExpected: {expected_location.get('country', 'Unknown')}\n\n⚠️ LOGIN BLOCKED ⚠️"
                messagebox.showerror(title, message)
                root.destroy()
            except:
                pass  # Silently skip GUI if not available
                
        except Exception as e:
            print(f"❌ Error showing location alert: {e}")
    
    def show_timezone_error_popup(self, email, login_time, business_hours):
        """Show alert for timezone/time mismatch (console-based for terminal compatibility)"""
        try:
            # Console-based alert system
            print("\n" + "="*80)
            print("🚨 SECURITY ALERT - TIME ANOMALY 🚨")
            print("="*80)
            print(f"📧 Email: {email}")
            print(f"⏰ Login Time: {login_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
            print(f"📅 Day: {login_time.strftime('%A')}")
            print(f"\n🕒 BUSINESS HOURS:")
            print(f"   • Expected: {business_hours[0]}:00 - {business_hours[1]}:00")
            print(f"   • Timezone: {self.timezone}")
            print(f"   • Business Days: Monday - Friday")
            print("\n⚠️  LOGIN BLOCKED - OFF-HOURS ACCESS ⚠️")
            print("This login attempt has been blocked because it occurred")
            print("outside of normal business hours.")
            print("="*80)
            
            # Optional: Try GUI popup if available
            try:
                import tkinter as tk
                from tkinter import messagebox
                root = tk.Tk()
                root.withdraw()
                title = "🚨 SECURITY ALERT - Time Anomaly"
                message = f"SUSPICIOUS LOGIN TIME: {email}\nTime: {login_time.strftime('%H:%M %Z')}\nDay: {login_time.strftime('%A')}\n\n⚠️ LOGIN BLOCKED ⚠️"
                messagebox.showwarning(title, message)
                root.destroy()
            except:
                pass  # Silently skip GUI if not available
                
        except Exception as e:
            print(f"❌ Error showing timezone alert: {e}")
    
    def show_account_blocked_popup(self, email, ip_address, reason):
        """Show alert when account is blocked (console-based for terminal compatibility)"""
        try:
            # Console-based alert system
            print("\n" + "="*80)
            print("🔒 ACCOUNT BLOCKED 🔒")
            print("="*80)
            print(f"📧 Email: {email}")
            print(f"🌐 IP Address: {ip_address}")
            print(f"🚫 Reason: {reason}")
            print(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("\n🚫 ACCESS DENIED 🚫")
            print("Your account has been temporarily blocked due to")
            print("suspicious activity. Please contact the administrator.")
            print("="*80)
            
            # Optional: Try GUI popup if available
            try:
                import tkinter as tk
                from tkinter import messagebox
                root = tk.Tk()
                root.withdraw()
                title = "🔒 ACCOUNT BLOCKED"
                message = f"ACCOUNT BLOCKED: {email}\nIP: {ip_address}\nReason: {reason}\n\n🚫 ACCESS DENIED 🚫"
                messagebox.showerror(title, message)
                root.destroy()
            except:
                pass  # Silently skip GUI if not available
                
        except Exception as e:
            print(f"❌ Error showing blocked account alert: {e}")

    def show_combined_anomaly_popup(self, email, ip_address):
        """Show a single popup for both location and time anomalies"""
        try:
            print("\n" + "="*80)
            print("🚨 SECURITY ALERT - LOCATION & TIME ANOMALY 🚨")
            print("="*80)
            print(f"📧 Email: {email}")
            print(f"🌐 IP Address: {ip_address}")
            print("\n⚠️  LOGIN BLOCKED FOR SECURITY REASONS ⚠️")
            print("You are in a different location and timeline.\nAccess denied for security reasons.")
            print("="*80)
            try:
                import tkinter as tk
                from tkinter import messagebox
                root = tk.Tk()
                root.withdraw()
                title = "🚨 SECURITY ALERT - Location & Time Anomaly"
                message = f"You are in a different location and timeline.\nAccess denied for security reasons."
                messagebox.showerror(title, message)
                root.destroy()
            except:
                pass
        except Exception as e:
            print(f"❌ Error showing combined anomaly alert: {e}")

    # ============================================================================
    # ENHANCED ALERT FEATURES: Progressive, Geographic, and Time-based Alerts
    # ============================================================================
    
    def check_progressive_alerts(self, email, ip_address, attempt_count):
        """Send progressive alerts based on attempt count"""
        try:
            if attempt_count == self.warning_threshold:
                self.send_warning_alert(email, ip_address, attempt_count)
            elif attempt_count == self.critical_threshold:
                self.send_critical_alert(email, ip_address, attempt_count)
            
        except Exception as e:
            print(f"❌ Error in progressive alerts: {e}")
    
    def send_warning_alert(self, email, ip_address, attempt_count):
        """Send warning alert for elevated login attempts"""
        print(f"⚠️ WARNING ALERT: Elevated login attempts detected")
        print(f"   Email: {email}")
        print(f"   IP: {ip_address}")
        print(f"   Attempts: {attempt_count}/{self.max_attempts}")
        
        try:
            if self.emailer:
                # Create a custom warning alert email
                subject = f"⚠️ WARNING: Elevated Login Attempts for {email}"
                message = f"""
                <h3>Security Warning Alert</h3>
                <p><strong>Email:</strong> {email}</p>
                <p><strong>IP Address:</strong> {ip_address}</p>
                <p><strong>Current Attempts:</strong> {attempt_count}/{self.max_attempts}</p>
                <p><strong>Status:</strong> Monitoring - Not Blocked Yet</p>
                <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><em>System will block after {self.max_attempts} attempts.</em></p>
                """
                # Send using the existing threat alert system
                self.emailer.send_threat_alert(
                    total_data_points=attempt_count,
                    anomalies_detected=1,
                    anomaly_rate=25.0,
                    analysis_period="Login Attempt Monitoring"
                )
                
        except Exception as e:
            print(f"⚠️ Warning email failed: {e}")
    
    def send_critical_alert(self, email, ip_address, attempt_count):
        """Send critical alert for high login attempts"""
        print(f"🚨 CRITICAL ALERT: High login attempts detected")
        print(f"   Email: {email}")
        print(f"   IP: {ip_address}")
        print(f"   Attempts: {attempt_count}/{self.max_attempts}")
        print(f"   Next attempt will trigger blocking!")
        
        try:
            if self.emailer:
                # Send critical alert using brute force alert
                self.emailer.send_brute_force_alert(
                    max_login_attempts=attempt_count,
                    avg_login_attempts=attempt_count,
                    attack_duration=self.time_window,
                    timestamp=datetime.now()
                )
                
        except Exception as e:
            print(f"⚠️ Critical email failed: {e}")
    
    def get_ip_location(self, ip_address):
        """Get geographic location of IP address"""
        try:
            # Check cache first
            if ip_address in self.location_cache:
                return self.location_cache[ip_address]
            
            # Skip private/local IPs
            if (ip_address.startswith('192.168.') or 
                ip_address.startswith('10.') or 
                ip_address.startswith('172.') or
                ip_address == '127.0.0.1' or
                ip_address == 'localhost'):
                location = {'country': 'Private/Local', 'city': 'Local Network', 'region': 'Private'}
                self.location_cache[ip_address] = location
                return location
            
            # Use a free IP geolocation service
            response = requests.get(f"http://ip-api.com/json/{ip_address}", timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    location = {
                        'country': data.get('country', 'Unknown'),
                        'city': data.get('city', 'Unknown'),
                        'region': data.get('regionName', 'Unknown'),
                        'lat': data.get('lat', 0),
                        'lon': data.get('lon', 0)
                    }
                    self.location_cache[ip_address] = location
                    return location
            
            # Fallback location
            location = {'country': 'Unknown', 'city': 'Unknown', 'region': 'Unknown'}
            self.location_cache[ip_address] = location
            return location
            
        except Exception as e:
            print(f"⚠️ Error getting IP location: {e}")
            # Return cached unknown location
            location = {'country': 'Unknown', 'city': 'Unknown', 'region': 'Unknown'}
            self.location_cache[ip_address] = location
            return location
    
    def check_geographic_anomaly(self, email, ip_address):
        """Check for login attempts from unusual geographic locations with real-time detection"""
        try:
            # Force geographic check for demonstration - always get real location
            location = self.get_ip_location(ip_address)
            
            # Enhanced VPN detection - always check for geographic anomalies
            if location.get('country') == 'Private/Local':
                # Only skip for true localhost
                if ip_address == '127.0.0.1' or ip_address == 'localhost':
                    return False
                else:
                    # For any other IP (including VPN), force geographic check
                    print(f"🔍 VPN/External IP detected: {ip_address} - checking real location")
                    # Try to get real location via external IP detection
                    try:
                        import requests
                        response = requests.get('https://httpbin.org/ip', timeout=5)
                        if response.status_code == 200:
                            real_ip = response.json().get('origin', ip_address)
                            print(f"🌐 Real external IP detected: {real_ip}")
                            location = self.get_ip_location(real_ip)
                            print(f"🗺️ Real location: {location}")
                    except Exception as e:
                        # If external check fails, simulate Japan location for VPN demo
                        print(f"⚠️ External IP check failed: {e}")
                        location = {'country': 'Japan', 'city': 'Tokyo', 'region': 'Tokyo'}
                        print(f"🎭 Using simulated Japan VPN location: {location}")
                        
            # For demo purposes: If no clear location detected, assume foreign location
            if not location.get('country') or location.get('country') == 'Unknown':
                print("🌍 Unknown location detected - assuming foreign location for security")
                location = {'country': 'Japan', 'city': 'Tokyo', 'region': 'Tokyo'}
                        
            # Always log the geographic check for debugging
            print(f"🌍 Geographic anomaly check - IP: {ip_address}, Location: {location}")
            
            current_country = location.get('country', 'Unknown')
            expected_location = self.system_location if self.system_location else self.default_location
            expected_country = expected_location.get('country_name', expected_location.get('country', 'India'))
            
            print(f"🌍 Geographic Check: Current={current_country}, Expected={expected_country}")
            should_block = False
            
            # In real-time mode, ALWAYS block non-admin users from foreign countries
            if not self.demo_mode:
                # Check if user is admin/protected
                is_protected_user = email.lower() in self.protected_emails
                
                if not is_protected_user:
                    # For non-admin users, block ANY foreign country access
                    if (current_country not in self.allowed_countries and 
                        current_country != 'Unknown' and 
                        current_country != expected_country):
                        should_block = True
                        print(f"🚨 BLOCKING non-admin user {email} from foreign location: {current_country}")
                        
                        # Show popup for security event
                        if self.should_show_popup('geographic_anomaly', email, ip_address):
                            expected_loc = expected_location
                            self.show_location_error_popup(email, ip_address, location, expected_loc)
                        
                        self.handle_geographic_anomaly_block(email, ip_address, location, [expected_country])
                else:
                    print(f"🛡️ Admin user {email} allowed from any location: {current_country}")
            else:
                # Demo mode - use original logic
                if email not in self.user_locations:
                    self.user_locations[email] = []
                
                user_locations = self.user_locations[email]
                
                if user_locations:
                    previous_countries = [loc.get('country') for loc in user_locations]
                    if (current_country not in previous_countries and 
                        current_country != 'Unknown' and 
                        current_country != expected_country):
                        should_block = True
                        self.handle_geographic_anomaly_block(email, ip_address, location, previous_countries)
                else:
                    if current_country != expected_country and current_country != 'Unknown':
                        should_block = True
                        self.handle_geographic_anomaly_block(email, ip_address, location, [expected_country])
                
                # Store current location only if not blocked (keep last 10 locations)
                if not should_block:
                    user_locations.append(location)
                    if len(user_locations) > 10:
                        user_locations.pop(0)
            
            return should_block
                
        except Exception as e:
            print(f"❌ Error in geographic anomaly check: {e}")
            return False  # Don't block on error
    
    def handle_geographic_anomaly_block(self, email, ip_address, current_location, previous_countries):
        """Handle geographic anomaly by blocking and showing popup"""
        # Block the IP and email
        self.blocked_emails.add(email)
        self.blocked_ips.add(ip_address)
        
        print(f"🚨 GEOGRAPHIC ANOMALY - LOGIN BLOCKED!")
        print(f"   Email: {email}")
        print(f"   IP: {ip_address}")
        print(f"   Detected Location: {current_location.get('city', 'Unknown')}, {current_location.get('country', 'Unknown')}")
        print(f"   Expected Location: {self.default_location['city']}, {self.default_location['country']}")
        
        # Show popup alert
        self.show_location_error_popup(email, ip_address, current_location, self.default_location)
        
        # Show account blocked popup
        self.show_account_blocked_popup(email, ip_address, f"Login from unexpected location: {current_location.get('country', 'Unknown')}")
        
        # Send email alert
        self.send_geographic_alert(email, ip_address, current_location, previous_countries)
        
        # Log security incident
        self.log_security_incident(email, ip_address, blocked=True, reason="Geographic anomaly")
        
        # Save updated data
        self.save_attempts_data()
    
    def send_geographic_alert(self, email, ip_address, current_location, previous_countries):
        """Send alert for geographic anomaly"""
        country = current_location.get('country', 'Unknown')
        city = current_location.get('city', 'Unknown')
        
        print(f"🌍 GEOGRAPHIC ANOMALY ALERT")
        print(f"   Email: {email}")
        print(f"   IP: {ip_address}")
        print(f"   New Location: {city}, {country}")
        print(f"   Previous Countries: {', '.join(previous_countries[:3])}")
        
        try:
            if self.emailer:
                # Send as a temporal anomaly alert
                self.emailer.send_temporal_anomaly_alert(
                    off_hours_count=1,
                    weekend_count=0,
                    total_anomalies=1,
                    timestamp=datetime.now()
                )
                print(f"✅ Geographic anomaly alert sent")
                
        except Exception as e:
            print(f"⚠️ Geographic alert email failed: {e}")
    
    def check_time_anomaly(self, email, timestamp):
        """Check for login attempts at unusual times and block if necessary"""
        try:
            login_time = datetime.fromisoformat(timestamp)
            
            # Convert to configured timezone
            if self.timezone:
                tz = pytz.timezone(self.timezone)
                if login_time.tzinfo is None:
                    login_time = tz.localize(login_time)
                else:
                    login_time = login_time.astimezone(tz)
            
            hour = login_time.hour
            weekday = login_time.weekday()
            
            # Initialize user time tracking
            if email not in self.user_login_times:
                self.user_login_times[email] = {'hours': [], 'weekdays': []}
            
            user_times = self.user_login_times[email]
            
            # Check for off-hours login
            is_business_hours = self.business_hours[0] <= hour <= self.business_hours[1]
            is_business_day = weekday in self.business_days
            
            should_block = False
            
            # In real-time mode, check current time against business hours
            if not self.demo_mode:
                if not is_business_hours or not is_business_day:
                    should_block = True
                    
                    # Show popup only for real time anomalies
                    if self.should_show_popup('time_anomaly', email, None):
                        self.show_timezone_error_popup(email, login_time, self.business_hours)
                    
                    self.handle_time_anomaly_block(email, login_time, "off-hours")
            else:
                # Demo mode - use original logic
                if user_times['hours'] and not is_business_hours:
                    business_hour_logins = [h for h in user_times['hours'] 
                                          if self.business_hours[0] <= h <= self.business_hours[1]]
                    
                    if len(business_hour_logins) > len(user_times['hours']) * 0.7:  # 70% business hours
                        should_block = True
                        self.handle_time_anomaly_block(email, login_time, "off-hours")
            
            # Block for weekend access (if user typically logs in on weekdays)
            if user_times['weekdays'] and not is_business_day and not should_block:
                weekday_logins = [d for d in user_times['weekdays'] if d in self.business_days]
                
                if len(weekday_logins) > len(user_times['weekdays']) * 0.8:  # 80% weekdays
                    should_block = True
                    self.handle_time_anomaly_block(email, login_time, "weekend")
            
            # Store current time patterns only if not blocked (keep last 20 login times)
            if not should_block:
                user_times['hours'].append(hour)
                user_times['weekdays'].append(weekday)
                
                if len(user_times['hours']) > 20:
                    user_times['hours'].pop(0)
                if len(user_times['weekdays']) > 20:
                    user_times['weekdays'].pop(0)
            
            return should_block
                
        except Exception as e:
            print(f"❌ Error in time anomaly check: {e}")
            return False  # Don't block on error
    
    def handle_time_anomaly_block(self, email, login_time, anomaly_type):
        """Handle time anomaly by blocking and showing popup"""
        # Block the email (but not IP since time-based issues might be temporary)
        self.blocked_emails.add(email)
        
        print(f"🚨 TIME ANOMALY - LOGIN BLOCKED!")
        print(f"   Email: {email}")
        print(f"   Time: {login_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        print(f"   Anomaly Type: {anomaly_type}")
        print(f"   Business Hours: {self.business_hours[0]}:00 - {self.business_hours[1]}:00")
        
        # Show popup alerts
        self.show_timezone_error_popup(email, login_time, self.business_hours)
        self.show_account_blocked_popup(email, "Time-based", f"Login during {anomaly_type}")
        
        # Send email alert
        self.send_time_anomaly_alert(email, login_time, anomaly_type)
        
        # Log security incident
        self.log_security_incident(email, "Time-based anomaly", blocked=True, reason=f"Login during {anomaly_type}")
        
        # Save updated data
        self.save_attempts_data()
    
    def send_time_anomaly_alert(self, email, login_time, anomaly_type):
        """Send alert for time-based anomaly"""
        print(f"⏰ TIME ANOMALY ALERT")
        print(f"   Email: {email}")
        print(f"   Time: {login_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Anomaly Type: {anomaly_type}")
        print(f"   Day: {login_time.strftime('%A')}")
        
        try:
            if self.emailer:
                # Send as temporal anomaly alert
                off_hours = 1 if anomaly_type == "off-hours" else 0
                weekend = 1 if anomaly_type == "weekend" else 0
                
                self.emailer.send_temporal_anomaly_alert(
                    off_hours_count=off_hours,
                    weekend_count=weekend,
                    total_anomalies=1,
                    timestamp=login_time
                )
                print(f"✅ Time anomaly alert sent")
                
        except Exception as e:
            print(f"⚠️ Time anomaly email failed: {e}")
    
    def alert_successful_login_after_attempts(self, email, ip_address, attempt_count):
        """Alert when login succeeds after previous failed attempts"""
        print(f"✅ SUCCESSFUL LOGIN AFTER FAILED ATTEMPTS")
        print(f"   Email: {email}")
        print(f"   IP: {ip_address}")
        print(f"   Previous Failed Attempts: {attempt_count}")
        print(f"   This could indicate a successful breach!")
        
        try:
            if self.emailer and attempt_count >= 2:  # Only alert if 2+ failed attempts
                # Send as security incident alert
                self.emailer.send_threat_alert(
                    total_data_points=attempt_count + 1,
                    anomalies_detected=1,
                    anomaly_rate=50.0,
                    analysis_period="Post-Attack Login Success"
                )
                print(f"✅ Post-attack success alert sent")
                
        except Exception as e:
            print(f"⚠️ Success after attempts email failed: {e}")
    
    def enable_real_location_detection(self):
        """Enable real-time location detection from system"""
        self.location_detection_enabled = True
        self.real_time_location_check = True
        
        # Get current system location
        try:
            print("📍 Detecting current system location...")
            response = requests.get('http://ipapi.co/json/', timeout=10)
            if response.status_code == 200:
                self.system_location = response.json()
                print(f"   ✅ System location: {self.system_location.get('city', 'Unknown')}, {self.system_location.get('country_name', 'Unknown')}")
            else:
                print("   ⚠️ Could not detect system location, using default")
                self.system_location = {
                    'country_name': self.default_location['country'],
                    'city': self.default_location['city'],
                    'region': self.default_location['region']
                }
        except Exception as e:
            print(f"   ⚠️ Location detection failed: {e}")
            self.system_location = {
                'country_name': self.default_location['country'],
                'city': self.default_location['city'],
                'region': self.default_location['region']
            }
    
    def get_real_time_location(self, ip_address):
        """Get real-time location for an IP address"""
        if not self.location_detection_enabled:
            return None
            
        try:
            # Use real IP geolocation service
            response = requests.get(f'http://ipapi.co/{ip_address}/json/', timeout=5)
            if response.status_code == 200:
                location_data = response.json()
                return {
                    'country': location_data.get('country_name', 'Unknown'),
                    'city': location_data.get('city', 'Unknown'),
                    'region': location_data.get('region', 'Unknown'),
                    'ip': ip_address
                }
        except Exception as e:
            print(f"Real-time location detection failed for {ip_address}: {e}")
        
        return None
    
    def should_show_popup(self, alert_type, email, ip_address):
        """Determine if popup should be shown for this security event"""
        if not self.show_popup_alerts:
            return False
            
        # In demo mode, show all popups
        if self.demo_mode:
            return True
            
        # In real-time mode, only show for actual security violations
        if alert_type == 'geographic_anomaly':
            # Only show if actually from different country
            real_location = self.get_real_time_location(ip_address)
            if real_location:
                return real_location['country'] not in self.allowed_countries
            return False
            
        elif alert_type == 'time_anomaly':
            # Only show if actually outside business hours
            current_time = datetime.now(pytz.timezone(self.timezone))
            hour = current_time.hour
            is_weekend = current_time.weekday() >= 5
            return hour < self.business_hours[0] or hour >= self.business_hours[1] or is_weekend
            
        elif alert_type == 'account_blocked':
            # Always show account blocking popups
            return True
            
        return False
    
    def load_config(self):
        """Reload configuration from .env file"""
        import os
        
        # Get the project root directory (parent of auth directory)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        env_path = os.path.join(project_root, '.env')
        
        print(f"🔄 Reloading configuration from: {env_path}")
        
        # Read .env file directly instead of using load_dotenv to avoid caching
        env_vars = {}
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        env_vars[key.strip()] = value.strip()
        
        # Reload admin emails
        admin_emails_str = env_vars.get('ADMIN_EMAILS', '')
        self.protected_emails = set()
        if admin_emails_str:
            admin_emails = [email.strip().lower() for email in admin_emails_str.split(',') if email.strip()]
            self.protected_emails.update(admin_emails)
            print(f"📧 Loaded admin emails: {admin_emails}")
        
        # Reload protected accounts
        protected_accounts_str = env_vars.get('PROTECTED_ACCOUNTS', '')
        if protected_accounts_str:
            protected_accounts = [email.strip().lower() for email in protected_accounts_str.split(',') if email.strip()]
            self.protected_emails.update(protected_accounts)
            print(f"🛡️ Loaded protected accounts: {protected_accounts}")
        
        print(f"👥 Total protected emails: {list(self.protected_emails)}")
        
        # Reload protected IP ranges
        admin_ips_str = env_vars.get('ADMIN_IPS', '')
        self.protected_ip_ranges = []
        if admin_ips_str:
            self.protected_ip_ranges = [ip.strip() for ip in admin_ips_str.split(',') if ip.strip()]
            print(f"🌐 Loaded IP ranges: {self.protected_ip_ranges}")
        
        # Reload admin passwords
        admin_passwords_str = env_vars.get('ADMIN_PASSWORDS', '')
        self.admin_passwords = {}
        
        if admin_passwords_str:
            for entry in admin_passwords_str.split(','):
                if ':' in entry:
                    email, password = entry.strip().split(':', 1)
                    self.admin_passwords[email.strip().lower()] = password.strip()
            print(f"🔑 Loaded admin passwords for: {list(self.admin_passwords.keys())}")
        
        # Set default passwords for admin emails if not specified
        for email in self.protected_emails:
            if email not in self.admin_passwords:
                self.admin_passwords[email] = 'admin123'
    
    def add_admin_account(self, email, password, ip_ranges=''):
        """Add a new admin account to .env file"""
        try:
            # Get absolute path to .env file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            env_path = os.path.join(project_root, '.env')
            
            if not os.path.exists(env_path):
                return False, ".env file not found"
            
            with open(env_path, 'r') as f:
                lines = f.readlines()
            
            # Parse current configuration
            admin_emails = []
            admin_passwords = []
            admin_ips = []
            
            for i, line in enumerate(lines):
                if line.startswith('ADMIN_EMAILS='):
                    admin_emails = [e.strip() for e in line.split('=', 1)[1].strip().split(',') if e.strip()]
                elif line.startswith('ADMIN_PASSWORDS='):
                    admin_passwords = [p.strip() for p in line.split('=', 1)[1].strip().split(',') if p.strip()]
                elif line.startswith('ADMIN_IPS='):
                    admin_ips = [ip.strip() for ip in line.split('=', 1)[1].strip().split(',') if ip.strip()]
            
            # Check if email already exists
            if email in admin_emails:
                return False, f"Admin account {email} already exists"
            
            # Add new account
            admin_emails.append(email)
            admin_passwords.append(f"{email}:{password}")
            
            # Add new IP ranges (avoid duplicates)
            if ip_ranges:
                new_ips = [ip.strip() for ip in ip_ranges.split(',') if ip.strip()]
                for ip in new_ips:
                    if ip not in admin_ips:
                        admin_ips.append(ip)
                        print(f"➕ Added new IP: {ip}")
                    else:
                        print(f"⚠️ Skipped duplicate IP: {ip}")
            
            # Update .env file
            with open(env_path, 'w') as f:
                for line in lines:
                    if line.startswith('ADMIN_EMAILS='):
                        f.write(f"ADMIN_EMAILS={','.join(admin_emails)}\n")
                    elif line.startswith('ADMIN_PASSWORDS='):
                        f.write(f"ADMIN_PASSWORDS={','.join(admin_passwords)}\n")
                    elif line.startswith('ADMIN_IPS='):
                        f.write(f"ADMIN_IPS={','.join(admin_ips)}\n")
                    else:
                        f.write(line)
            
            # Reload configuration
            self.load_config()
            return True, f"Admin account {email} added successfully"
            
        except Exception as e:
            return False, f"Error adding admin account: {str(e)}"
    
    def remove_admin_account(self, email):
        """Remove an admin account from .env file"""
        try:
            # Get absolute path to .env file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            env_path = os.path.join(project_root, '.env')
            
            print(f"🔍 Attempting to remove admin account: {email}")
            print(f"📁 Looking for .env file at: {env_path}")
            
            if not os.path.exists(env_path):
                print("❌ .env file not found")
                return False, ".env file not found"
            
            # Read file content
            with open(env_path, 'r') as f:
                lines = f.readlines()
            
            print(f"📖 Read {len(lines)} lines from .env file")
            
            # Parse current configuration
            admin_emails = []
            admin_passwords = []
            protected_accounts = []
            admin_ips = []
            
            for line in lines:
                if line.startswith('ADMIN_EMAILS='):
                    admin_emails = [e.strip() for e in line.split('=', 1)[1].strip().split(',') if e.strip()]
                    print(f"📧 Found admin emails: {admin_emails}")
                elif line.startswith('ADMIN_PASSWORDS='):
                    admin_passwords = [p.strip() for p in line.split('=', 1)[1].strip().split(',') if p.strip()]
                    print(f"🔑 Found admin passwords: {len(admin_passwords)} entries")
                elif line.startswith('PROTECTED_ACCOUNTS='):
                    protected_accounts = [e.strip() for e in line.split('=', 1)[1].strip().split(',') if e.strip()]
                    print(f"🛡️ Found protected accounts: {protected_accounts}")
                elif line.startswith('ADMIN_IPS='):
                    admin_ips = [ip.strip() for ip in line.split('=', 1)[1].strip().split(',') if ip.strip()]
                    print(f"🌐 Found admin IPs: {admin_ips}")
            
            # Check if email exists in either admin_emails or protected_accounts (case-insensitive)
            email_lower = email.lower()
            found_in_emails = None
            found_in_protected = None
            
            # Check in admin emails
            for e in admin_emails:
                if e.lower() == email_lower:
                    found_in_emails = e
                    break
            
            # Check in protected accounts
            for e in protected_accounts:
                if e.lower() == email_lower:
                    found_in_protected = e
                    break
            
            if not found_in_emails and not found_in_protected:
                print(f"❌ Admin account {email} not found in email list or protected accounts")
                return False, f"Admin account {email} not found"
            
            print(f"✅ Found admin account to remove:")
            if found_in_emails:
                print(f"   - In ADMIN_EMAILS: {found_in_emails}")
            if found_in_protected:
                print(f"   - In PROTECTED_ACCOUNTS: {found_in_protected}")
            
            # Remove account from both lists (use the exact case from file)
            if found_in_emails:
                admin_emails.remove(found_in_emails)
                print(f"🗑️ Removed from ADMIN_EMAILS. New list: {admin_emails}")
            
            if found_in_protected:
                protected_accounts.remove(found_in_protected)
                print(f"🗑️ Removed from PROTECTED_ACCOUNTS. New list: {protected_accounts}")
            
            # Remove password entries
            old_password_count = len(admin_passwords)
            admin_passwords = [p for p in admin_passwords if not p.lower().startswith(f"{email_lower}:")]
            new_password_count = len(admin_passwords)
            
            print(f"🗑️ Removed from passwords. Count: {old_password_count} -> {new_password_count}")
            
            # When removing admin account, only keep essential IPs (127.0.0.1 for localhost)
            # Remove all other IPs that might have been associated with this admin
            original_ip_count = len(admin_ips)
            essential_ips = ['127.0.0.1']  # Keep only localhost
            
            # Only keep essential IPs that are needed for the system
            admin_ips = [ip for ip in admin_ips if ip in essential_ips]
            new_ip_count = len(admin_ips)
            
            print(f"🗑️ Removed IPs associated with admin account. Count: {original_ip_count} -> {new_ip_count}")
            print(f"🌐 Remaining essential IPs: {admin_ips}")
            
            # Update .env file
            with open(env_path, 'w') as f:
                for line in lines:
                    if line.startswith('ADMIN_EMAILS='):
                        new_line = f"ADMIN_EMAILS={','.join(admin_emails)}\n"
                        print(f"✏️ Writing emails line: {new_line.strip()}")
                        f.write(new_line)
                    elif line.startswith('ADMIN_PASSWORDS='):
                        new_line = f"ADMIN_PASSWORDS={','.join(admin_passwords)}\n"
                        print(f"✏️ Writing passwords line: {new_line.strip()}")
                        f.write(new_line)
                    elif line.startswith('PROTECTED_ACCOUNTS='):
                        new_line = f"PROTECTED_ACCOUNTS={','.join(protected_accounts)}\n"
                        print(f"✏️ Writing protected accounts line: {new_line.strip()}")
                        f.write(new_line)
                    elif line.startswith('ADMIN_IPS='):
                        new_line = f"ADMIN_IPS={','.join(admin_ips)}\n"
                        print(f"✏️ Writing admin IPs line: {new_line.strip()}")
                        f.write(new_line)
                    else:
                        f.write(line)
            
            print(f"💾 .env file updated successfully")
            
            # Reload configuration
            self.load_config()
            print(f"🔄 Configuration reloaded")
            return True, f"Admin account {email} removed successfully"
            
        except Exception as e:
            print(f"❌ Error removing admin account: {str(e)}")
            return False, f"Error removing admin account: {str(e)}"
    
    def change_admin_password(self, email, new_password):
        """Change password for an admin account"""
        try:
            # Get absolute path to .env file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            env_path = os.path.join(project_root, '.env')
            
            if not os.path.exists(env_path):
                return False, ".env file not found"
            
            with open(env_path, 'r') as f:
                lines = f.readlines()
            
            # Parse current configuration
            admin_emails = []
            admin_passwords = []
            
            for line in lines:
                if line.startswith('ADMIN_EMAILS='):
                    admin_emails = [e.strip() for e in line.split('=', 1)[1].strip().split(',') if e.strip()]
                elif line.startswith('ADMIN_PASSWORDS='):
                    admin_passwords = [p.strip() for p in line.split('=', 1)[1].strip().split(',') if p.strip()]
            
            # Check if email exists (case-insensitive)
            email_lower = email.lower()
            found_email = None
            for e in admin_emails:
                if e.lower() == email_lower:
                    found_email = e
                    break
            
            if not found_email:
                return False, f"Admin account {email} not found"
            
            # Update password (case-insensitive search, but keep original case in result)
            admin_passwords = [p if not p.lower().startswith(f"{email_lower}:") else f"{found_email}:{new_password}" for p in admin_passwords]
            
            # If password entry doesn't exist, add it
            if not any(p.lower().startswith(f"{email_lower}:") for p in admin_passwords):
                admin_passwords.append(f"{found_email}:{new_password}")
            
            # Update .env file
            with open(env_path, 'w') as f:
                for line in lines:
                    if line.startswith('ADMIN_PASSWORDS='):
                        f.write(f"ADMIN_PASSWORDS={','.join(admin_passwords)}\n")
                    else:
                        f.write(line)
            
            # Reload configuration
            self.load_config()
            return True, f"Password for {email} updated successfully"
            
        except Exception as e:
            return False, f"Error changing password: {str(e)}"
    
    def update_admin_ip_ranges(self, email, ip_ranges):
        """Update IP ranges for admin access"""
        try:
            # Get absolute path to .env file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            env_path = os.path.join(project_root, '.env')
            
            if not os.path.exists(env_path):
                return False, ".env file not found"
            
            with open(env_path, 'r') as f:
                lines = f.readlines()
            
            # Parse IP ranges
            new_ips = [ip.strip() for ip in ip_ranges.split(',') if ip.strip()] if ip_ranges else []
            
            # Update .env file
            with open(env_path, 'w') as f:
                for line in lines:
                    if line.startswith('ADMIN_IPS='):
                        f.write(f"ADMIN_IPS={','.join(new_ips)}\n")
                    else:
                        f.write(line)
            
            # Reload configuration
            self.load_config()
            return True, f"IP ranges updated successfully"
            
        except Exception as e:
            return False, f"Error updating IP ranges: {str(e)}"

def demo_enhanced_alerts():
    """Demo the enhanced alert features"""
    print("🚀 Enhanced Login Security Alerts Demo")
    print("=" * 50)
    
    monitor = LoginSecurityMonitor()
    
    # Test Progressive Alerts
    print("\n1️⃣ Testing Progressive Alert Levels...")
    test_email = "test@example.com"
    test_ip = "203.0.113.100"
    
    for i in range(5):
        print(f"\n   Attempt {i+1}:")
        result = monitor.record_login_attempt(test_email, test_ip, success=False)
        if result['blocked']:
            break
        time.sleep(1)
    
    print("\n✅ Enhanced alerts demo completed!")

def demo_ddos_simulation():
    """Demo the login security monitoring system"""
    print("🚀 Login Security Monitoring Demo")
    print("=" * 50)

if __name__ == "__main__":
    # Run enhanced alerts demo first
    demo_enhanced_alerts()
    print("\n" + "="*60 + "\n")
    
    # Then run the original DDoS demo
    demo_ddos_simulation()
