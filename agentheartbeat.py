#!/usr/bin/env python3
"""
AgentHeartbeat - Real-Time Agent Vital Signs Monitoring

A comprehensive monitoring system for AI agents that tracks presence, activity
velocity, response patterns, and health metrics. Enables early detection of
issues and tracking of emergent behaviors in multi-agent systems.

Features:
- Real-time presence monitoring (30s intervals)
- Message velocity tracking and analysis
- Response latency measurement
- Coordination rate monitoring
- Pattern baseline learning
- Anomaly detection
- Health alerting system
- Cascade detection for AI-to-AI conversations

Author: Atlas (Team Brain)
For: Logan Smith / Metaphy LLC
Version: 1.0.0
Date: February 12, 2026
License: MIT
"""

import argparse
import asyncio
import json
import sqlite3
import sys
import time
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# Version
__version__ = "1.0.0"


# Configuration
DEFAULT_DB = Path.home() / ".teambrain" / "heartbeat.db"
DEFAULT_STATE = Path.home() / ".teambrain" / "heartbeat_state.json"
HEARTBEAT_INTERVAL = 30  # seconds
STALE_THRESHOLD = 90  # seconds (3x interval)
ALERT_COOLDOWN = 300  # seconds (5 minutes)


@dataclass
class Heartbeat:
    """Represents a single heartbeat from an agent."""
    agent_name: str
    timestamp: float
    status: str  # "active", "idle", "waiting", "processing"
    mood: Optional[str] = None
    capabilities: Optional[List[str]] = None
    current_task: Optional[str] = None
    metrics: Optional[Dict[str, float]] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Heartbeat':
        """Create from dictionary."""
        return cls(**data)


@dataclass
class VelocityMetric:
    """Represents agent activity velocity metrics."""
    agent_name: str
    timestamp: float
    messages_per_minute: float
    response_latency_ms: float
    coordination_rate: float  # interactions per hour
    active_duration_seconds: float


@dataclass
class AgentPresence:
    """Represents current agent presence status."""
    agent_name: str
    is_online: bool
    last_seen: float
    status: str
    current_task: Optional[str]
    stale: bool  # True if no heartbeat in STALE_THRESHOLD


