#!/usr/bin/env python3
"""
Enhanced Login Security System Demo
Demonstrates DDoS attack detection and prevention
"""

import sys
import os
import time
import json
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def print_banner():
    """Display demo banner"""
    print("=" * 80)
    print("🔒 ENHANCED LOGIN SECURITY SYSTEM DEMONSTRATION")
    print("   DDoS Attack Detection and Prevention")
    print("   Final Year Project: Enhancing Threat Detection in Cloud Environments")
    print("=" * 80)
    print()

def demo_login_security():
    """Demonstrate the login security system"""
    from auth.login_security import LoginSecurityMonitor
    
    print("🚀 Initializing Login Security Monitor...")
    monitor = LoginSecurityMonitor()
    print("✅ Security monitor initialized successfully")
    print(f"🛡️ Protected admin accounts: {', '.join(monitor.protected_emails)}")
    print()
    
    # Demo 1: Normal login attempts
    print("📝 DEMO 1: Normal Login Behavior")
    print("-" * 50)
    
    normal_users = [
        ("alice@company.com", "192.168.1.100"),
        ("bob@company.com", "192.168.1.101"),
        ("charlie@company.com", "192.168.1.102")
    ]
    
    for email, ip in normal_users:
        result = monitor.record_login_attempt(email, ip, success=True)
        print(f"✅ Normal login: {email} from {ip}")
        time.sleep(0.5)
    
    print()
    
    # Demo 2: Admin Protection Test
    print("🛡️ DEMO 2: Admin Account Protection Test")
    print("-" * 50)
    
    admin_email = "admin@project.com"
    attacker_ip = "203.0.113.2"
    
    print(f"🎯 Testing admin protection: {admin_email}")
    print(f"🌐 Simulated attacker IP: {attacker_ip}")
    print()
    
    for i in range(7):  # Try 7 attempts (should NOT block admin)
        print(f"   Admin attempt {i+1}: ", end="", flush=True)
        
        result = monitor.record_login_attempt(admin_email, attacker_ip, success=False)
        
        if result['blocked']:
            print(f"❌ ERROR: Admin account was blocked!")
            break
        else:
            if result['protected_account']:
                print(f"🛡️ Protected admin - failed login recorded")
            else:
                print(f"❌ Failed login recorded")
        
        time.sleep(0.5)
    
    print()
    
    # Demo 3: Regular user DDoS attack
    print("🚨 DEMO 3: DDoS Attack on Regular User")
    print("-" * 50)
    
    target_email = "victim@company.com"
    attacker_ip = "203.0.113.1"
    
    print(f"🎯 Target: {target_email}")
    print(f"🌐 Attacker IP: {attacker_ip}")
    print(f"⚡ Threshold: {monitor.max_attempts} attempts in {monitor.time_window//60} minutes")
    print()
    
    for i in range(7):  # Try 7 attempts (should block after 5)
        print(f"   Attempt {i+1}: ", end="", flush=True)
        
        result = monitor.record_login_attempt(target_email, attacker_ip, success=False)
        
        if result['blocked']:
            print(f"🚫 BLOCKED! DDoS attack detected and prevented!")
            break
        else:
            print(f"❌ Failed login recorded")
        
        time.sleep(0.5)
    
    print()
    
    # Demo 4: Show security statistics
    print("📊 DEMO 4: Security Statistics")
    print("-" * 50)
    
    overall_stats = monitor.get_attempt_stats()
    print(f"📈 Overall System Statistics:")
    print(f"   Total emails tracked: {overall_stats['total_emails_tracked']}")
    print(f"   Total login attempts: {overall_stats['total_attempts']}")
    print(f"   Blocked emails: {overall_stats['blocked_emails']}")
    print(f"   Blocked IP addresses: {overall_stats['blocked_ips']}")
    print()
    
    # Show victim statistics
    victim_stats = monitor.get_attempt_stats(target_email)
    print(f"🎯 Victim Account ({target_email}) Statistics:")
    print(f"   Total attempts: {victim_stats['total_attempts']}")
    print(f"   Recent attempts: {victim_stats['recent_attempts']}")
    print(f"   Account blocked: {'Yes' if victim_stats['blocked'] else 'No'}")
    
    # Show admin statistics
    admin_stats = monitor.get_attempt_stats(admin_email)
    print(f"🛡️ Admin Account ({admin_email}) Statistics:")
    print(f"   Total attempts: {admin_stats['total_attempts']}")
    print(f"   Recent attempts: {admin_stats['recent_attempts']}")
    print(f"   Account blocked: {'No (Protected)' if not admin_stats['blocked'] else 'ERROR: Was blocked!'}")
    print()
    
    # Demo 5: Check blocking status
    print("🔍 DEMO 5: Security Status Checks")
    print("-" * 50)
    
    # Check if victim is blocked
    is_blocked, reason = monitor.is_blocked(email=target_email)
    print(f"🔒 Email {target_email}: {'BLOCKED' if is_blocked else 'ALLOWED'}")
    if is_blocked:
        print(f"   Reason: {reason}")
    
    # Check if admin is blocked (should never be)
    is_blocked, reason = monitor.is_blocked(email=admin_email)
    print(f"🛡️ Admin {admin_email}: {'BLOCKED' if is_blocked else 'PROTECTED'}")
    print(f"   Reason: {reason}")
    
    # Check if attacker IP is blocked
    is_blocked, reason = monitor.is_blocked(ip_address=attacker_ip)
    print(f"🌐 IP {attacker_ip}: {'BLOCKED' if is_blocked else 'ALLOWED'}")
    if is_blocked:
        print(f"   Reason: {reason}")
    
    print()
    
    # Demo 6: Data cleanup demonstration
    print("🧹 DEMO 6: Data Cleanup Demonstration")
    print("-" * 50)
    
    print("📋 Before cleanup:")
    print(f"   Login attempts tracked: {len(monitor.login_attempts)}")
    
    # Demonstrate cleanup
    monitor.cleanup_old_data()
    
    print("📋 After cleanup:")
    print(f"   Login attempts tracked: {len(monitor.login_attempts)}")
    print()
    
    # Demo 7: Show generated files
    print("📁 DEMO 7: Generated Security Files")
    print("-" * 50)
    
    files_to_check = [
        'auth_attempts.json',
        'security_incidents.json'
    ]
    
    for filename in files_to_check:
        if os.path.exists(filename):
            print(f"✅ {filename}: Created")
            with open(filename, 'r') as f:
                data = json.load(f)
                if isinstance(data, dict):
                    print(f"   Contains: {len(data)} sections")
                elif isinstance(data, list):
                    print(f"   Contains: {len(data)} records")
        else:
            print(f"❌ {filename}: Not found")
    
    print()
    
    return monitor

