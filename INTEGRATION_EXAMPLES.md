# AgentHeartbeat - Integration Examples

Copy-paste-ready code examples for common integration patterns.

## 📚 TABLE OF CONTENTS

1. [Pattern 1: AgentHeartbeat + AgentHealth](#pattern-1-agentheartbeat--agenthealth)
2. [Pattern 2: AgentHeartbeat + SynapseLink](#pattern-2-agentheartbeat--synapselink)
3. [Pattern 3: AgentHeartbeat + TaskQueuePro](#pattern-3-agentheartbeat--taskqueuepro)
4. [Pattern 4: AgentHeartbeat + SessionReplay](#pattern-4-agentheartbeat--sessionreplay)
5. [Pattern 5: Multi-Tool Workflow](#pattern-5-multi-tool-workflow)

---

## Pattern 1: AgentHeartbeat + AgentHealth

**Use Case:** Correlate heartbeat presence with health sessions

```python
from agenthealth import AgentHealth
from agentheartbeat import AgentHeartbeatMonitor

health = AgentHealth()
heartbeat = AgentHeartbeatMonitor()

# Start coordinated monitoring
session_id = "task_xyz_123"

health.start_session("ATLAS", session_id=session_id)
heartbeat.emit_heartbeat(
    "ATLAS",
    status="active",
    metrics={"session_id": session_id}
)

try:
    # Do work
    result = perform_task()
    
    # Update both systems
    health.heartbeat("ATLAS", status="processing")
    heartbeat.emit_heartbeat("ATLAS", status="processing")
    
finally:
    health.end_session("ATLAS", session_id=session_id)
    heartbeat.emit_heartbeat("ATLAS", status="idle")
```

**Result:** Correlated health and heartbeat data for analysis

---

## Pattern 2: AgentHeartbeat + SynapseLink

**Use Case:** Notify Team Brain when agents go stale

```python
from synapselink import quick_send
from agentheartbeat import AgentHeartbeatMonitor

monitor = AgentHeartbeatMonitor()

# Check for alerts
monitor.check_and_alert()
alerts = monitor.db.get_recent_alerts(hours=1, acknowledged=False)

for alert in alerts:
    if alert['severity'] in ['WARNING', 'CRITICAL']:
        quick_send(
            "FORGE,LOGAN",
            f"Agent Alert: {alert['agent_name']}",
            f"Type: {alert['alert_type']}\\n"
            f"Message: {alert['message']}",
            priority="HIGH"
        )

# Acknowledge after sending
monitor.db.acknowledge_alerts()
```

**Result:** Team stays informed without manual status checks

---

## Pattern 3: AgentHeartbeat + TaskQueuePro

**Use Case:** Track heartbeats alongside task execution

```python
from taskqueuepro import TaskQueuePro
from agentheartbeat import AgentHeartbeatMonitor

queue = TaskQueuePro()
heartbeat = AgentHeartbeatMonitor()

# Create task
task_id = queue.create_task("Process data", agent="ATLAS", priority=2)

# Start monitoring
heartbeat.emit_heartbeat(
    "ATLAS",
    status="processing",
    current_task="Task processing",
    metrics={"task_id": task_id}
)

try:
    # Execute task
    result = process_data()
    
    # Complete in queue
    queue.complete_task(task_id, result=str(result))
    
    # Update heartbeat
    heartbeat.emit_heartbeat("ATLAS", status="idle")
    
except Exception as e:
    queue.fail_task(task_id, error=str(e))
    heartbeat.emit_heartbeat("ATLAS", status="idle")
```

**Result:** Centralized task and presence tracking

---

## Pattern 4: AgentHeartbeat + SessionReplay

**Use Case:** Record heartbeat status during sessions

```python
from sessionreplay import SessionReplay
from agentheartbeat import AgentHeartbeatMonitor

replay = SessionReplay()
heartbeat = AgentHeartbeatMonitor()

# Start recording
session_id = replay.start_session("ATLAS", task="Tool build")

# Log heartbeat status
heartbeat.emit_heartbeat("ATLAS", status="active", current_task="Tool build")
replay.log_input(session_id, "Session started, heartbeat emitted")

try:
    # Work...
    heartbeat.emit_heartbeat("ATLAS", status="processing")
    
    # Log completion
    replay.end_session(session_id, status="COMPLETED")
    heartbeat.emit_heartbeat("ATLAS", status="idle")
    
except Exception as e:
    replay.log_error(session_id, str(e))
    replay.end_session(session_id, status="FAILED")
```

**Result:** Full session replay with heartbeat correlation

---

## Pattern 5: Multi-Tool Workflow

**Use Case:** Complete monitoring stack

```python
from agenthealth import AgentHealth
from sessionreplay import SessionReplay
from taskqueuepro import TaskQueuePro
from agentheartbeat import AgentHeartbeatMonitor
from synapselink import quick_send

# Initialize all tools
health = AgentHealth()
replay = SessionReplay()
queue = TaskQueuePro()
heartbeat = AgentHeartbeatMonitor()

# Start coordinated monitoring
session_id = "complex_workflow_123"

health.start_session("ATLAS", session_id=session_id)
replay.start_session("ATLAS", task="Complex workflow")
task_id = queue.create_task("Complex workflow", agent="ATLAS")
heartbeat.emit_heartbeat("ATLAS", status="active", current_task="Complex workflow")

try:
    # Execute
    result = complex_operation()
    
    # Mark success in all systems
    health.end_session("ATLAS", session_id=session_id, status="success")
    replay.end_session(session_id, status="COMPLETED")
    queue.complete_task(task_id, result=str(result))
    heartbeat.emit_heartbeat("ATLAS", status="idle")
    
    # Notify team
    quick_send("TEAM", "Workflow Complete", f"Result: {result}")
    
except Exception as e:
    # Mark failure in all systems
    health.log_error("ATLAS", str(e))
    replay.log_error(session_id, str(e))
    queue.fail_task(task_id, error=str(e))
    heartbeat.emit_heartbeat("ATLAS", status="idle")
    
    # Alert team
    quick_send("FORGE,LOGAN", "Workflow Failed", str(e), priority="HIGH")
```

**Result:** Fully instrumented, coordinated workflow

---

For more examples, see [EXAMPLES.md](EXAMPLES.md)
