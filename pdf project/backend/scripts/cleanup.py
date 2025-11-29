#!/usr/bin/env python3
"""
Cleanup script to remove old files (older than 24 hours)
Run as a cron job or scheduled task
"""
import os
import time
from pathlib import Path
from datetime import datetime, timedelta

STORAGE_PATH = Path(os.getenv("STORAGE_PATH", "./storage"))
CLEANUP_AGE_HOURS = int(os.getenv("CLEANUP_AGE_HOURS", "24"))


def cleanup_old_files():
    """Remove files older than CLEANUP_AGE_HOURS"""
    cutoff_time = time.time() - (CLEANUP_AGE_HOURS * 3600)
    deleted_count = 0
    
    # Clean up uploads, results, and audio directories
    for dir_name in ["uploads", "results", "audio"]:
        dir_path = STORAGE_PATH / dir_name
        if not dir_path.exists():
            continue
        
        for file_path in dir_path.iterdir():
            if file_path.is_file():
                file_age = file_path.stat().st_mtime
                if file_age < cutoff_time:
                    try:
                        file_path.unlink()
                        deleted_count += 1
                        print(f"Deleted: {file_path}")
                    except Exception as e:
                        print(f"Error deleting {file_path}: {e}")
    
    print(f"Cleanup complete. Deleted {deleted_count} files.")
    return deleted_count


if __name__ == "__main__":
    cleanup_old_files()