class HeartbeatDatabase:
    """Manages persistent storage of heartbeats and metrics."""
    
    def __init__(self, db_path: Path = DEFAULT_DB):
        """Initialize database connection."""
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        # check_same_thread=False: Required for VitalHeart daemon cascade where
        # AgentHeartbeatMonitor is created in main thread but used from daemon threads
        self.conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self._init_schema()
    
    def _init_schema(self):
        """Initialize database schema."""
        cursor = self.conn.cursor()
        
        # Heartbeats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS heartbeats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_name TEXT NOT NULL,
                timestamp REAL NOT NULL,
                status TEXT NOT NULL,
                mood TEXT,
                capabilities TEXT,
                current_task TEXT,
                metrics TEXT
            )
        ''')
        
        # Velocity metrics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS velocity_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_name TEXT NOT NULL,
                timestamp REAL NOT NULL,
                messages_per_minute REAL,
                response_latency_ms REAL,
                coordination_rate REAL,
                active_duration_seconds REAL
            )
        ''')
        
        # Baselines table (learned normal behavior)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS baselines (
                agent_name TEXT PRIMARY KEY,
                avg_messages_per_minute REAL,
                avg_response_latency_ms REAL,
                avg_coordination_rate REAL,
                std_messages_per_minute REAL,
                std_response_latency_ms REAL,
                std_coordination_rate REAL,
                last_updated REAL
            )
        ''')
        
        # Alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_name TEXT NOT NULL,
                timestamp REAL NOT NULL,
                alert_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT,
                acknowledged INTEGER DEFAULT 0
            )
        ''')
        
        # Indices for performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_heartbeats_agent ON heartbeats(agent_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_heartbeats_time ON heartbeats(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_velocity_agent ON velocity_metrics(agent_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_agent ON alerts(agent_name)')
        
        self.conn.commit()
    
    def record_heartbeat(self, heartbeat: Heartbeat):
        """Record a heartbeat."""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO heartbeats 
            (agent_name, timestamp, status, mood, capabilities, current_task, metrics)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            heartbeat.agent_name,
            heartbeat.timestamp,
            heartbeat.status,
            heartbeat.mood,
            json.dumps(heartbeat.capabilities) if heartbeat.capabilities else None,
            heartbeat.current_task,
            json.dumps(heartbeat.metrics) if heartbeat.metrics else None
        ))
        self.conn.commit()
    
    def record_velocity(self, metric: VelocityMetric):
        """Record velocity metrics."""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO velocity_metrics
            (agent_name, timestamp, messages_per_minute, response_latency_ms,
             coordination_rate, active_duration_seconds)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            metric.agent_name,
            metric.timestamp,
            metric.messages_per_minute,
            metric.response_latency_ms,
            metric.coordination_rate,
            metric.active_duration_seconds
        ))
        self.conn.commit()
    
    def get_latest_heartbeats(self, agent_name: Optional[str] = None) -> List[Heartbeat]:
        """Get latest heartbeat for each agent (or specific agent)."""
        cursor = self.conn.cursor()
        
        if agent_name:
            cursor.execute('''
                SELECT agent_name, timestamp, status, mood, capabilities, current_task, metrics
                FROM heartbeats
                WHERE agent_name = ?
                ORDER BY timestamp DESC
                LIMIT 1
            ''', (agent_name,))
        else:
            cursor.execute('''
                SELECT agent_name, timestamp, status, mood, capabilities, current_task, metrics
                FROM heartbeats
                WHERE rowid IN (
                    SELECT MAX(rowid)
                    FROM heartbeats
                    GROUP BY agent_name
                )
                ORDER BY agent_name
            ''')
        
        heartbeats = []
        for row in cursor.fetchall():
            heartbeats.append(Heartbeat(
                agent_name=row[0],
                timestamp=row[1],
                status=row[2],
                mood=row[3],
                capabilities=json.loads(row[4]) if row[4] else None,
                current_task=row[5],
                metrics=json.loads(row[6]) if row[6] else None
            ))
        
        return heartbeats
    
    def get_velocity_history(self, agent_name: str, hours: float = 24) -> List[VelocityMetric]:
        """Get velocity history for an agent."""
        cursor = self.conn.cursor()
        since = time.time() - (hours * 3600)
        
        cursor.execute('''
            SELECT agent_name, timestamp, messages_per_minute, response_latency_ms,
                   coordination_rate, active_duration_seconds
            FROM velocity_metrics
            WHERE agent_name = ? AND timestamp > ?
            ORDER BY timestamp ASC
        ''', (agent_name, since))
        
        metrics = []
        for row in cursor.fetchall():
            metrics.append(VelocityMetric(
                agent_name=row[0],
                timestamp=row[1],
                messages_per_minute=row[2],
                response_latency_ms=row[3],
                coordination_rate=row[4],
                active_duration_seconds=row[5]
            ))
        
        return metrics
    
    def update_baseline(self, agent_name: str, metrics: Dict[str, float]):
        """Update learned baseline for an agent."""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO baselines
            (agent_name, avg_messages_per_minute, avg_response_latency_ms,
             avg_coordination_rate, std_messages_per_minute, std_response_latency_ms,
             std_coordination_rate, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            agent_name,
            metrics.get('avg_messages_per_minute', 0),
            metrics.get('avg_response_latency_ms', 0),
            metrics.get('avg_coordination_rate', 0),
            metrics.get('std_messages_per_minute', 0),
            metrics.get('std_response_latency_ms', 0),
            metrics.get('std_coordination_rate', 0),
            time.time()
        ))
        self.conn.commit()
    
    def get_baseline(self, agent_name: str) -> Optional[Dict[str, float]]:
        """Get learned baseline for an agent."""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT avg_messages_per_minute, avg_response_latency_ms, avg_coordination_rate,
                   std_messages_per_minute, std_response_latency_ms, std_coordination_rate
            FROM baselines
            WHERE agent_name = ?
        ''', (agent_name,))
        
        row = cursor.fetchone()
        if row:
            return {
                'avg_messages_per_minute': row[0],
                'avg_response_latency_ms': row[1],
                'avg_coordination_rate': row[2],
                'std_messages_per_minute': row[3],
                'std_response_latency_ms': row[4],
                'std_coordination_rate': row[5]
            }
        return None
    
    def record_alert(self, agent_name: str, alert_type: str, severity: str, message: str):
        """Record an alert."""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO alerts (agent_name, timestamp, alert_type, severity, message)
            VALUES (?, ?, ?, ?, ?)
        ''', (agent_name, time.time(), alert_type, severity, message))
        self.conn.commit()
    
    def get_recent_alerts(self, hours: float = 24, acknowledged: bool = False) -> List[dict]:
        """Get recent alerts."""
        cursor = self.conn.cursor()
        since = time.time() - (hours * 3600)
        
        cursor.execute('''
            SELECT agent_name, timestamp, alert_type, severity, message, acknowledged
            FROM alerts
            WHERE timestamp > ? AND acknowledged = ?
            ORDER BY timestamp DESC
        ''', (since, 1 if acknowledged else 0))
        
        alerts = []
        for row in cursor.fetchall():
            alerts.append({
                'agent_name': row[0],
                'timestamp': row[1],
                'alert_type': row[2],
                'severity': row[3],
                'message': row[4],
                'acknowledged': bool(row[5])
            })
        
        return alerts
    
    def acknowledge_alerts(self, agent_name: Optional[str] = None):
        """Acknowledge alerts (all or for specific agent)."""
        cursor = self.conn.cursor()
        if agent_name:
            cursor.execute('UPDATE alerts SET acknowledged = 1 WHERE agent_name = ?', (agent_name,))
        else:
            cursor.execute('UPDATE alerts SET acknowledged = 1')
        self.conn.commit()
    
    def close(self):
        """Close database connection."""
        self.conn.close()


