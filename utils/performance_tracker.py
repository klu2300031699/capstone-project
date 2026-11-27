"""
Performance Tracker — monitors execution time and resource usage.
Provides decorators and context managers for profiling system performance.
"""

import time
import psutil
import os
from functools import wraps


class PerformanceTracker:
    """Tracks execution time and memory usage for profiling operations."""

    def __init__(self):
        self.records = []
        self.process = psutil.Process(os.getpid())

    def start(self, operation_name: str) -> dict:
        """Start tracking an operation. Returns a record dict."""
        record = {
            "operation": operation_name,
            "start_time": time.time(),
            "start_memory_mb": self.process.memory_info().rss / (1024 * 1024),
            "end_time": None,
            "end_memory_mb": None,
            "duration_seconds": None,
            "memory_delta_mb": None,
            "cpu_percent": None,
        }
        return record

    def stop(self, record: dict) -> dict:
        """Stop tracking and finalize the record."""
        record["end_time"] = time.time()
        record["end_memory_mb"] = self.process.memory_info().rss / (1024 * 1024)
        record["duration_seconds"] = round(record["end_time"] - record["start_time"], 3)
        record["memory_delta_mb"] = round(record["end_memory_mb"] - record["start_memory_mb"], 2)
        record["cpu_percent"] = psutil.cpu_percent(interval=0.1)
        self.records.append(record)
        return record

    def get_summary(self) -> list[dict]:
        """Return all recorded performance metrics."""
        return [
            {
                "Operation": r["operation"],
                "Duration (s)": r["duration_seconds"],
                "Memory Used (MB)": r["memory_delta_mb"],
                "Peak Memory (MB)": round(r["end_memory_mb"], 1) if r["end_memory_mb"] else None,
                "CPU %": r["cpu_percent"],
            }
            for r in self.records
        ]

    def reset(self):
        """Clear all recorded metrics."""
        self.records = []


class TrackOperation:
    """Context manager for tracking individual operations."""

    def __init__(self, tracker: PerformanceTracker, operation_name: str):
        self.tracker = tracker
        self.operation_name = operation_name
        self.record = None

    def __enter__(self):
        self.record = self.tracker.start(self.operation_name)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.record:
            self.tracker.stop(self.record)
        return False


def track_performance(tracker: PerformanceTracker, operation_name: str):
    """Decorator to track performance of a function."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            record = tracker.start(operation_name)
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                tracker.stop(record)
        return wrapper
    return decorator
