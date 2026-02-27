#!/usr/bin/env python3
"""
List Scheduled Cron Tasks

List all tasks scheduled through the cron scheduler.

Usage:
    python3 list_tasks.py
    python3 list_tasks.py --filter "daily"
    python3 list_tasks.py --json
"""

import argparse
import subprocess
import json
import re
from datetime import datetime

def parse_crontab():
    """Parse crontab and extract scheduled tasks."""
    try:
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            return []
        
        crontab_content = result.stdout
        tasks = []
        current_task = None
        
        for line in crontab_content.split('\n'):
            line = line.strip()
            
            # Skip empty lines and pure comments
            if not line or line.startswith('#') and 'Task:' not in line:
                continue
            
            # Check for task comment
            if 'Task:' in line:
                task_name = line.split('Task:')[1].strip()
                current_task = {
                    'name': task_name,
                    'schedule': None,
                    'command': None,
                    'line': None
                }
            
            # Check for cron line (starts with number or *)
            elif current_task and (line[0].isdigit() or line[0] == '*' or line[0] == '@'):
                # Parse cron line
                parts = line.split()
                if len(parts) >= 6:
                    cron_schedule = ' '.join(parts[:5])
                    command = ' '.join(parts[5:])
                    
                    current_task['schedule'] = cron_schedule
                    current_task['command'] = command
                    current_task['line'] = line
                    
                    tasks.append(current_task)
                    current_task = None
        
        return tasks
        
    except Exception as e:
        print(f"❌ Error reading crontab: {e}")
        return []

def format_schedule(schedule):
    """Format cron schedule to human readable."""
    parts = schedule.split()
    if len(parts) != 5:
        return schedule
    
    minute, hour, day, month, weekday = parts
    
    # Check for common patterns
    if schedule == "0 * * * *":
        return "Every hour"
    elif schedule == "0 0 * * *":
        return "Daily at midnight"
    elif schedule == "0 0 * * 0":
        return "Weekly on Sunday"
    elif schedule == "0 0 1 * *":
        return "Monthly on 1st"
    elif schedule == "* * * * *":
        return "Every minute"
    elif schedule.startswith("*/"):
        # Every X minutes
        interval = minute.replace("*/", "")
        return f"Every {interval} minutes"
    elif hour != "*" and minute != "*":
        time_str = f"{hour}:{minute}"
        if day == "*" and month == "*" and weekday == "*":
            return f"Daily at {time_str}"
        elif weekday != "*":
            days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
            day_names = [days[int(d)] for d in weekday.split(",") if d.isdigit()]
            return f"Weekly on {', '.join(day_names)} at {time_str}"
    
    return schedule

def main():
    parser = argparse.ArgumentParser(description="List scheduled cron tasks")
    parser.add_argument("--filter", help="Filter by task name pattern")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show full command")
    
    args = parser.parse_args()
    
    tasks = parse_crontab()
    
    # Filter if requested
    if args.filter:
        tasks = [t for t in tasks if args.filter.lower() in t['name'].lower()]
    
    if not tasks:
        print("No scheduled tasks found.")
        return
    
    if args.json:
        print(json.dumps(tasks, indent=2))
    else:
        print(f"\n📋 Scheduled Tasks ({len(tasks)} total):\n")
        print(f"{'Name':<30} {'Schedule':<25} {'Command Preview':<40}")
        print("=" * 95)
        
        for task in tasks:
            name = task['name'][:28]
            schedule = format_schedule(task['schedule'])[:23]
            
            if args.verbose:
                command = task['command'][:38]
            else:
                # Truncate command for display
                cmd = task['command']
                if len(cmd) > 37:
                    command = cmd[:34] + "..."
                else:
                    command = cmd
            
            print(f"{name:<30} {schedule:<25} {command:<40}")
        
        print("\n💡 Tip: Use --verbose to see full commands")
        print("💡 Tip: Use --json for machine-readable output")

if __name__ == "__main__":
    main()
