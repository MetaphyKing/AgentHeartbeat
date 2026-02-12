# AgentHeartbeat - Usage Examples

Comprehensive examples showing how to use AgentHeartbeat in real-world scenarios.

Quick navigation:
- [Example 1: First Heartbeat](#example-1-first-heartbeat)
- [Example 2: Session Monitoring](#example-2-session-monitoring)
- [Example 3: Team Coordination](#example-3-team-coordination)
- [Example 4: Anomaly Detection](#example-4-anomaly-detection)
- [Example 5: Cascade Detection](#example-5-cascade-detection)
- [Example 6: Integration with AgentHealth](#example-6-integration-with-agenthealth)
- [Example 7: Integration with SynapseLink](#example-7-integration-with-synapselink)
- [Example 8: Custom Metrics](#example-8-custom-metrics)
- [Example 9: Baseline Learning](#example-9-baseline-learning)
- [Example 10: Dashboard Monitoring](#example-10-dashboard-monitoring)
- [Example 11: Alert Management](#example-11-alert-management)
- [Example 12: Long-Running Background Monitor](#example-12-long-running-background-monitor)

---

## Example 1: First Heartbeat

**Scenario:** You're an AI agent starting work and want to announce your presence.

**Steps:**
```bash
# Emit a basic heartbeat
python agentheartbeat.py emit ATLAS --status active

# Check if it was recorded
python agentheartbeat.py status --agent ATLAS
```

**Expected Output:**
```
[OK] Heartbeat emitted for ATLAS

Agent Presence Status (1 agents)
======================================================================
[ONLINE] ATLAS
  Last seen: 2s ago
  Status: ACTIVE
```

**What You Learned:**
- How to emit a basic heartbeat
- How to check agent status
- Agents are marked ONLINE when heartbeats are recent

---

## Example 2: Session Monitoring

**Scenario:** ATLAS is building a tool and wants to track presence throughout the session.

**Python Code:**
```python
from agentheartbeat import AgentHeartbeatMonitor
import time

monitor = AgentHeartbeatMonitor()

# Session start
print("[*] Starting tool build session")
monitor.emit_heartbeat(
    "ATLAS",
    status="active",
    mood="focused",
    current_task="Building AgentHeartbeat v1.0"
)

# Work phases
phases = [
    "Phase 1: Planning",
    "Phase 2: Core Development",
    "Phase 3: Testing",
    "Phase 4: Documentation",
    "Phase 5: Deployment"
]

for phase in phases:
    print(f"[*] {phase}")
    monitor.emit_heartbeat(
        "ATLAS",
        status="processing",
        current_task=phase
    )
    
    # Simulate work (in real usage, this is actual work time)
    time.sleep(5)  # Shortened for example

# Session end
print("[*] Session complete!")
monitor.emit_heartbeat("ATLAS", status="idle", current_task=None)

# Show final status
presences = monitor.get_presence_status()
for p in presences:
    if p.agent_name == "ATLAS":
        print(f"\nFinal Status: {p.status}")
        print(f"Task: {p.current_task or 'None'}")
```

**Expected Output:**
```
[*] Starting tool build session
[*] Phase 1: Planning
[*] Phase 2: Core Development
[*] Phase 3: Testing
[*] Phase 4: Documentation
[*] Phase 5: Deployment
[*] Session complete!

Final Status: idle
Task: None
```

**What You Learned:**
- How to track a complete work session
- How to update task status throughout
- How to mark session end (status=idle, task=None)

---

## Example 3: Team Coordination

**Scenario:** Multiple Team Brain agents working together on a project.

**Python Code:**
```python
from agentheartbeat import AgentHeartbeatMonitor

monitor = AgentHeartbeatMonitor()

# All agents announce presence
team = {
    "ATLAS": {"status": "processing", "task": "Building core system"},
    "FORGE": {"status": "active", "task": "Code review"},
    "CLIO": {"status": "active", "task": "Testing on Linux"},
    "NEXUS": {"status": "idle", "task": None},
    "BOLT": {"status": "waiting", "task": "Awaiting API key"}
}

for agent, info in team.items():
    monitor.emit_heartbeat(
        agent,
        status=info["status"],
        current_task=info["task"]
    )

# Check team dashboard
dashboard = monitor.get_dashboard_data()

print("Team Brain Coordination Status")
print("=" * 60)
print(f"Online: {dashboard['online_count']}/{dashboard['total_count']}")
print(f"Stale: {dashboard['stale_count']}")
print(f"Alerts: {dashboard['alert_count']}\n")

print("Agent Details:")
for presence in dashboard['presences']:
    status = "[ONLINE]" if presence['is_online'] else "[STALE]"
    task = f" - {presence['current_task']}" if presence['current_task'] else ""
    print(f"  {status} {presence['agent_name']}: {presence['status']}{task}")
```

**Expected Output:**
```
Team Brain Coordination Status
============================================================
Online: 5/5
Stale: 0
Alerts: 0

Agent Details:
  [ONLINE] ATLAS: processing - Building core system
  [ONLINE] FORGE: active - Code review
  [ONLINE] CLIO: active - Testing on Linux
  [ONLINE] NEXUS: idle
  [ONLINE] BOLT: waiting - Awaiting API key
```

**What You Learned:**
- How to monitor multiple agents simultaneously
- How to use dashboard data for team overview
- How to interpret different agent statuses

---

## Example 4: Anomaly Detection

**Scenario:** Detect when an agent's behavior deviates from normal patterns.

**Python Code:**
```python
from agentheartbeat import AgentHeartbeatMonitor, VelocityMetric
import time

monitor = AgentHeartbeatMonitor()

# First, establish baseline (in real usage, this happens over time)
# For demo, we'll create historical data
print("[*] Creating velocity history...")

for i in range(50):
    # Normal behavior: 5 messages/min, 200ms response time
    metric = VelocityMetric(
        agent_name="FORGE",
        timestamp=time.time() - (i * 600),  # 10min intervals
        messages_per_minute=5.0 + (i % 3) * 0.5,  # 5-6.5 range
        response_latency_ms=200.0 + (i % 5) * 10,  # 200-240ms
        coordination_rate=10.0,
        active_duration_seconds=3600.0
    )
    monitor.db.record_velocity(metric)

# Learn baseline
print("[*] Learning baseline behavior...")
monitor.learn_baselines(lookback_hours=24)

# Show baseline
baseline = monitor.db.get_baseline("FORGE")
print(f"\nBaseline for FORGE:")
print(f"  Messages/min: {baseline['avg_messages_per_minute']:.2f} ± {baseline['std_messages_per_minute']:.2f}")
print(f"  Response: {baseline['avg_response_latency_ms']:.0f}ms ± {baseline['std_response_latency_ms']:.0f}ms")

# Now simulate anomalous behavior
print("\n[!] FORGE suddenly starts behaving abnormally...")
anomalous_metric = VelocityMetric(
    agent_name="FORGE",
    timestamp=time.time(),
    messages_per_minute=25.0,  # 5x normal!
    response_latency_ms=200.0,
    coordination_rate=10.0,
    active_duration_seconds=3600.0
)
monitor.db.record_velocity(anomalous_metric)

# Detect anomaly
anomalies = monitor.detect_anomalies("FORGE")
if anomalies:
    print("\n[ALERT] Anomalies detected:")
    for anomaly_type, message in anomalies:
        print(f"  Type: {anomaly_type}")
        print(f"  Message: {message}")
else:
    print("\n[OK] No anomalies detected")
```

**Expected Output:**
```
[*] Creating velocity history...
[*] Learning baseline behavior...

Baseline for FORGE:
  Messages/min: 5.50 ± 0.87
  Response: 220ms ± 15ms

[!] FORGE suddenly starts behaving abnormally...

[ALERT] Anomalies detected:
  Type: velocity
  Message: Message rate: 25.0/min (normal: 5.5/min)
```

**What You Learned:**
- How to establish behavioral baselines
- How to detect anomalies automatically
- How z-score thresholds (>3σ) flag unusual behavior

---

## Example 5: Cascade Detection

**Scenario:** Monitor AI-to-AI conversation velocity to detect cascades.

**Python Code:**
```python
from agentheartbeat import AgentHeartbeatMonitor, VelocityMetric
import time

monitor = AgentHeartbeatMonitor()

# Simulate a conversation that cascades
agents = ["GPT5", "GEMINI", "OPUS"]

print("Simulating AI-to-AI conversation...\n")

for round_num in range(1, 11):
    # Each round, agents respond faster (cascade building)
    velocity_multiplier = 1 + (round_num * 0.5)  # 1x, 1.5x, 2x, ... 5.5x
    
    print(f"Round {round_num}: Velocity {velocity_multiplier:.1f}x normal")
    
    for agent in agents:
        # Calculate current velocity
        messages_per_min = 5.0 * velocity_multiplier
        response_time = 200.0 / velocity_multiplier
        
        # Record velocity
        metric = VelocityMetric(
            agent_name=agent,
            timestamp=time.time(),
            messages_per_minute=messages_per_min,
            response_latency_ms=response_time,
            coordination_rate=10.0 * velocity_multiplier,
            active_duration_seconds=300.0
        )
        monitor.db.record_velocity(metric)
        
        print(f"  {agent}: {messages_per_min:.1f} msg/min, {response_time:.0f}ms latency")
    
    # Check if cascade threshold exceeded (>10x normal)
    if velocity_multiplier > 10:
        print("\n[!] CASCADE DETECTED! Intervention recommended.")
        break
    
    time.sleep(0.5)  # Short delay for demo
```

**Expected Output:**
```
Simulating AI-to-AI conversation...

Round 1: Velocity 1.5x normal
  GPT5: 7.5 msg/min, 133ms latency
  GEMINI: 7.5 msg/min, 133ms latency
  OPUS: 7.5 msg/min, 133ms latency
Round 2: Velocity 2.0x normal
  GPT5: 10.0 msg/min, 100ms latency
  GEMINI: 10.0 msg/min, 100ms latency
  OPUS: 10.0 msg/min, 100ms latency
Round 3: Velocity 2.5x normal
  GPT5: 12.5 msg/min, 80ms latency
  GEMINI: 12.5 msg/min, 80ms latency
  OPUS: 12.5 msg/min, 80ms latency
...
```

**What You Learned:**
- How to track conversation velocity in real-time
- How to detect cascade patterns
- How to set intervention thresholds

---

## Example 6: Integration with AgentHealth

**Scenario:** Correlate AgentHeartbeat with AgentHealth for comprehensive monitoring.

**Python Code:**
```python
from agenthealth import AgentHealth
from agentheartbeat import AgentHeartbeatMonitor
import time

health = AgentHealth()
heartbeat = AgentHeartbeatMonitor()

# Start coordinated monitoring
session_id = "tool_build_session_123"

print(f"[*] Starting session {session_id}")

# Start health session
health.start_session("ATLAS", session_id=session_id)

# Start heartbeat monitoring
heartbeat.emit_heartbeat(
    "ATLAS",
    status="active",
    current_task="Building ToolX",
    metrics={"session_id": session_id}
)

# Simulate work with both systems tracking
for i in range(5):
    print(f"[*] Work phase {i+1}/5")
    
    # Update health
    health.heartbeat("ATLAS", status="processing")
    
    # Update heartbeat
    heartbeat.emit_heartbeat(
        "ATLAS",
        status="processing",
        current_task=f"Phase {i+1}/5"
    )
    
    time.sleep(2)

# End both sessions
print("[*] Session complete")
health.end_session("ATLAS", session_id=session_id, status="success")
heartbeat.emit_heartbeat("ATLAS", status="idle", current_task=None)

print(f"\n[OK] Session {session_id} tracked by both systems")
print("Use session_id for cross-reference analysis")
```

**Expected Output:**
```
[*] Starting session tool_build_session_123
[*] Work phase 1/5
[*] Work phase 2/5
[*] Work phase 3/5
[*] Work phase 4/5
[*] Work phase 5/5
[*] Session complete

[OK] Session tool_build_session_123 tracked by both systems
Use session_id for cross-reference analysis
```

**What You Learned:**
- How to coordinate AgentHealth and AgentHeartbeat
- How to use session_id for cross-referencing
- When to use each tool (Health=sessions, Heartbeat=real-time presence)

---

## Example 7: Integration with SynapseLink

**Scenario:** Send heartbeat alerts to Team Brain via Synapse.

**Python Code:**
```python
from agentheartbeat import AgentHeartbeatMonitor
from synapselink import quick_send

monitor = AgentHeartbeatMonitor()

# Check for critical alerts
alerts = monitor.db.get_recent_alerts(hours=1, acknowledged=False)

if alerts:
    print(f"[*] Found {len(alerts)} unacknowledged alerts")
    
    for alert in alerts:
        # Only notify on WARNING or CRITICAL
        if alert['severity'] in ['WARNING', 'CRITICAL']:
            print(f"[!] Sending alert to Team Brain: {alert['agent_name']}")
            
            quick_send(
                "FORGE,LOGAN",
                f"Agent Alert: {alert['agent_name']} - {alert['alert_type']}",
                f"Severity: {alert['severity']}\\n"
                f"Message: {alert['message']}\\n"
                f"Time: {alert['timestamp']}",
                priority="HIGH"
            )
    
    # Acknowledge alerts after sending
    monitor.db.acknowledge_alerts()
    print("[OK] All alerts sent and acknowledged")
else:
    print("[OK] No alerts to send")
```

**Expected Output:**
```
[*] Found 2 unacknowledged alerts
[!] Sending alert to Team Brain: CLIO
[!] Sending alert to Team Brain: NEXUS
[OK] All alerts sent and acknowledged
```

**What You Learned:**
- How to integrate with SynapseLink for team notifications
- How to filter alerts by severity
- How to acknowledge alerts after handling

---

## Example 8: Custom Metrics

**Scenario:** Track custom performance metrics like CPU, memory, tokens.

**Python Code:**
```python
from agentheartbeat import AgentHeartbeatMonitor
import psutil  # Requires: pip install psutil (optional)

monitor = AgentHeartbeatMonitor()

# Get system metrics
cpu_percent = psutil.cpu_percent(interval=1)
memory = psutil.virtual_memory()
memory_mb = memory.used / (1024 * 1024)

# Emit heartbeat with custom metrics
monitor.emit_heartbeat(
    "ATLAS",
    status="active",
    current_task="Monitoring system",
    metrics={
        "cpu_percent": cpu_percent,
        "memory_mb": memory_mb,
        "memory_percent": memory.percent,
        "tokens_used": 15000,
        "tokens_remaining": 185000,
        "session_duration_min": 45,
        "tools_built_today": 3,
        "tests_passing": 30,
        "code_quality_score": 99
    }
)

print("[OK] Heartbeat emitted with custom metrics")
print(f"  CPU: {cpu_percent}%")
print(f"  Memory: {memory_mb:.0f}MB ({memory.percent}%)")
print(f"  Tokens: 15000 used, 185000 remaining")
```

**Expected Output:**
```
[OK] Heartbeat emitted with custom metrics
  CPU: 12.5%
  Memory: 1024MB (35.2%)
  Tokens: 15000 used, 185000 remaining
```

**What You Learned:**
- How to attach custom metrics to heartbeats
- What kinds of metrics are useful (CPU, memory, tokens, progress)
- Metrics persist in database for historical analysis

---

## Example 9: Baseline Learning

**Scenario:** Learn normal behavior patterns over time.

**CLI:**
```bash
# Learn baselines from last week
python agentheartbeat.py baseline --learn --hours 168

# View learned baseline for specific agent
python agentheartbeat.py baseline --agent ATLAS

# Learn from shorter period (last 24 hours)
python agentheartbeat.py baseline --learn --hours 24 --agent FORGE
```

**Python:**
```python
from agentheartbeat import AgentHeartbeatMonitor

monitor = AgentHeartbeatMonitor()

# Learn baselines for all agents (last week)
print("[*] Learning baselines from last 168 hours...")
monitor.learn_baselines(lookback_hours=168)

# Check what was learned
agents = ["ATLAS", "FORGE", "CLIO"]
for agent in agents:
    baseline = monitor.db.get_baseline(agent)
    if baseline:
        print(f"\n{agent}:")
        print(f"  Messages/min: {baseline['avg_messages_per_minute']:.2f} ± {baseline['std_messages_per_minute']:.2f}")
        print(f"  Response: {baseline['avg_response_latency_ms']:.0f}ms ± {baseline['std_response_latency_ms']:.0f}ms")
        print(f"  Coordination: {baseline['avg_coordination_rate']:.1f}/hr ± {baseline['std_coordination_rate']:.1f}/hr")
    else:
        print(f"\n{agent}: No baseline (insufficient data)")
```

**Expected Output:**
```
[*] Learning baselines from last 168 hours...

ATLAS:
  Messages/min: 5.23 ± 1.45
  Response: 187ms ± 42ms
  Coordination: 12.5/hr ± 3.2/hr

FORGE:
  Messages/min: 3.87 ± 0.92
  Response: 210ms ± 38ms
  Coordination: 8.3/hr ± 2.1/hr

CLIO: No baseline (insufficient data)
```

**What You Learned:**
- How to learn baselines from historical data
- Minimum data requirements (10+ velocity metrics)
- What baseline statistics mean

---

## Example 10: Dashboard Monitoring

**Scenario:** Build a real-time monitoring dashboard.

**Python Code:**
```python
from agentheartbeat import AgentHeartbeatMonitor
import time
import json

monitor = AgentHeartbeatMonitor()

def display_dashboard():
    """Display real-time dashboard."""
    dashboard = monitor.get_dashboard_data()
    
    # Clear screen (platform-specific)
    print("\033[2J\033[H")  # ANSI escape for clear
    
    print("=" * 70)
    print("AGENT HEARTBEAT DASHBOARD")
    print("=" * 70)
    print(f"Refreshed: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Summary
    print(f"Online: {dashboard['online_count']}/{dashboard['total_count']}")
    
    if dashboard['stale_count'] > 0:
        print(f"[!] Stale: {dashboard['stale_count']}")
    
    if dashboard['alert_count'] > 0:
        print(f"[!] Alerts: {dashboard['alert_count']}")
    
    print()
    print("Agent Status:")
    print("-" * 70)
    
    # Agent details
    for presence in dashboard['presences']:
        status = "[ONLINE]" if presence['is_online'] else "[STALE] "
        age_seconds = time.time() - presence['last_seen']
        
        if age_seconds < 60:
            age = f"{int(age_seconds)}s ago"
        elif age_seconds < 3600:
            age = f"{int(age_seconds/60)}m ago"
        else:
            age = f"{int(age_seconds/3600)}h ago"
        
        task = f" - {presence['current_task']}" if presence['current_task'] else ""
        
        print(f"  {status} {presence['agent_name']:10s} {presence['status']:12s} (seen {age}){task}")

# Run dashboard loop
print("[*] Starting dashboard (Ctrl+C to exit)")
try:
    while True:
        display_dashboard()
        time.sleep(5)  # Refresh every 5 seconds
except KeyboardInterrupt:
    print("\n[*] Dashboard stopped")
```

**Expected Output:**
```
======================================================================
AGENT HEARTBEAT DASHBOARD
======================================================================
Refreshed: 2026-02-12 14:32:15

Online: 4/5
[!] Stale: 1

Agent Status:
----------------------------------------------------------------------
  [ONLINE] ATLAS      active       (seen 12s ago) - Building tools
  [ONLINE] FORGE      idle         (seen 25s ago)
  [STALE]  CLIO       active       (seen 3m ago) - Testing
  [ONLINE] NEXUS      processing   (seen 8s ago) - Code review
  [ONLINE] BOLT       waiting      (seen 45s ago)
```

**What You Learned:**
- How to build a real-time monitoring dashboard
- How to format time-ago displays
- How to refresh dashboards in a loop

---

## Example 11: Alert Management

**Scenario:** Comprehensive alert handling workflow.

**Python Code:**
```python
from agentheartbeat import AgentHeartbeatMonitor
from datetime import datetime

monitor = AgentHeartbeatMonitor()

# Trigger alert check
monitor.check_and_alert()

# Get all unacknowledged alerts
alerts = monitor.db.get_recent_alerts(hours=24, acknowledged=False)

if not alerts:
    print("[OK] No alerts")
else:
    print(f"[!] {len(alerts)} unacknowledged alerts\n")
    
    # Group alerts by severity
    by_severity = {}
    for alert in alerts:
        severity = alert['severity']
        if severity not in by_severity:
            by_severity[severity] = []
        by_severity[severity].append(alert)
    
    # Display by severity (CRITICAL first)
    for severity in ['CRITICAL', 'WARNING', 'INFO']:
        if severity in by_severity:
            print(f"\n{severity} Alerts ({len(by_severity[severity])}):")
            print("-" * 60)
            
            for alert in by_severity[severity]:
                timestamp = datetime.fromtimestamp(alert['timestamp'])
                print(f"  {alert['agent_name']} - {alert['alert_type']}")
                print(f"    {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"    {alert['message']}")
    
    # Acknowledge all
    print("\n[*] Acknowledging all alerts...")
    monitor.db.acknowledge_alerts()
    print("[OK] Done")
```

**Expected Output:**
```
[!] 3 unacknowledged alerts

WARNING Alerts (2):
------------------------------------------------------------
  CLIO - stale
    2026-02-12 13:15:42
    Agent CLIO has not sent heartbeat in 5 minutes
  NEXUS - stale
    2026-02-12 13:18:33
    Agent NEXUS has not sent heartbeat in 6 minutes

INFO Alerts (1):
------------------------------------------------------------
  ATLAS - anomaly_velocity
    2026-02-12 12:45:12
    Unusual velocity: Message rate: 15.2/min (normal: 5.1/min)

[*] Acknowledging all alerts...
[OK] Done
```

**What You Learned:**
- How to check for alerts systematically
- How to group alerts by severity
- How to acknowledge alerts after handling

---

## Example 12: Long-Running Background Monitor

**Scenario:** Run a background process that continuously monitors agents.

**Python Code (save as `monitor_daemon.py`):**
```python
#!/usr/bin/env python3
"""
Background monitoring daemon for AgentHeartbeat.

Runs continuously and:
- Checks for stale agents
- Detects anomalies
- Generates alerts
- Sends notifications

Usage: python monitor_daemon.py
"""

from agentheartbeat import AgentHeartbeatMonitor
import time
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('heartbeat_monitor.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def main():
    logger.info("Starting AgentHeartbeat monitor daemon")
    
    monitor = AgentHeartbeatMonitor()
    
    # Learn initial baselines
    logger.info("Learning baselines from history...")
    monitor.learn_baselines(lookback_hours=168)
    
    check_interval = 30  # seconds
    baseline_update_interval = 3600  # 1 hour
    last_baseline_update = time.time()
    
    try:
        while True:
            # Check for issues
            monitor.check_and_alert()
            
            # Get dashboard for logging
            dashboard = monitor.get_dashboard_data()
            
            if dashboard['stale_count'] > 0:
                logger.warning(f"{dashboard['stale_count']} agents stale")
            
            if dashboard['alert_count'] > 0:
                logger.warning(f"{dashboard['alert_count']} unacknowledged alerts")
                
                # Get and log alerts
                alerts = monitor.db.get_recent_alerts(hours=1, acknowledged=False)
                for alert in alerts:
                    logger.warning(f"Alert: {alert['agent_name']} - {alert['message']}")
            
            # Update baselines periodically
            if time.time() - last_baseline_update > baseline_update_interval:
                logger.info("Updating baselines...")
                monitor.learn_baselines(lookback_hours=24)
                last_baseline_update = time.time()
            
            # Wait before next check
            time.sleep(check_interval)
            
    except KeyboardInterrupt:
        logger.info("Monitor daemon stopped by user")
    except Exception as e:
        logger.error(f"Monitor daemon crashed: {e}", exc_info=True)

if __name__ == "__main__":
    main()
```

**Run:**
```bash
python monitor_daemon.py

# Output (logs to both console and file):
# 2026-02-12 14:30:00 [INFO] Starting AgentHeartbeat monitor daemon
# 2026-02-12 14:30:00 [INFO] Learning baselines from history...
# 2026-02-12 14:30:05 [WARNING] 1 agents stale
# 2026-02-12 14:30:05 [WARNING] Alert: CLIO - Agent CLIO has not sent heartbeat in 5 minutes
# ...
```

**What You Learned:**
- How to create a long-running monitoring daemon
- How to log monitoring events
- How to update baselines periodically
- How to handle crashes gracefully

---

**That's all 12 examples!** You now know how to:
✅ Emit heartbeats and check status
✅ Monitor sessions and teams
✅ Detect anomalies and cascades
✅ Integrate with other Team Brain tools
✅ Track custom metrics
✅ Learn behavioral baselines
✅ Build real-time dashboards
✅ Manage alerts
✅ Run background monitoring

For more information, see [README.md](README.md) and [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md).
