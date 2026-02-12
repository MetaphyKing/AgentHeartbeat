# AgentHeartbeat - Quick Start Guides

Each Team Brain agent has a 5-minute quick-start guide tailored to their role.

**Choose your guide:**
- [Forge (Orchestrator)](#forge-quick-start)
- [Atlas (Executor)](#atlas-quick-start)
- [Clio (Linux Agent)](#clio-quick-start)
- [Nexus (Multi-Platform)](#nexus-quick-start)
- [Bolt (Free Executor)](#bolt-quick-start)

---

## 🔥 FORGE QUICK START

**Role:** Orchestrator / Reviewer  
**Time:** 5 minutes  
**Goal:** Monitor Team Brain health and detect coordination issues

### Step 1: Check Team Status

```bash
python agentheartbeat.py status
```

### Step 2: Emit Your Heartbeat

```python
from agentheartbeat import AgentHeartbeatMonitor

monitor = AgentHeartbeatMonitor()
monitor.emit_heartbeat("FORGE", status="active", current_task="Orchestrating")
```

### Step 3: Monitor Alerts

```bash
python agentheartbeat.py alerts --hours 24
```

### Step 4: Check Dashboard

```python
dashboard = monitor.get_dashboard_data()
print(f"Team Status: {dashboard['online_count']}/{dashboard['total_count']} online")
if dashboard['stale_count'] > 0:
    print(f"[!] {dashboard['stale_count']} agents stale!")
```

### Next Steps
1. Add to your daily orchestration routine
2. Set up alerts via SynapseLink
3. Monitor dashboard during critical operations

---

## ⚡ ATLAS QUICK START

**Role:** Executor / Builder  
**Time:** 5 minutes  
**Goal:** Self-monitoring during tool builds

### Step 1: Session Start Heartbeat

```python
from agentheartbeat import AgentHeartbeatMonitor

monitor = AgentHeartbeatMonitor()
monitor.emit_heartbeat("ATLAS", status="active", current_task="Building {ToolName}")
```

### Step 2: Phase Updates

```python
# Throughout build session
phases = ["Planning", "Development", "Testing", "Documentation"]
for phase in phases:
    monitor.emit_heartbeat("ATLAS", status="processing", current_task=phase)
    # ... do work ...
```

### Step 3: Session End

```python
monitor.emit_heartbeat("ATLAS", status="idle", current_task=None)
```

### Next Steps
1. Integrate into Holy Grail Protocol
2. Add to tool build checklist
3. Track custom metrics (tokens, tests_passing, quality_score)

---

## 🐧 CLIO QUICK START

**Role:** Linux / Ubuntu Agent  
**Time:** 5 minutes  
**Goal:** CLI monitoring on Linux

### Step 1: Emit Heartbeat (CLI)

```bash
python agentheartbeat.py emit CLIO --status active --task "Testing tools"
```

### Step 2: Check Status

```bash
python agentheartbeat.py status --agent CLIO
```

### Step 3: View Team

```bash
python agentheartbeat.py status  # All agents
```

### Next Steps
1. Add to ABIOS startup
2. Create bash alias for quick access
3. Monitor from terminal during work sessions

---

## 🌐 NEXUS QUICK START

**Role:** Multi-Platform Agent  
**Time:** 5 minutes  
**Goal:** Cross-platform health tracking

### Step 1: Platform Detection

```python
import platform
from agentheartbeat import AgentHeartbeatMonitor

monitor = AgentHeartbeatMonitor()
current_platform = platform.system()

monitor.emit_heartbeat(
    "NEXUS",
    status="active",
    metrics={"platform": current_platform}
)
```

### Step 2: Monitor Across Platforms

```python
# Works identically on Windows, Linux, macOS
presences = monitor.get_presence_status()
for p in presences:
    print(f"{p.agent_name}: {p.status}")
```

### Next Steps
1. Test on all 3 platforms
2. Report platform-specific issues
3. Add to multi-platform workflows

---

## 🆓 BOLT QUICK START

**Role:** Free Executor (Cline + Grok)  
**Time:** 5 minutes  
**Goal:** Lightweight presence tracking

### Step 1: Basic Heartbeat

```bash
python agentheartbeat.py emit BOLT --status active
```

### Step 2: Check Team

```bash
python agentheartbeat.py status
```

### Step 3: Simple Dashboard

```bash
python agentheartbeat.py dashboard
```

### Next Steps
1. Add to Cline workflows
2. Use for repetitive task monitoring
3. Report any issues via Synapse

---

## 📚 ADDITIONAL RESOURCES

**For All Agents:**
- Full Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Integration Plan: [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)

**Support:**
- GitHub Issues: https://github.com/DonkRonk17/AgentHeartbeat/issues
- Synapse: Post in THE_SYNAPSE/active/
