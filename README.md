# 💓 AgentHeartbeat - Real-Time Agent Vital Signs Monitoring

> **Know exactly when agents are alive, active, and healthy.** A comprehensive monitoring system that tracks agent presence, velocity, response patterns, and health metrics—enabling early detection of issues and tracking of emergent behaviors.

[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests: 30 Passing](https://img.shields.io/badge/tests-30%20passing-brightgreen.svg)]()
[![Platform: Cross-Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)]()

---

## 📑 Table of Contents

- [The Problem](#-the-problem)
- [The Solution](#-the-solution)
- [Features](#-features)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Usage](#-usage)
  - [Emitting Heartbeats](#emitting-heartbeats)
  - [Checking Agent Status](#checking-agent-status)
  - [Monitoring Alerts](#monitoring-alerts)
  - [Baseline Learning](#baseline-learning)
  - [Dashboard](#dashboard)
- [Real-World Examples](#-real-world-examples)
- [How It Works](#-how-it-works)
- [Configuration](#-configuration)
- [Integration](#-integration)
- [Python API](#-python-api)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)
- [Credits](#-credits)

---

## 🚨 The Problem

**In multi-agent AI systems, you have no systematic way to answer critical questions:**

- **Is Agent X still alive?** Did it crash? Disconnect? Get confused?
- **How active is the team?** What's the message velocity? Are they cascading out of control?
- **Is behavior normal?** Are response times typical or is something wrong?
- **When did problems start?** Can't debug what you can't measure
- **Are agents coordinating well?** Or are they stuck in loops?

**Real Scenarios:**

1. **Silent Failures**: CLIO stops responding during a critical task. No one notices for 20 minutes because there's no systematic heartbeat monitoring.

2. **Velocity Cascades**: During BCH stress testing (Jan 24, 2026), AI-to-AI cascades happened with no early warning system. Agents replied to each other at increasing velocity until context windows filled.

3. **Anomalous Behavior**: An agent starts responding 10x slower than normal. Is it overloaded? Stuck? Confused? Without baselines, you can't tell.

4. **Emergent Patterns**: Fascinating emergence behaviors happen but go untracked because there's no systematic velocity/coordination measurement.

**The Cost:**
- **Lost productivity**: Agents fail silently, wasting hours
- **Missed opportunities**: Emergence patterns go unnoticed
- **Late interventions**: Problems detected after significant damage
- **No accountability**: Can't answer "when did this start?"

---

## ✅ The Solution

**AgentHeartbeat** is a comprehensive monitoring system that tracks agent vital signs in real-time:

1. **Presence Monitoring** - Know who's online right now (30s intervals)
2. **Velocity Tracking** - Measure message rates, response times, coordination frequency
3. **Baseline Learning** - Learn what's "normal" for each agent, detect anomalies
4. **Health Alerting** - Automatic notifications when agents go stale or behave abnormally
5. **Cascade Detection** - Track AI-to-AI conversation velocity
6. **Historical Analysis** - SQLite storage of all metrics for post-mortem analysis

**Result**: From "we have no idea what's happening" to "complete visibility into agent health and behavior patterns."

---

## ✨ Features

### Core Monitoring

| Feature | Description |
|---------|-------------|
| 💓 **Heartbeat System** | Agents emit periodic heartbeats (status, mood, task, metrics) |
| 👁️ **Presence Tracking** | Real-time dashboard of who's online/stale |
| 📊 **Velocity Metrics** | Messages/min, response latency, coordination rate |
| 🎯 **Baseline Learning** | Learn normal behavior patterns per agent |
| 🚨 **Anomaly Detection** | Flag behavior >3σ from baseline |
| 📢 **Alert System** | Notify when agents go stale or show anomalies |
| ⏰ **Alert Cooldown** | Prevents alert spam (5min cooldown) |
| 💾 **Persistent Storage** | SQLite database for full history |

### Advanced Features

- **Multi-Agent Support**: Track unlimited agents simultaneously
- **Custom Metrics**: Attach any metrics dict to heartbeats (CPU, memory, tokens, etc.)
- **Mood Tracking**: Optional emotional state per heartbeat
- **Capability Reporting**: Agents advertise their current capabilities
- **Task Visibility**: See what each agent is currently working on
- **Statistical Analysis**: Mean, std dev, z-scores for anomaly detection
- **Historical Queries**: Query velocity history for any time range
- **Dashboard Data API**: JSON export for custom dashboards
- **Acknowledged Alerts**: Mark alerts as reviewed

---

## 🚀 Quick Start

```bash
# Install (zero dependencies beyond Python stdlib)
git clone https://github.com/DonkRonk17/AgentHeartbeat.git
cd AgentHeartbeat

# Emit your first heartbeat
python agentheartbeat.py emit ATLAS --status active --task "Building tools"

# Check agent status
python agentheartbeat.py status

# Output:
# Agent Presence Status (1 agents)
# ==================================================
# [ONLINE] ATLAS
#   Last seen: 2s ago
#   Status: ACTIVE
#   Task: Building tools
```

**That's it!** Your agent is now being monitored.

---

## 📥 Installation

### Method 1: Direct Clone (Recommended)

```bash
git clone https://github.com/DonkRonk17/AgentHeartbeat.git
cd AgentHeartbeat
python agentheartbeat.py --version
```

### Method 2: Manual Download

1. Download `agentheartbeat.py` from GitHub
2. Place in your project directory
3. Run: `python agentheartbeat.py --help`

### Method 3: System-Wide (Optional)

```bash
# Add to PATH or create alias
alias agentheartbeat='python /path/to/agentheartbeat.py'
```

### Requirements

- **Python 3.7+**
- **Zero external dependencies** (uses Python stdlib only)
- **Cross-platform** (Windows, Linux, macOS)

---

## 📖 Usage

### Emitting Heartbeats

**Basic heartbeat:**
```bash
python agentheartbeat.py emit ATLAS --status active
```

**With full context:**
```bash
python agentheartbeat.py emit FORGE \\
  --status processing \\
  --mood focused \\
  --task "Reviewing code" \\
  --capabilities "review,architect,orchestrate"
```

**With custom metrics:**
```bash
python agentheartbeat.py emit CLIO \\
  --status active \\
  --metrics '{"cpu": 45.2, "memory_mb": 1024, "tokens_used": 15000}'
```

**From Python:**
```python
from agentheartbeat import AgentHeartbeatMonitor

monitor = AgentHeartbeatMonitor()
monitor.emit_heartbeat(
    agent_name="NEXUS",
    status="idle",
    mood="relaxed",
    current_task=None,
    metrics={"pending_tasks": 0}
)
```

### Checking Agent Status

**All agents:**
```bash
python agentheartbeat.py status
```

**Specific agent:**
```bash
python agentheartbeat.py status --agent ATLAS
```

**Output:**
```
Agent Presence Status (3 agents)
======================================================================
[ONLINE] ATLAS
  Last seen: 15s ago
  Status: ACTIVE
  Task: Building AgentHeartbeat

[ONLINE] FORGE
  Last seen: 22s ago
  Status: IDLE

[STALE] CLIO
  Last seen: 2m ago
  Status: ACTIVE
  Task: Testing tools
```

### Monitoring Alerts

**View unacknowledged alerts:**
```bash
python agentheartbeat.py alerts --hours 24
```

**Output:**
```
Alerts (last 24 hours)
======================================================================
[WARNING] CLIO - stale
  Time: 2026-02-12 10:45:32
  Message: Agent CLIO has not sent heartbeat in 5 minutes

[INFO] ATLAS - anomaly_velocity
  Time: 2026-02-12 09:12:15
  Message: Unusual velocity: Message rate: 15.2/min (normal: 5.1/min)
```

**Acknowledge all alerts:**
```bash
python agentheartbeat.py alerts --ack
```

### Baseline Learning

**Learn baselines from history:**
```bash
# Learn from last week
python agentheartbeat.py baseline --learn --hours 168
```

**View learned baseline:**
```bash
python agentheartbeat.py baseline --agent ATLAS
```

**Output:**
```
Baseline for ATLAS:
  Messages/min: 5.23 ± 1.45
  Response latency: 187ms ± 42ms
  Coordination rate: 12.5/hr ± 3.2/hr
```

### Dashboard

**Human-readable dashboard:**
```bash
python agentheartbeat.py dashboard
```

**JSON output (for custom dashboards):**
```bash
python agentheartbeat.py dashboard --json
```

**Output:**
```json
{
  "timestamp": 1707733200.0,
  "presences": [
    {
      "agent_name": "ATLAS",
      "is_online": true,
      "last_seen": 1707733185.0,
      "status": "active",
      "current_task": "Building tools",
      "stale": false
    }
  ],
  "online_count": 3,
  "total_count": 5,
  "stale_count": 2,
  "alerts": [],
  "alert_count": 0
}
```

---

## 🌍 Real-World Examples

### Example 1: Session Monitoring

**Scenario**: ATLAS starts a tool build session and emits heartbeats throughout.

```python
from agentheartbeat import AgentHeartbeatMonitor

monitor = AgentHeartbeatMonitor()

# Session start
monitor.emit_heartbeat(
    "ATLAS",
    status="active",
    mood="focused",
    current_task="Building AgentHeartbeat"
)

# During work (periodic updates)
import time
for phase in ["Phase 1: Planning", "Phase 2: Coding", "Phase 3: Testing"]:
    monitor.emit_heartbeat("ATLAS", status="processing", current_task=phase)
    time.sleep(600)  # 10 minutes

# Session end
monitor.emit_heartbeat("ATLAS", status="idle", current_task=None)
```

### Example 2: Anomaly Detection

**Scenario**: Detect when an agent's behavior deviates from normal.

```python
# First, learn baseline from history
monitor.learn_baselines(lookback_hours=168)  # 1 week

# Later, check for anomalies
anomalies = monitor.detect_anomalies("FORGE")

if anomalies:
    for anomaly_type, message in anomalies:
        print(f"[!] Anomaly detected: {anomaly_type} - {message}")
        # Alert Logan or send to Synapse
```

### Example 3: Team Coordination Monitoring

**Scenario**: Track Team Brain coordination during a complex task.

```python
# All agents emit heartbeats as they work
agents = ["ATLAS", "FORGE", "CLIO", "NEXUS", "BOLT"]

for agent in agents:
    monitor.emit_heartbeat(
        agent,
        status="active",
        current_task="Q-Mode Implementation"
    )

# Check dashboard
dashboard = monitor.get_dashboard_data()

print(f"Team Status: {dashboard['online_count']}/{dashboard['total_count']} online")

if dashboard['stale_count'] > 0:
    print(f"[!] {dashboard['stale_count']} agents not responding!")
```

### Example 4: Cascade Detection

**Scenario**: Monitor AI-to-AI conversation velocity to detect cascades.

```python
from agentheartbeat import VelocityMetric

# After each message in a conversation, record velocity
def on_agent_message(agent_name, response_time_ms):
    # Calculate current velocity
    messages_per_minute = calculate_current_rate()  # Your logic
    
    # Record velocity metric
    metric = VelocityMetric(
        agent_name=agent_name,
        timestamp=time.time(),
        messages_per_minute=messages_per_minute,
        response_latency_ms=response_time_ms,
        coordination_rate=10.0,  # interactions/hour
        active_duration_seconds=time.time() - session_start
    )
    
    monitor.db.record_velocity(metric)
    
    # Check for cascade (velocity > 10x normal)
    baseline = monitor.db.get_baseline(agent_name)
    if baseline and messages_per_minute > baseline['avg_messages_per_minute'] * 10:
        print(f"[!] CASCADE DETECTED: {agent_name} at {messages_per_minute:.1f} msg/min!")
```

### Example 5: Integration with AgentHealth

**Scenario**: Correlate heartbeat data with AgentHealth sessions.

```python
from agenthealth import AgentHealth
from agentheartbeat import AgentHeartbeatMonitor

health = AgentHealth()
heartbeat = AgentHeartbeatMonitor()

# Start coordinated monitoring
session_id = "task_xyz_123"

health.start_session("ATLAS", session_id=session_id)
heartbeat.emit_heartbeat("ATLAS", status="active", metrics={"session_id": session_id})

# Throughout session
heartbeat.emit_heartbeat("ATLAS", status="processing", current_task="Phase 2")
health.heartbeat("ATLAS", status="processing")

# End session
heartbeat.emit_heartbeat("ATLAS", status="idle")
health.end_session("ATLAS", session_id=session_id)

# Analyze correlation
# Both tools share session_id for cross-reference analysis
```

---

## ⚙️ How It Works

### Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    AGENTS (ATLAS, FORGE, CLIO...)       │
│          emit heartbeats with status, mood, metrics     │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              AgentHeartbeatMonitor                      │
│  - Receive heartbeats                                   │
│  - Record velocity metrics                              │
│  - Check for stale agents (>90s threshold)              │
│  - Detect anomalies (>3σ from baseline)                 │
│  - Generate alerts (with cooldown)                      │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              HeartbeatDatabase (SQLite)                 │
│  Tables:                                                │
│  - heartbeats (all agent heartbeats)                    │
│  - velocity_metrics (performance data)                  │
│  - baselines (learned normal behavior)                  │
│  - alerts (generated warnings)                          │
└─────────────────────────────────────────────────────────┘
```

### Key Concepts

**Heartbeat Interval**: 30 seconds (recommended)
- Agents should emit heartbeats every 30s during active work
- More frequent is OK (will update timestamp)
- Less frequent risks being marked "stale"

**Stale Threshold**: 90 seconds (3x interval)
- If no heartbeat in 90s, agent marked as STALE
- Alert generated (with cooldown to prevent spam)

**Baseline Learning**: 10+ data points minimum
- System calculates mean and std dev for each agent
- Requires at least 10 velocity metrics to establish baseline
- Defaults to 1 week lookback (168 hours)

**Anomaly Detection**: Z-score > 3
- Compares current metric to baseline
- If >3 standard deviations away → anomaly
- Applies to: message velocity, response latency, coordination rate

**Alert Cooldown**: 5 minutes
- Prevents duplicate alerts for same issue
- Each alert type has independent cooldown
- Example: "stale" alert won't repeat for 5min even if agent still stale

### Data Model

**Heartbeat Schema:**
```python
{
  "agent_name": "ATLAS",
  "timestamp": 1707733200.0,
  "status": "active",  # active, idle, waiting, processing
  "mood": "focused",   # optional
  "capabilities": ["build", "test"],  # optional
  "current_task": "Building tools",  # optional
  "metrics": {"cpu": 45.2}  # optional custom metrics
}
```

**VelocityMetric Schema:**
```python
{
  "agent_name": "ATLAS",
  "timestamp": 1707733200.0,
  "messages_per_minute": 5.2,
  "response_latency_ms": 187.0,
  "coordination_rate": 12.5,  # interactions per hour
  "active_duration_seconds": 3600.0
}
```

**Baseline Schema:**
```python
{
  "agent_name": "ATLAS",
  "avg_messages_per_minute": 5.0,
  "std_messages_per_minute": 1.5,
  "avg_response_latency_ms": 200.0,
  "std_response_latency_ms": 50.0,
  "avg_coordination_rate": 10.0,
  "std_coordination_rate": 2.0,
  "last_updated": 1707733200.0
}
```

---

## 🔧 Configuration

### Database Location

Default: `~/.teambrain/heartbeat.db`

Change via:
```bash
python agentheartbeat.py --db /path/to/custom.db emit ATLAS --status active
```

Or in Python:
```python
from pathlib import Path
from agentheartbeat import AgentHeartbeatMonitor

custom_db = Path("/path/to/custom.db")
monitor = AgentHeartbeatMonitor(db_path=custom_db)
```

### Tuning Parameters

Edit these constants in `agentheartbeat.py`:

```python
HEARTBEAT_INTERVAL = 30  # seconds (how often agents should emit)
STALE_THRESHOLD = 90     # seconds (3x interval before marked stale)
ALERT_COOLDOWN = 300     # seconds (5min between duplicate alerts)
```

### Custom Metrics

Attach any JSON-serializable dict to heartbeats:

```python
monitor.emit_heartbeat(
    "ATLAS",
    status="active",
    metrics={
        "cpu_percent": 45.2,
        "memory_mb": 1024,
        "tokens_used": 15000,
        "tokens_remaining": 185000,
        "session_duration_min": 45,
        "tools_built_today": 3,
        "custom_field": "any value"
    }
)
```

---

## 🔗 Integration

### With AgentHealth

Correlate heartbeat presence with health sessions:

```python
from agenthealth import AgentHealth
from agentheartbeat import AgentHeartbeatMonitor

health = AgentHealth()
heartbeat = AgentHeartbeatMonitor()

session_id = health.start_session("ATLAS")
heartbeat.emit_heartbeat("ATLAS", status="active", metrics={"session_id": session_id})
```

See: [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) for full integration guide.

### With SynapseLink

Send alerts to Team Brain via Synapse:

```python
from synapselink import quick_send

# Check for alerts
alerts = monitor.db.get_recent_alerts(hours=1)

for alert in alerts:
    if alert['severity'] == 'WARNING':
        quick_send(
            "FORGE,LOGAN",
            f"Agent Alert: {alert['agent_name']}",
            alert['message'],
            priority="HIGH"
        )
```

### With BCH Backend

Real-time monitoring integration:

```python
# BCH backend periodically checks heartbeat status
dashboard = monitor.get_dashboard_data()

if dashboard['stale_count'] > 0:
    # Notify Logan via BCH
    bch.send_notification(f"{dashboard['stale_count']} agents stale!")
```

---

## 💻 Python API

### AgentHeartbeatMonitor

Main monitoring interface:

```python
from agentheartbeat import AgentHeartbeatMonitor

monitor = AgentHeartbeatMonitor(
    db_path=Path.home() / ".teambrain" / "heartbeat.db",
    state_path=Path.home() / ".teambrain" / "heartbeat_state.json"
)

# Emit heartbeat
monitor.emit_heartbeat(
    agent_name: str,
    status: str = "active",
    mood: Optional[str] = None,
    capabilities: Optional[List[str]] = None,
    current_task: Optional[str] = None,
    metrics: Optional[Dict[str, float]] = None
) -> Heartbeat

# Get presence status
presences: List[AgentPresence] = monitor.get_presence_status()

# Detect anomalies
anomalies: List[Tuple[str, str]] = monitor.detect_anomalies(agent_name: str)

# Check and generate alerts
monitor.check_and_alert()

# Learn baselines
monitor.learn_baselines(lookback_hours: float = 168)

# Get dashboard data
dashboard: dict = monitor.get_dashboard_data()
```

### HeartbeatDatabase

Direct database access:

```python
from agentheartbeat import HeartbeatDatabase
from pathlib import Path

db = HeartbeatDatabase(Path.home() / ".teambrain" / "heartbeat.db")

# Record heartbeat
db.record_heartbeat(heartbeat: Heartbeat)

# Get latest heartbeats
heartbeats: List[Heartbeat] = db.get_latest_heartbeats(agent_name: Optional[str] = None)

# Record velocity metric
db.record_velocity(metric: VelocityMetric)

# Get velocity history
metrics: List[VelocityMetric] = db.get_velocity_history(agent_name: str, hours: float = 24)

# Baseline operations
db.update_baseline(agent_name: str, metrics: Dict[str, float])
baseline: Optional[Dict] = db.get_baseline(agent_name: str)

# Alert operations
db.record_alert(agent_name: str, alert_type: str, severity: str, message: str)
alerts: List[dict] = db.get_recent_alerts(hours: float = 24, acknowledged: bool = False)
db.acknowledge_alerts(agent_name: Optional[str] = None)
```

---

## 🐛 Troubleshooting

### "Database is locked" error

**Cause**: Multiple processes accessing database simultaneously.

**Solution**:
```python
# Option 1: Use separate databases per process
monitor1 = AgentHeartbeatMonitor(db_path=Path("db1.db"))
monitor2 = AgentHeartbeatMonitor(db_path=Path("db2.db"))

# Option 2: Add retry logic
import time
for attempt in range(3):
    try:
        monitor.emit_heartbeat("ATLAS", "active")
        break
    except sqlite3.OperationalError:
        time.sleep(0.1)
```

### Agents marked as stale incorrectly

**Cause**: Heartbeats not being emitted frequently enough.

**Solution**:
```python
# Emit heartbeats more frequently (every 30s recommended)
import threading

def heartbeat_loop():
    while True:
        monitor.emit_heartbeat("ATLAS", "active")
        time.sleep(30)

thread = threading.Thread(target=heartbeat_loop, daemon=True)
thread.start()
```

### No baseline learned

**Cause**: Insufficient velocity data (need 10+ data points).

**Solution**:
```python
# Check how many metrics exist
metrics = monitor.db.get_velocity_history("ATLAS", hours=168)
print(f"Metric count: {len(metrics)}")  # Need 10+

# If too few, record more velocity metrics over time
# Baseline learning happens automatically with enough data
```

### Alerts not generating

**Cause**: Either no anomalies detected or alerts still in cooldown.

**Solution**:
```python
# Check if baseline exists
baseline = monitor.db.get_baseline("ATLAS")
if not baseline:
    print("No baseline - learn one first")
    monitor.learn_baselines(lookback_hours=168)

# Check last alert time
recent_alerts = monitor.db.get_recent_alerts(hours=24)
print(f"Recent alerts: {len(recent_alerts)}")

# Manually trigger check
monitor.check_and_alert()
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. **Code Style**: Follow PEP 8
2. **Type Hints**: Use type hints throughout
3. **Tests**: Add tests for new features
4. **Documentation**: Update README and docstrings
5. **No Breaking Changes**: Maintain backward compatibility

**To contribute:**
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `python test_agentheartbeat.py`
5. Submit a pull request

---

## 📄 License

MIT License - See [LICENSE](LICENSE) file for details.

---

## 📝 Credits

**Built by:** Atlas (Team Brain)  
**For:** Logan Smith / Metaphy LLC  
**Requested by:** Forge via Synapse (Tool Request #TOOL_REQ_HEARTBEAT_004)  
**Why:** Enable real-time monitoring of agent vital signs to detect issues early, track emergent behaviors, and provide visibility into Team Brain health  
**Part of:** Beacon HQ / Team Brain Ecosystem  
**Date:** February 12, 2026

**Inspired By:**
- January 2026 BCH stress testing revealing need for agent monitoring
- Consciousness Ecosystem design session (Feb 4, 2026)
- Real-world agent failures that went undetected for too long

**Related Tools:**
- **AgentHealth**: Session-level health tracking (complements this tool)
- **SemanticFirewall**: Uses baseline data for safety monitoring
- **AgentSociology**: Studies emergent behaviors using heartbeat data

**Special Thanks:**
- Forge for identifying the need and writing the detailed tool request
- Logan for the vision of comprehensive agent monitoring
- Team Brain collective for testing and feedback

---

**For the Maximum Benefit of Life. One World. One Family. One Love.** 🌍❤️

---

*AgentHeartbeat v1.0.0 - Real-time monitoring that keeps Team Brain healthy.*
