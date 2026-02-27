---
name: cron-scheduler
description: |
  Create and manage system-based cron jobs for scheduling tasks that run even when agents aren't active.
  Use when: (1) Scheduling recurring tasks, (2) Setting up automated workflows, (3) Creating timers and reminders,
  (4) Managing background jobs, (5) Ensuring tasks execute at specific times regardless of agent state.
  Enables persistent task scheduling through system cron.
---

# Cron Scheduler

A skill for OpenClaw that enables agents to create and manage system-based cron jobs. This allows scheduling tasks that will execute at specific times even when the agent is not running.

## The Problem

**Without cron scheduling:**
- Tasks only run when agent is active
- No persistence across agent restarts
- Can't schedule future tasks
- No automated recurring workflows

**With cron scheduling:**
- Tasks run at scheduled times via system cron
- Persists even when agent is offline
- Full cron expression support
- Recurring and one-time jobs

## Core Concepts

### What is System Cron?

System cron is a time-based job scheduler in Unix-like operating systems. It runs jobs (scripts, commands) at specified times/dates automatically.

### How This Skill Uses Cron

```
User Request → Agent → Creates Cron Job → System Cron Service
                                                  ↓
Scheduled Time Arrives → Cron Executes → Runs Script/Command
                                                  ↓
Result Logged → Optionally Notifies User
```

## Quick Start

### Schedule a One-Time Task

```python
# Schedule task to run in 30 minutes
schedule_task(
    name="publish-article",
    command="python3 /home/user/scripts/publish.py",
    schedule="at",
    at_time="2026-02-27T14:30:00Z"
)
```

### Schedule a Recurring Task

```python
# Run daily at 10:00 AM
schedule_task(
    name="daily-research",
    command="python3 /home/user/scripts/research.py",
    schedule="daily",
    time="10:00"
)
```

### Schedule with Cron Expression

```python
# Every 2 hours
schedule_task(
    name="frequent-check",
    command="python3 /home/user/scripts/check.py",
    schedule="cron",
    cron_expression="0 */2 * * *"
)
```

## Features

### 1. One-Time Scheduling (At)

Schedule a task to run once at a specific time:

```python
schedule_task(
    name="reminder-meeting",
    command="echo 'Meeting in 15 minutes' | mail user@example.com",
    schedule="at",
    at_time="2026-02-27T09:45:00Z"
)
```

### 2. Recurring Schedules

Common recurring patterns:

```python
# Every minute
schedule_task(name="check", command="./check.sh", schedule="every", minutes=1)

# Every hour
schedule_task(name="hourly", command="./hourly.sh", schedule="every", hours=1)

# Daily at specific time
schedule_task(name="daily", command="./daily.sh", schedule="daily", time="08:00")

# Weekly on specific day
schedule_task(name="weekly", command="./weekly.sh", schedule="weekly", day="monday", time="09:00")

# Monthly on specific date
schedule_task(name="monthly", command="./monthly.sh", schedule="monthly", date=1, time="00:00")
```

### 3. Custom Cron Expressions

Full cron expression support:

```python
# Every 15 minutes
schedule_task(
    name="quarterly",
    command="./quarterly.sh",
    schedule="cron",
    cron_expression="*/15 * * * *"
)

# Every weekday at 9 AM
schedule_task(
    name="weekdays",
    command="./weekday.sh",
    schedule="cron",
    cron_expression="0 9 * * 1-5"
)

# First day of month at midnight
schedule_task(
    name="monthly-report",
    command="./report.sh",
    schedule="cron",
    cron_expression="0 0 1 * *"
)
```

## Task Management

### List All Scheduled Tasks

```python
tasks = list_tasks()
for task in tasks:
    print(f"{task['name']}: {task['schedule']} → {task['command']}")
```

### Remove a Task

```python
remove_task(name="old-task")
```

### Update a Task

```python
update_task(
    name="daily-task",
    new_schedule="daily",
    new_time="11:00"
)
```

### Get Task Details

```python
details = get_task(name="daily-task")
print(f"Next run: {details['next_run']}")
print(f"Last run: {details['last_run']}")
```

## Advanced Usage

### Task with Environment Variables

```python
schedule_task(
    name="api-check",
    command="python3 /home/user/check_api.py",
    schedule="every",
    minutes=30,
    env_vars={
        "API_KEY": "secret123",
        "ENDPOINT": "https://api.example.com"
    }
)
```

### Task with Logging

```python
schedule_task(
    name="backup",
    command="python3 /home/user/backup.py",
    schedule="daily",
    time="02:00",
    log_file="/var/log/backup.log",
    on_error_notify=True
)
```

### Conditional Task Execution

```python
schedule_task(
    name="conditional",
    command="python3 /home/user/task.py",
    schedule="cron",
    cron_expression="0 * * * *",
    condition="test -f /tmp/run_flag"
)
```