class AgentHeartbeatMonitor:
    """Main monitoring system for agent heartbeats."""
    
    def __init__(self, db_path: Path = DEFAULT_DB, state_path: Path = DEFAULT_STATE):
        """Initialize monitor."""
        self.db = HeartbeatDatabase(db_path)
        self.state_path = state_path
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.last_alert_time: Dict[str, float] = {}
    
    def emit_heartbeat(self, agent_name: str, status: str = "active",
                      mood: Optional[str] = None, capabilities: Optional[List[str]] = None,
                      current_task: Optional[str] = None, metrics: Optional[Dict[str, float]] = None):
        """Emit a heartbeat for an agent."""
        heartbeat = Heartbeat(
            agent_name=agent_name,
            timestamp=time.time(),
            status=status,
            mood=mood,
            capabilities=capabilities,
            current_task=current_task,
            metrics=metrics
        )
        
        self.db.record_heartbeat(heartbeat)
        return heartbeat
    
    def get_presence_status(self) -> List[AgentPresence]:
        """Get current presence status for all agents."""
        heartbeats = self.db.get_latest_heartbeats()
        now = time.time()
        
        presences = []
        for hb in heartbeats:
            age = now - hb.timestamp
            is_stale = age > STALE_THRESHOLD
            
            presences.append(AgentPresence(
                agent_name=hb.agent_name,
                is_online=not is_stale,
                last_seen=hb.timestamp,
                status=hb.status,
                current_task=hb.current_task,
                stale=is_stale
            ))
        
        return presences
    
    def detect_anomalies(self, agent_name: str) -> List[Tuple[str, str]]:
        """Detect anomalies for an agent based on baseline."""
        anomalies = []
        
        # Get recent velocity metrics
        recent_metrics = self.db.get_velocity_history(agent_name, hours=1)
        if not recent_metrics:
            return anomalies
        
        # Get baseline
        baseline = self.db.get_baseline(agent_name)
        if not baseline:
            return anomalies  # No baseline learned yet
        
        # Check latest metric against baseline
        latest = recent_metrics[-1]
        
        # Message velocity anomaly (> 3 standard deviations)
        if baseline['std_messages_per_minute'] > 0:
            z_score = abs(latest.messages_per_minute - baseline['avg_messages_per_minute']) / baseline['std_messages_per_minute']
            if z_score > 3:
                anomalies.append(('velocity', f"Message rate: {latest.messages_per_minute:.1f}/min (normal: {baseline['avg_messages_per_minute']:.1f}/min)"))
        
        # Response latency anomaly
        if baseline['std_response_latency_ms'] > 0:
            z_score = abs(latest.response_latency_ms - baseline['avg_response_latency_ms']) / baseline['std_response_latency_ms']
            if z_score > 3:
                anomalies.append(('latency', f"Response time: {latest.response_latency_ms:.0f}ms (normal: {baseline['avg_response_latency_ms']:.0f}ms)"))
        
        return anomalies
    
    def check_and_alert(self):
        """Check all agents and generate alerts if needed."""
        presences = self.get_presence_status()
        now = time.time()
        
        for presence in presences:
            # Check if agent went stale
            if presence.stale:
                # Only alert once per cooldown period
                if self._should_alert(presence.agent_name, now):
                    self.db.record_alert(
                        presence.agent_name,
                        'stale',
                        'WARNING',
                        f"Agent {presence.agent_name} has not sent heartbeat in {int((now - presence.last_seen) / 60)} minutes"
                    )
                    self.last_alert_time[presence.agent_name] = now
            
            # Check for anomalies (only for online agents)
            if presence.is_online:
                anomalies = self.detect_anomalies(presence.agent_name)
                for anomaly_type, message in anomalies:
                    if self._should_alert(f"{presence.agent_name}_{anomaly_type}", now):
                        self.db.record_alert(
                            presence.agent_name,
                            f'anomaly_{anomaly_type}',
                            'INFO',
                            f"Unusual {anomaly_type}: {message}"
                        )
                        self.last_alert_time[f"{presence.agent_name}_{anomaly_type}"] = now
    
    def _should_alert(self, key: str, now: float) -> bool:
        """Check if enough time has passed since last alert."""
        return (now - self.last_alert_time.get(key, 0)) > ALERT_COOLDOWN
    
    def learn_baselines(self, lookback_hours: float = 168):  # 1 week
        """Learn baseline behavior for all agents."""
        heartbeats = self.db.get_latest_heartbeats()
        
        for hb in heartbeats:
            agent_name = hb.agent_name
            metrics = self.db.get_velocity_history(agent_name, hours=lookback_hours)
            
            if len(metrics) < 10:  # Need sufficient data
                continue
            
            # Calculate statistics
            msg_rates = [m.messages_per_minute for m in metrics]
            latencies = [m.response_latency_ms for m in metrics]
            coord_rates = [m.coordination_rate for m in metrics]
            
            baseline = {
                'avg_messages_per_minute': sum(msg_rates) / len(msg_rates),
                'avg_response_latency_ms': sum(latencies) / len(latencies),
                'avg_coordination_rate': sum(coord_rates) / len(coord_rates),
                'std_messages_per_minute': self._std_dev(msg_rates),
                'std_response_latency_ms': self._std_dev(latencies),
                'std_coordination_rate': self._std_dev(coord_rates)
            }
            
            self.db.update_baseline(agent_name, baseline)
    
    @staticmethod
    def _std_dev(values: List[float]) -> float:
        """Calculate standard deviation."""
        if len(values) < 2:
            return 0.0
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
        return variance ** 0.5
    
    def get_dashboard_data(self) -> dict:
        """Get data for dashboard display."""
        presences = self.get_presence_status()
        alerts = self.db.get_recent_alerts(hours=24, acknowledged=False)
        
        return {
            'timestamp': time.time(),
            'presences': [asdict(p) for p in presences],
            'online_count': sum(1 for p in presences if p.is_online),
            'total_count': len(presences),
            'stale_count': sum(1 for p in presences if p.stale),
            'alerts': alerts,
            'alert_count': len(alerts)
        }


