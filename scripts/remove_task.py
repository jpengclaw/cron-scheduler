#!/usr/bin/env python3
"""
Remove Scheduled Cron Task

Remove a task scheduled through the cron scheduler.

Usage:
    python3 remove_task.py --name "task-name"
    python3 remove_task.py --name "task-name" --force
"""

import argparse
import subprocess
import sys

def remove_from_crontab(task_name, force=False):
    """Remove a task from the user's crontab."""
    try:
        # Get current crontab
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            print("❌ No crontab found or error reading crontab")
            return False
        
        current_crontab = result.stdout
        
        # Check if task exists
        task_marker = f"# Task: {task_name}"
        if task_marker not in current_crontab:
            print(f"⚠️  Task '{task_name}' not found in crontab")
            return False
        
        # Split crontab into lines
        lines = current_crontab.split('\n')
        new_lines = []
        skip_next = False
        removed = False
        
        for i, line in enumerate(lines):
            if skip_next:
                skip_next = False
                continue
            
            # Check if this is the task comment
            if task_marker in line:
                # Skip this line (the comment)
                # And skip the next line (the cron entry)
                skip_next = True
                removed = True
                continue
            
            new_lines.append(line)
        
        if not removed:
            print(f"❌ Failed to remove task '{task_name}'")
            return False
        
        # Confirm removal unless --force
        if not force:
            confirm = input(f"Remove task '{task_name}'? (y/n): ")
            if confirm.lower() != 'y':
                print("Cancelled")
                return False
        
        # Install new crontab
        new_crontab = '\n'.join(new_lines)
        
        process = subprocess.Popen(
            ["crontab", "-"],
            stdin=subprocess.PIPE,
            text=True
        )
        process.communicate(input=new_crontab)
        
        if process.returncode == 0:
            print(f"✅ Task '{task_name}' removed successfully")
            return True
        else:
            print(f"❌ Failed to remove task '{task_name}'")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Remove a scheduled cron task")
    parser.add_argument("--name", required=True, help="Task name to remove")
    parser.add_argument("--force", "-f", action="store_true", 
                       help="Skip confirmation prompt")
    
    args = parser.parse_args()
    
    if remove_from_crontab(args.name, args.force):
        print(f"\n💡 Verify with: python3 list_tasks.py")
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
