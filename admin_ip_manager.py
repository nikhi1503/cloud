#!/usr/bin/env python3
"""
Admin IP Protection Module
Manages whitelisting of admin IPs to prevent blocking
"""

import json
from pathlib import Path

class AdminIPManager:
    def __init__(self, config_file=None):
        if config_file is None:
            config_file = Path(__file__).parent / 'admin_ips.json'
        self.config_file = Path(config_file)
        self._load_config()

    def _load_config(self):
        """Load admin IP configuration from JSON file"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        else:
            self.config = {
                'admin_ips': ['192.168.1.1'],  # Default admin IP
                'ip_ranges': ['10.0.0.0/8']    # Default internal network
            }
            self._save_config()

    def _save_config(self):
        """Save current configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, fp=f, indent=2)

    def is_admin_ip(self, ip):
        """Check if an IP is in the admin whitelist"""
        return ip in self.config['admin_ips']

    def add_admin_ip(self, ip):
        """Add an IP to the admin whitelist"""
        if ip not in self.config['admin_ips']:
            self.config['admin_ips'].append(ip)
            self._save_config()
            return True
        return False

    def remove_admin_ip(self, ip):
        """Remove an IP from the admin whitelist"""
        if ip in self.config['admin_ips']:
            self.config['admin_ips'].remove(ip)
            self._save_config()
            return True
        return False

    def list_admin_ips(self):
        """Get list of all admin IPs"""
        return self.config['admin_ips']

    def add_ip_range(self, cidr):
        """Add an IP range in CIDR notation"""
        if cidr not in self.config['ip_ranges']:
            self.config['ip_ranges'].append(cidr)
            self._save_config()
            return True
        return False

    def is_ip_whitelisted(self, ip):
        """Check if an IP is either an admin IP or in a whitelisted range"""
        if self.is_admin_ip(ip):
            return True
        
        # Check IP ranges
        try:
            from ipaddress import ip_address, ip_network
            ip_obj = ip_address(ip)
            return any(ip_obj in ip_network(net) for net in self.config['ip_ranges'])
        except:
            return False