# CLI Functions

def cmd_emit(args):
    """Emit a heartbeat for an agent."""
    monitor = AgentHeartbeatMonitor(Path(args.db))
    
    capabilities = args.capabilities.split(',') if args.capabilities else None
    metrics = json.loads(args.metrics) if args.metrics else None
    
    heartbeat = monitor.emit_heartbeat(
        agent_name=args.agent,
        status=args.status,
        mood=args.mood,
        capabilities=capabilities,
        current_task=args.task,
        metrics=metrics
    )
    
    print(f"[OK] Heartbeat emitted for {args.agent}")
    if args.verbose:
        print(f"  Status: {heartbeat.status}")
        print(f"  Timestamp: {datetime.fromtimestamp(heartbeat.timestamp)}")
        if heartbeat.current_task:
            print(f"  Task: {heartbeat.current_task}")


def cmd_status(args):
    """Show agent presence status."""
    monitor = AgentHeartbeatMonitor(Path(args.db))
    presences = monitor.get_presence_status()
    
    if args.agent:
        presences = [p for p in presences if p.agent_name == args.agent]
    
    if not presences:
        print("No agents found")
        return
    
    print(f"Agent Presence Status ({len(presences)} agents)")
    print("=" * 70)
    
    for presence in presences:
        age_seconds = time.time() - presence.last_seen
        age_str = format_time_ago(age_seconds)
        
        status_icon = "[ONLINE]" if presence.is_online else "[STALE]"
        status_emoji = presence.status.upper()
        
        print(f"{status_icon} {presence.agent_name}")
        print(f"  Last seen: {age_str}")
        print(f"  Status: {status_emoji}")
        if presence.current_task:
            print(f"  Task: {presence.current_task}")
        print()


