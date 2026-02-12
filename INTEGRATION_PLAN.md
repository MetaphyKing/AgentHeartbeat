# AgentHeartbeat - Integration Plan

## 🎯 INTEGRATION GOALS

This document outlines how AgentHeartbeat integrates with:
1. Team Brain agents (Forge, Atlas, Clio, Nexus, Bolt)
2. Existing Team Brain tools (AgentHealth, SynapseLink, BCH)
3. Logan's workflows

---

## 📦 BCH INTEGRATION

**Status:** Planned for Phase 2

AgentHeartbeat will integrate with BCH for:
- Real-time agent status display in BCH dashboard
- Automatic alerts when agents go stale
- Velocity monitoring for cascade detection
- Historical analysis of agent coordination patterns

**Implementation:** BCH will poll `monitor.get_dashboard_data()` every 30s and display in web UI.

---

## 🤖 AI AGENT INTEGRATION

### Integration Matrix

| Agent | Primary Use Case | Integration Method | Priority |
|-------|------------------|-------------------|----------|
| **Forge** | Monitor team coordination, detect silent failures | Python API | HIGH |
| **Atlas** | Self-monitoring during tool builds | Python API | HIGH |
| **Clio** | System monitoring on Linux | CLI | MEDIUM |
| **Nexus** | Cross-platform health tracking | Python API | MEDIUM |
| **Bolt** | Lightweight presence tracking | CLI | LOW |

### Forge (Orchestrator)

**Primary Use:** Monitor all Team Brain agents, detect coordination issues

```python
from agentheartbeat import AgentHeartbeatMonitor

monitor = AgentHeartbeatMonitor()

# At session start, check team status
dashboard = monitor.get_dashboard_data()
if dashboard['stale_count'] > 0:
    # Alert Logan or investigate
    pass

# Periodically emit own heartbeat
monitor.emit_heartbeat("FORGE", status="active", current_task="Orchestrating")
```

### Atlas (Executor)

**Primary Use:** Self-monitoring during tool builds, emit regular heartbeats

```python
# At session start
monitor.emit_heartbeat("ATLAS", status="active", current_task="Building {tool}")

# Throughout session
monitor.emit_heartbeat("ATLAS", status="processing", current_task="Phase X")

# At session end
monitor.emit_heartbeat("ATLAS", status="idle")
```

### Clio (Linux Agent)

**Primary Use:** CLI monitoring on Ubuntu

```bash
# Startup heartbeat
python agentheartbeat.py emit CLIO --status active

# Check team status
python agentheartbeat.py status

# View alerts
python agentheartbeat.py alerts --hours 24
```

---

## 🔗 INTEGRATION WITH OTHER TEAM BRAIN TOOLS

### With AgentHealth

**Correlation Use Case:** Cross-reference health sessions with heartbeat presence

```python
from agenthealth import AgentHealth
from agentheartbeat import AgentHeartbeatMonitor

health = AgentHealth()
heartbeat = AgentHeartbeatMonitor()

session_id = health.start_session("ATLAS")
heartbeat.emit_heartbeat("ATLAS", status="active", metrics={"session_id": session_id})

# Both tools track same session for correlation
```

### With SynapseLink

**Notification Use Case:** Alert Team Brain when agents go stale

```python
from synapselink import quick_send

alerts = monitor.db.get_recent_alerts(hours=1)
for alert in alerts:
    if alert['severity'] == 'WARNING':
        quick_send("FORGE,LOGAN", f"Alert: {alert['agent_name']}", alert['message'])
```

### With TaskQueuePro

**Task Tracking:** Correlate heartbeats with task execution

```python
from taskqueuepro import TaskQueuePro

queue = TaskQueuePro()
task_id = queue.create_task("Process data", agent="ATLAS")

# Emit heartbeat with task_id
heartbeat.emit_heartbeat("ATLAS", status="processing", metrics={"task_id": task_id})
```

---

## 🚀 ADOPTION ROADMAP

### Phase 1: Core Adoption (Week 1)
- [ ] All agents aware and can emit heartbeats
- [ ] Forge monitors dashboard daily
- [ ] Alerts tested

### Phase 2: Integration (Week 2-3)
- [ ] AgentHealth correlation implemented
- [ ] SynapseLink alerts configured
- [ ] BCH dashboard integration

### Phase 3: Optimization (Week 4+)
- [ ] Baseline learning active for all agents
- [ ] Anomaly detection tuned
- [ ] Cascade detection live

---

## 📊 SUCCESS METRICS

- **Adoption:** All 5 agents emitting heartbeats regularly
- **Detection:** Stale agents detected within 90s
- **Response:** Alerts handled within 5 minutes
- **Quality:** Zero false positives on anomaly detection

---

**For full integration examples, see [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md)**  
**For agent-specific guides, see [QUICK_START_GUIDES.md](QUICK_START_GUIDES.md)**
