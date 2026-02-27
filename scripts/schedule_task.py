#!/usr/bin/env python3
"""
Cron Task Scheduler

Schedule tasks using system cron.

Usage:
    python3 schedule_task.py --name "daily-task" --command "./script.sh" --schedule daily --time "10:00"
    python3 schedule_task.py --name "one-time" --command "./script.sh" --schedule at --at-time "2026-02-27T14:00:00Z"
    python3 schedule_task.py --name "custom" --command "./script.sh" --schedule cron --cron-expression "*/15 * * * *"
"""

import argparse
import subprocess
import sys
from datetime import datetime, timedelta
import re

def validate_name(name):
    """Validate task name (alphanumeric, hyphens, underscores)."""
    if not re.match(r'^[a-zA-Z0-9_-]+$', name):
        raise ValueError("Task name must be alphanumeric with hyphens/underscores only")
    return name

def generate_cron_line(schedule_type, schedule_value, command, comment=None):
    """Generate a cron line based on schedule type."""
    
    if comment:
        cron_line = f"# {comment}\n"
    else:
        cron_line = ""
    
    if schedule_type == "cron":
        # Custom cron expression
        cron_line += f"{schedule_value} {command}"
    
    elif schedule_type == "at":
        # One-time schedule - convert to cron if today, else use at command
        cron_line += f"{schedule_value} {command}"
    
    elif schedule_type == "every":
        # Every X minutes/hours
        if "minute" in schedule_value:
            minutes = int(schedule_value.split()[0])
            cron_expr = f"*/{minutes} * * * *"
        elif "hour" in schedule_value:
            hours = int(schedule_value.split()[0])
            cron_expr = f"0 */{hours} * * *"
        cron_line += f"{cron_expr} {command}"
    
    elif schedule_type == "daily":
        # Daily at specific time
        time_parts = schedule_value.split(':')
        minute = time_parts[1]
        hour = time_parts[0]
        cron_line += f"{minute} {hour} * * * {command}"
    
    elif schedule_type == "weekly":
        # Weekly on specific day
        parts = schedule_value.split()
        time_parts = parts[1].split(':')
        day_map = {'monday': 1, 'tuesday': 2, 'wednesday': 3, 'thursday': 4, 
                   'friday': 5, 'saturday': 6, 'sunday': 0, 'sun': 0, 'mon': 1}
        day = day_map.get(parts[0].lower(), 1)
        minute = time_parts[1]
        hour = time_parts[0]
        cron_line += f"{minute} {hour} * * {day} {command}"
    
    elif schedule_type == "monthly":
        # Monthly on specific date
        parts = schedule_value.split()
        time_parts = parts[1].split(':')
        date = parts[0]
        minute = time_parts[1]
        hour = time_parts[0]
        cron_line += f"{minute} {hour} {date} * * {command}"
    
    else:
        raise ValueError(f"Unknown schedule type: {schedule_type}")
    
    return cron_line

def add_to_crontab(cron_line, task_name):
    """Add a cron line to the user's crontab."""
    try:
        # Get current crontab
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True
        )
        
        current_crontab = result.stdout if result.returncode == 0 else ""
        
        # Check if task already exists
        if f"# Task: {task_name}" in current_crontab:
            print(f"⚠️  Task '{task_name}' already exists. Use --force to overwrite.")
            return False
        
        # Add new task with comment
        new_crontab = current_crontab + f"\n# Task: {task_name}\n{cron_line}\n"
        
        # Install new crontab
        process = subprocess.Popen(
            ["crontab", "-"],
            stdin=subprocess.PIPE,
            text=True
        )
        process.communicate(input=new_crontab)
        
        if process.returncode == 0:
            print(f"✅ Task '{task_name}' scheduled successfully")
            print(f"   Schedule: {cron_line}")
            return True
        else:
            print(f"❌ Failed to schedule task '{task_name}'")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Schedule a task using cron")
    parser.add_argument("--name", required=True, help="Task name (unique identifier)")
    parser.add_argument("--command", required=True, help="Command to execute")
    parser.add_argument("--schedule", required=True, 
                       choices=["cron", "at", "every", "daily", "weekly", "monthly"],
                       help="Schedule type")
    parser.add_argument("--cron-expression", help="Custom cron expression (for --schedule cron)")
    parser.add_argument("--at-time", help="ISO timestamp for one-time execution (for --schedule at)")
    parser.add_argument("--time", help="Time in HH:MM format (for daily/weekly/monthly)")
    parser.add_argument("--day", help="Day of week (for weekly)")
    parser.add_argument("--date", type=int, help="Day of month (for monthly)")
    parser.add_argument("--minutes", type=int, help="Every X minutes (for every)")
    parser.add_argument("--hours", type=int, help="Every X hours (for every)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing task")
    
    args = parser.parse_args()
    
    # Validate name
    try:
        validate_name(args.name)
    except ValueError as e:
        print(f"❌ Invalid task name: {e}")
        sys.exit(1)
    
    # Build schedule value based on type
    schedule_value = None
    
    if args.schedule == "cron":
        if not args.cron_expression:
            print("❌ --cron-expression required for cron schedule type")
            sys.exit(1)
        schedule_value = args.cron_expression
    
    elif args.schedule == "at":
        if not args.at_time:
            print("❌ --at-time required for at schedule type")
            sys.exit(1)
        # Convert ISO time to cron format
        try:
            dt = datetime.fromisoformat(args.at_time.replace('Z', '+00:00'))
            schedule_value = f"{dt.minute} {dt.hour} {dt.day} {dt.month} *"
        except:
            print("❌ Invalid --at-time format. Use ISO 8601 (e.g., 2026-02-27T14:00:00Z)")
            sys.exit(1)
    
    elif args.schedule == "every":
        if args.minutes:
            schedule_value = f"{args.minutes} minute"
        elif args.hours:
            schedule_value = f"{args.hours} hour"
        else:
            print("❌ --minutes or --hours required for every schedule type")
            sys.exit(1)
    
    elif args.schedule == "daily":
        if not args.time:
            print("❌ --time required for daily schedule type")
            sys.exit(1)
        schedule_value = args.time
    
    elif args.schedule == "weekly":
        if not args.day or not args.time:
            print("❌ --day and --time required for weekly schedule type")
            sys.exit(1)
        schedule_value = f"{args.day} {args.time}"
    
    elif args.schedule == "monthly":
        if not args.date or not args.time:
            print("❌ --date and --time required for monthly schedule type")
            sys.exit(1)
        schedule_value = f"{args.date} {args.time}"
    
    # Generate cron line
    try:
        cron_line = generate_cron_line(args.schedule, schedule_value, args.command, comment=f"Task: {args.name}")
    except ValueError as e:
        print(f"❌ Error generating cron line: {e}")
        sys.exit(1)
    
    # Add to crontab
    if add_to_crontab(cron_line, args.name):
        print(f"\n📋 Task will run: {cron_line.split(chr(10))[-1]}")
        print(f"💡 View with: crontab -l | grep -A1 'Task: {args.name}'")
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