def cmd_alerts(args):
    """Show recent alerts."""
    monitor = AgentHeartbeatMonitor(Path(args.db))
    alerts = monitor.db.get_recent_alerts(hours=args.hours, acknowledged=False)
    
    if not alerts:
        print("No unacknowledged alerts")
        return
    
    print(f"Alerts (last {args.hours} hours)")
    print("=" * 70)
    
    for alert in alerts:
        timestamp = datetime.fromtimestamp(alert['timestamp'])
        severity = alert['severity']
        
        print(f"[{severity}] {alert['agent_name']} - {alert['alert_type']}")
        print(f"  Time: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Message: {alert['message']}")
        print()
    
    if args.ack:
        monitor.db.acknowledge_alerts()
        print("[OK] All alerts acknowledged")


def cmd_baseline(args):
    """Learn or show baselines."""
    monitor = AgentHeartbeatMonitor(Path(args.db))
    
    if args.learn:
        print(f"Learning baselines from last {args.hours} hours...")
        monitor.learn_baselines(lookback_hours=args.hours)
        print("[OK] Baselines updated")
    
    if args.agent:
        baseline = monitor.db.get_baseline(args.agent)
        if baseline:
            print(f"Baseline for {args.agent}:")
            print(f"  Messages/min: {baseline['avg_messages_per_minute']:.2f} ± {baseline['std_messages_per_minute']:.2f}")
            print(f"  Response latency: {baseline['avg_response_latency_ms']:.0f}ms ± {baseline['std_response_latency_ms']:.0f}ms")
            print(f"  Coordination rate: {baseline['avg_coordination_rate']:.2f}/hr ± {baseline['std_coordination_rate']:.2f}/hr")
        else:
            print(f"No baseline learned for {args.agent}")


