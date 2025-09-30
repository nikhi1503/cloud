#!/usr/bin/env python3
"""
GCP Time Formatter Helper
Ensures correct timestamp formats for GCP API calls
"""

from datetime import datetime, timezone
from google.protobuf.timestamp_pb2 import Timestamp
from google.protobuf.duration_pb2 import Duration

class GCPTimeFormatter:
    @staticmethod
    def to_rfc3339(dt):
        """Convert datetime to RFC3339 format required by GCP"""
        if not dt.tzinfo:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.isoformat()
    
    @staticmethod
    def to_timestamp_proto(dt):
        """Convert datetime to Protobuf Timestamp"""
        ts = Timestamp()
        ts.FromDatetime(dt)
        return ts
    
    @staticmethod
    def duration_to_proto(seconds):
        """Convert seconds to Protobuf Duration"""
        duration = Duration()
        duration.seconds = int(seconds)
        duration.nanos = int((seconds - int(seconds)) * 1e9)
        return duration
    
    @staticmethod
    def format_interval(start_time, end_time=None):
        """Format time interval for GCP monitoring"""
        if not end_time:
            end_time = datetime.now(timezone.utc)
            
        if not start_time.tzinfo:
            start_time = start_time.replace(tzinfo=timezone.utc)
        if not end_time.tzinfo:
            end_time = end_time.replace(tzinfo=timezone.utc)
            
        return {
            'start_time': GCPTimeFormatter.to_timestamp_proto(start_time),
            'end_time': GCPTimeFormatter.to_timestamp_proto(end_time)
        }