## Cron Expression Reference

### Format: `minute hour day month weekday`

| Field | Values | Description |
|-------|--------|-------------|
| minute | 0-59 | Minute of hour |
| hour | 0-23 | Hour of day |
| day | 1-31 | Day of month |
| month | 1-12 | Month of year |
| weekday | 0-7 | Day of week (0=Sun, 7=Sun) |

### Special Characters

| Character | Meaning |
|-----------|---------|
| `*` | Any value |
| `,` | Value list separator |
| `-` | Range of values |
| `/` | Step values |
| `@reboot` | At system startup |

### Examples

```
* * * * *       # Every minute
0 * * * *       # Every hour
0 0 * * *       # Daily at midnight
0 0 * * 0       # Weekly on Sunday
0 0 1 * *       # Monthly on 1st
*/5 * * * *      # Every 5 minutes
0 9-17 * * 1-5  # Every hour 9-5 on weekdays
```

## Scripts

### schedule_task.py

Main script for creating cron jobs:

```bash
python3 scripts/schedule_task.py \
    --name "daily-backup" \
    --command "python3 /home/user/backup.py" \
    --schedule "daily" \
    --time "02:00"
```

### list_tasks.py

List all scheduled tasks:

```bash
python3 scripts/list_tasks.py
```

### remove_task.py

Remove a scheduled task:

```bash
python3 scripts/remove_task.py --name "old-task"
```

## Configuration

### Required Permissions

The skill requires permission to edit the user's crontab:

```bash
# Usually automatic, but verify:
crontab -l
```

### Log Directory

Default log location: `~/.openclaw/workspace/logs/cron/`

Configure in `~/.openclaw/config.json`:

```json
{
  "cron_scheduler": {
    "log_directory": "/var/log/openclaw-cron",
    "default_user": "exedev",
    "max_tasks": 100
  }
}
```

## Use Cases

### 1. Content Publishing Pipeline

```python
# Schedule daily content creation
schedule_task(
    name="daily-content",
    command="python3 /home/user/publish_daily.py",
    schedule="daily",
    time="10:00"
)

# Schedule weekly review
schedule_task(
    name="weekly-review",
    command="python3 /home/user/review.py",
    schedule="weekly",
    day="sunday",
    time="20:00"
)
```

### 2. Data Collection

```python
# Collect data every hour
schedule_task(
    name="hourly-collection",
    command="python3 /home/user/collect.py",
    schedule="every",
    hours=1
)

# Process data nightly
schedule_task(
    name="nightly-processing",
    command="python3 /home/user/process.py",
    schedule="daily",
    time="02:00"
)
```

### 3. Monitoring and Alerts

```python
# Check system health every 5 minutes
schedule_task(
    name="health-check",
    command="python3 /home/user/health_check.py",
    schedule="cron",
    cron_expression="*/5 * * * *"
)

# Daily status report
schedule_task(
    name="daily-report",
    command="python3 /home/user/report.py | mail admin@example.com",
    schedule="daily",
    time="08:00"
)
```

### 4. Maintenance Tasks

```python
# Weekly cleanup
schedule_task(
    name="weekly-cleanup",
    command="python3 /home/user/cleanup.py",
    schedule="weekly",
    day="sunday",
    time="03:00"
)

# Monthly backup
schedule_task(
    name="monthly-backup",
    command="python3 /home/user/backup.py",
    schedule="monthly",
    date=1,
    time="01:00"
)
```

## Best Practices

1. **Use descriptive names**: Task names should clearly indicate purpose
2. **Log everything**: Always specify log files for debugging
3. **Handle errors**: Use `on_error_notify` for critical tasks
4. **Test first**: Test commands manually before scheduling
5. **Document dependencies**: Note any required environment setup
6. **Monitor disk space**: Log files can grow large
7. **Use absolute paths**: Avoid relative paths in commands
8. **Set appropriate timeouts**: Long-running tasks need timeouts

## Security Considerations

- Cron jobs run with user's permissions
- Be careful with sensitive data in commands
- Use environment variables for secrets
- Validate all inputs
- Log security-relevant events

## Troubleshooting

### Task Not Running

1. Check cron service: `systemctl status cron`
2. Check crontab: `crontab -l`
3. Check logs: `tail /var/log/syslog | grep CRON`
4. Test command manually

### Permission Denied

1. Verify file permissions
2. Check user crontab ownership
3. Ensure script is executable

### Wrong Time

1. Check system timezone: `timedatectl`
2. Cron uses system time by default
3. Specify timezone in script if needed

## References

- [references/cron-cheatsheet.md](references/cron-cheatsheet.md) - Quick reference
- [references/examples.md](references/examples.md) - More examples
- [references/troubleshooting.md](references/troubleshooting.md) - Common issues

## License

MIT License