def cmd_dashboard(args):
    """Show dashboard."""
    monitor = AgentHeartbeatMonitor(Path(args.db))
    data = monitor.get_dashboard_data()
    
    if args.json:
        print(json.dumps(data, indent=2))
        return
    
    print("Agent Heartbeat Dashboard")
    print("=" * 70)
    print(f"Time: {datetime.fromtimestamp(data['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Agents: {data['online_count']}/{data['total_count']} online")
    
    if data['stale_count'] > 0:
        print(f"[!] {data['stale_count']} agents stale")
    
    if data['alert_count'] > 0:
        print(f"[!] {data['alert_count']} unacknowledged alerts")
    
    print()
    print("Agent Status:")
    print("-" * 70)
    
    for presence in data['presences']:
        status = "[ONLINE]" if presence['is_online'] else "[STALE]"
        age = format_time_ago(time.time() - presence['last_seen'])
        print(f"  {status} {presence['agent_name']}: {presence['status']} (seen {age})")


def format_time_ago(seconds: float) -> str:
    """Format seconds as human-readable time ago."""
    if seconds < 60:
        return f"{int(seconds)}s ago"
    elif seconds < 3600:
        return f"{int(seconds / 60)}m ago"
    elif seconds < 86400:
        return f"{int(seconds / 3600)}h ago"
    else:
        return f"{int(seconds / 86400)}d ago"


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description='AgentHeartbeat - Real-Time Agent Vital Signs Monitoring',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Emit heartbeat
  agentheartbeat emit ATLAS --status active --task "Building tools"
  
  # Check agent status
  agentheartbeat status
  agentheartbeat status --agent FORGE
  
  # View alerts
  agentheartbeat alerts --hours 24
  agentheartbeat alerts --ack  # Acknowledge all
  
  # Learn and view baselines
  agentheartbeat baseline --learn --hours 168
  agentheartbeat baseline --agent ATLAS
  
  # Show dashboard
  agentheartbeat dashboard
  agentheartbeat dashboard --json

For more information: https://github.com/DonkRonk17/AgentHeartbeat
        """
    )
    
    parser.add_argument('--version', action='version', version=f'%(prog)s {__version__}')
    parser.add_argument('--db', default=str(DEFAULT_DB), help='Path to database file')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # emit command
    emit_parser = subparsers.add_parser('emit', help='Emit a heartbeat')
    emit_parser.add_argument('agent', help='Agent name')
    emit_parser.add_argument('--status', default='active', choices=['active', 'idle', 'waiting', 'processing'], help='Agent status')
    emit_parser.add_argument('--mood', help='Agent mood/emotion')
    emit_parser.add_argument('--capabilities', help='Comma-separated capabilities')
    emit_parser.add_argument('--task', help='Current task description')
    emit_parser.add_argument('--metrics', help='JSON metrics dict')
    
    # status command
    status_parser = subparsers.add_parser('status', help='Show agent presence status')
    status_parser.add_argument('--agent', help='Filter by agent name')
    
    # alerts command
    alerts_parser = subparsers.add_parser('alerts', help='Show recent alerts')
    alerts_parser.add_argument('--hours', type=float, default=24, help='Hours to look back')
    alerts_parser.add_argument('--ack', action='store_true', help='Acknowledge all alerts')
    
    # baseline command
    baseline_parser = subparsers.add_parser('baseline', help='Learn or show baselines')
    baseline_parser.add_argument('--learn', action='store_true', help='Learn baselines from history')
    baseline_parser.add_argument('--hours', type=float, default=168, help='Hours to analyze')
    baseline_parser.add_argument('--agent', help='Show baseline for specific agent')
    
    # dashboard command
    dashboard_parser = subparsers.add_parser('dashboard', help='Show dashboard')
    dashboard_parser.add_argument('--json', action='store_true', help='Output as JSON')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    # Dispatch commands
    commands = {
        'emit': cmd_emit,
        'status': cmd_status,
        'alerts': cmd_alerts,
        'baseline': cmd_baseline,
        'dashboard': cmd_dashboard
    }
    
    try:
        commands[args.command](args)
        return 0
    except KeyboardInterrupt:
        print("\n[!] Interrupted by user")
        return 130
    except Exception as e:
        print(f"[X] Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
