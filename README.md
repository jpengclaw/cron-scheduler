# Cron Scheduler

An OpenClaw skill for creating and managing system-based cron jobs. Schedule tasks that run even when your agents aren't active.

## Overview

This skill enables OpenClaw agents to create and manage system cron jobs, allowing you to:

- Schedule tasks that persist across agent restarts
- Create recurring workflows (daily, weekly, monthly)
- Set up one-time reminders and tasks
- Manage all scheduled jobs through simple commands
- Ensure critical tasks execute at specific times

## Problem It Solves

**Without cron scheduling:**
- ❌ Tasks only run when agent is online
- ❌ No persistence across restarts
- ❌ Can't schedule future work
- ❌ No automated recurring processes

**With cron scheduling:**
- ✅ Tasks run via system cron service
- ✅ Persists when agent is offline
- ✅ Full scheduling flexibility
- ✅ Automated recurring workflows

## Installation

### Via ClawHub

```bash
clawhub install cron-scheduler
```

### Manual

```bash
git clone https://github.com/jpengclaw/cron-scheduler.git
cp -r cron-scheduler ~/.openclaw/workspace/skills/
```

## Quick Start

### Schedule a Daily Task

```python
schedule_task(
    name="daily-backup",
    command="python3 /home/user/backup.py",
    schedule="daily",
    time="02:00"
)
```

### Schedule a One-Time Task

```python
schedule_task(
    name="meeting-reminder",
    command="echo 'Meeting in 15 min' | mail user@example.com",
    schedule="at",
    at_time="2026-02-27T14:30:00Z"
)
```

### Schedule Recurring Task

```python
schedule_task(
    name="hourly-check",
    command="python3 /home/user/check.py",
    schedule="every",
    hours=1
)
```

## Usage Examples

### Content Publishing Pipeline

```python
# Publish content daily at 10 AM
schedule_task(
    name="daily-publish",
    command="python3 /home/user/publish.py",
    schedule="daily",
    time="10:00"
)

# Weekly content review
schedule_task(
    name="weekly-review",
    command="python3 /home/user/review.py",
    schedule="weekly",
    day="sunday",
    time="20:00"
)
```

### Data Collection

```python
# Collect data every 2 hours
schedule_task(
    name="data-collection",
    command="python3 /home/user/collect.py",
    schedule="every",
    hours=2
)

# Process data nightly
schedule_task(
    name="nightly-processing",
    command="python3 /home/user/process.py",
    schedule="daily",
    time="02:00"
)
```

### System Monitoring

```python
# Health check every 5 minutes
schedule_task(
    name="health-check",
    command="python3 /home/user/health.py",
    schedule="cron",
    cron_expression="*/5 * * * *"
)

# Daily status report
schedule_task(
    name="daily-report",
    command="python3 /home/user/report.py",
    schedule="daily",
    time="08:00"
)
```

## CLI Tools

### schedule_task.py

```bash
# Daily at 10:00 AM
python3 scripts/schedule_task.py \
    --name "daily-task" \
    --command "python3 /home/user/script.py" \
    --schedule daily \
    --time "10:00"

# Every 30 minutes
python3 scripts/schedule_task.py \
    --name "frequent" \
    --command "./check.sh" \
    --schedule every \
    --minutes 30

# Custom cron expression
python3 scripts/schedule_task.py \
    --name "custom" \
    --command "./task.sh" \
    --schedule cron \
    --cron-expression "0 */2 * * 1-5"
```

### list_tasks.py

```bash
# List all tasks
python3 scripts/list_tasks.py

# Filter by name
python3 scripts/list_tasks.py --filter "daily"

# JSON output
python3 scripts/list_tasks.py --json

# Verbose (show full commands)
python3 scripts/list_tasks.py --verbose
```

### remove_task.py

```bash
# Remove a task (with confirmation)
python3 scripts/remove_task.py --name "old-task"

# Remove without confirmation
python3 scripts/remove_task.py --name "old-task" --force
```

## Schedule Types

### 1. One-Time (At)

```python
schedule_task(
    name="reminder",
    command="./remind.sh",
    schedule="at",
    at_time="2026-02-27T14:30:00Z"
)
```

### 2. Recurring Every X

```python
# Every 15 minutes
schedule_task(name="check", command="./check.sh", schedule="every", minutes=15)

# Every 2 hours
schedule_task(name="hourly", command="./hourly.sh", schedule="every", hours=2)
```

### 3. Daily

```python
schedule_task(
    name="daily",
    command="./daily.sh",
    schedule="daily",
    time="08:00"
)
```

### 4. Weekly

```python
schedule_task(
    name="weekly",
    command="./weekly.sh",
    schedule="weekly",
    day="monday",
    time="09:00"
)
```

### 5. Monthly

```python
schedule_task(
    name="monthly",
    command="./monthly.sh",
    schedule="monthly",
    date=1,
    time="00:00"
)
```

### 6. Custom Cron

```python
schedule_task(
    name="custom",
    command="./custom.sh",
    schedule="cron",
    cron_expression="0 9-17 * * 1-5"
)
```

## Cron Expression Reference

Format: `minute hour day month weekday`

| Field | Range | Description |
|-------|-------|-------------|
| minute | 0-59 | Minute of hour |
| hour | 0-23 | Hour of day |
| day | 1-31 | Day of month |
| month | 1-12 | Month |
| weekday | 0-7 | Day of week (0=Sun) |

### Examples

```
* * * * *       # Every minute
0 * * * *       # Every hour
0 0 * * *       # Daily at midnight
0 0 * * 0       # Weekly on Sunday
0 0 1 * *       # Monthly on 1st
*/5 * * * *      # Every 5 minutes
0 9-17 * * 1-5  # Every hour 9-5 weekdays
```

## Best Practices

1. **Use absolute paths** in commands
2. **Test commands manually** before scheduling
3. **Use descriptive names** for tasks
4. **Log output** for debugging
5. **Set appropriate timeouts** for long tasks
6. **Document dependencies** in scripts
7. **Monitor disk space** for logs

## Security

- Tasks run with your user permissions
- Be careful with sensitive data in commands
- Use environment variables for secrets
- Validate all inputs

## Troubleshooting

### Task Not Running

```bash
# Check cron service
systemctl status cron

# Check crontab
crontab -l

# Check logs
tail /var/log/syslog | grep CRON

# Test command manually
```

### Permission Issues

```bash
# Make script executable
chmod +x /path/to/script.py

# Check file permissions
ls -la /path/to/script.py
```

## References

- [Cron Cheatsheet](references/cron-cheatsheet.md)
- [Examples](references/examples.md)
- [Troubleshooting](references/troubleshooting.md)

## License

MIT License

## Support

- Issues: https://github.com/jpengclaw/cron-scheduler/issues