def demo_web_interface():
    """Demonstrate the web interface"""
    print("🌐 DEMO 6: Web Interface")
    print("-" * 50)
    
    print("🚀 Enhanced Login Security Web Interface Features:")
    print("   ✅ Secure login form with real-time validation")
    print("   ✅ DDoS attack detection and blocking")
    print("   ✅ Real-time security status dashboard")
    print("   ✅ Email alert notifications")
    print("   ✅ Security statistics and monitoring")
    print()
    
    print("🌍 To start the web interface:")
    print("   1. Navigate to the auth directory:")
    print("      cd auth/")
    print("   2. Run the Flask application:")
    print("      python3 login_app.py")
    print("   3. Open browser to: http://localhost:5000")
    print()
    
    print("🎯 Demo Credentials:")
    print("   Admin: admin@project.com / admin123")
    print("   User:  user@project.com / user123")
    print("   Test:  test@project.com / test123")
    print()

def demo_integration_with_main_system():
    """Show how this integrates with the main threat detection system"""
    print("🔗 DEMO 7: Integration with Main System")
    print("-" * 50)
    
    print("🎯 Integration Points:")
    print("   ✅ Email notifications using existing ThreatAlertEmailer")
    print("   ✅ Security incidents logged to main monitoring system")
    print("   ✅ Compatible with enhanced dashboard at port 8051")
    print("   ✅ Uses same .env configuration for email settings")
    print("   ✅ Generates data compatible with anomaly detection models")
    print()
    
    print("📊 Data Flow:")
    print("   1. Login attempts → Security Monitor")
    print("   2. DDoS detection → Email alerts")
    print("   3. Security incidents → JSON logs")
    print("   4. Statistics → Dashboard integration")
    print("   5. Blocked users → Protection enforcement")
    print()

def show_final_summary():
    """Show final demonstration summary"""
    print("🎓 FINAL DEMONSTRATION SUMMARY")
    print("=" * 80)
    
    print("✅ IMPLEMENTED FEATURES:")
    print("   🔒 Login Security System with DDoS Detection")
    print("   📧 Automated Email Alerts for Security Threats")
    print("   🌐 Web Interface for Secure Authentication")
    print("   📊 Real-time Security Monitoring Dashboard")
    print("   🛡️ Automatic IP and Email Blocking")
    print("   📝 Comprehensive Security Incident Logging")
    print("   ⚡ Temporal Pattern Analysis for Attack Detection")
    print("   🛡️ Admin Account Protection (Never Blocked)")
    print("   🧹 Automatic Old Data Cleanup")
    print()
    
    print("🚨 SECURITY CAPABILITIES:")
    print("   • Detects DDoS attacks after 5 failed attempts")
    print("   • Automatically blocks suspicious emails and IPs")
    print("   • Protects admin accounts from being blocked")
    print("   • Sends real-time email alerts to administrators")
    print("   • Tracks login patterns across time windows")
    print("   • Automatically cleans old login history")
    print("   • Integrates with existing cloud monitoring system")
    print("   • Provides web dashboard for security status")
    print()
    
    print("🎯 PROJECT OBJECTIVES ACHIEVED:")
    print("   ✅ Enhanced threat detection through login monitoring")
    print("   ✅ Real-time security response automation")
    print("   ✅ Integration with cloud environment monitoring")
    print("   ✅ Temporal anomaly pattern detection")
    print("   ✅ Professional web interface for security management")
    print("   ✅ Admin account protection and data management")
    print()
    
    print("🏆 READY FOR FINAL PRESENTATION!")
    print("=" * 80)

def main():
    """Run complete demonstration"""
    try:
        print_banner()
        
        # Run security system demo
        monitor = demo_login_security()
        
        # Demo web interface
        demo_web_interface()
        
        # Show integration
        demo_integration_with_main_system()
        
        # Final summary
        show_final_summary()
        
    except KeyboardInterrupt:
        print("\n⚠️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
