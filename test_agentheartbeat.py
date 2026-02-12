#!/usr/bin/env python3
"""
Comprehensive test suite for AgentHeartbeat.

Tests cover:
- Core functionality (heartbeat emission, presence tracking)
- Database operations
- Velocity metrics
- Baseline learning
- Anomaly detection
- Alert system
- CLI interface

Run: python test_agentheartbeat.py
"""

import json
import os
import sqlite3
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from agentheartbeat import (
    AgentHeartbeatMonitor,
    AgentPresence,
    Heartbeat,
    HeartbeatDatabase,
    VelocityMetric,
    format_time_ago,
)


class TestHeartbeatDataClass(unittest.TestCase):
    """Test Heartbeat dataclass."""
    
    def test_heartbeat_creation(self):
        """Test creating a heartbeat."""
        hb = Heartbeat(
            agent_name="ATLAS",
            timestamp=time.time(),
            status="active",
            mood="focused",
            capabilities=["build", "test"],
            current_task="Building tools",
            metrics={"cpu": 45.2}
        )
        
        self.assertEqual(hb.agent_name, "ATLAS")
        self.assertEqual(hb.status, "active")
        self.assertEqual(hb.mood, "focused")
        self.assertEqual(len(hb.capabilities), 2)
    
    def test_heartbeat_to_dict(self):
        """Test converting heartbeat to dict."""
        hb = Heartbeat(
            agent_name="FORGE",
            timestamp=time.time(),
            status="idle"
        )
        
        data = hb.to_dict()
        self.assertIsInstance(data, dict)
        self.assertEqual(data['agent_name'], "FORGE")
        self.assertEqual(data['status'], "idle")
    
    def test_heartbeat_from_dict(self):
        """Test creating heartbeat from dict."""
        data = {
            'agent_name': "CLIO",
            'timestamp': time.time(),
            'status': "processing",
            'mood': None,
            'capabilities': None,
            'current_task': None,
            'metrics': None
        }
        
        hb = Heartbeat.from_dict(data)
        self.assertEqual(hb.agent_name, "CLIO")
        self.assertEqual(hb.status, "processing")


class TestHeartbeatDatabase(unittest.TestCase):
    """Test HeartbeatDatabase operations."""
    
    def setUp(self):
        """Create temporary database."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test.db"
        self.db = HeartbeatDatabase(self.db_path)
    
    def tearDown(self):
        """Clean up temporary database."""
        self.db.close()
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_schema_initialization(self):
        """Test database schema is created."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Check tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        self.assertIn('heartbeats', tables)
        self.assertIn('velocity_metrics', tables)
        self.assertIn('baselines', tables)
        self.assertIn('alerts', tables)
        
        conn.close()
    
    def test_record_heartbeat(self):
        """Test recording a heartbeat."""
        hb = Heartbeat(
            agent_name="ATLAS",
            timestamp=time.time(),
            status="active",
            capabilities=["build", "test"]
        )
        
        self.db.record_heartbeat(hb)
        
        # Verify it was recorded
        heartbeats = self.db.get_latest_heartbeats("ATLAS")
        self.assertEqual(len(heartbeats), 1)
        self.assertEqual(heartbeats[0].agent_name, "ATLAS")
    
    def test_get_latest_heartbeats(self):
        """Test getting latest heartbeats for all agents."""
        # Record multiple heartbeats
        for agent in ["ATLAS", "FORGE", "CLIO"]:
            hb = Heartbeat(agent_name=agent, timestamp=time.time(), status="active")
            self.db.record_heartbeat(hb)
        
        heartbeats = self.db.get_latest_heartbeats()
        self.assertEqual(len(heartbeats), 3)
    
    def test_record_velocity_metric(self):
        """Test recording velocity metrics."""
        metric = VelocityMetric(
            agent_name="ATLAS",
            timestamp=time.time(),
            messages_per_minute=5.2,
            response_latency_ms=250.0,
            coordination_rate=12.5,
            active_duration_seconds=3600.0
        )
        
        self.db.record_velocity(metric)
        
        # Verify it was recorded
        history = self.db.get_velocity_history("ATLAS", hours=1)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].messages_per_minute, 5.2)
    
    def test_baseline_operations(self):
        """Test baseline learning and retrieval."""
        baseline_data = {
            'avg_messages_per_minute': 5.0,
            'avg_response_latency_ms': 200.0,
            'avg_coordination_rate': 10.0,
            'std_messages_per_minute': 1.5,
            'std_response_latency_ms': 50.0,
            'std_coordination_rate': 2.0
        }
        
        self.db.update_baseline("ATLAS", baseline_data)
        
        retrieved = self.db.get_baseline("ATLAS")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved['avg_messages_per_minute'], 5.0)
        self.assertEqual(retrieved['avg_response_latency_ms'], 200.0)
    
    def test_alert_operations(self):
        """Test alert recording and retrieval."""
        self.db.record_alert(
            agent_name="FORGE",
            alert_type="stale",
            severity="WARNING",
            message="Agent FORGE has not sent heartbeat in 5 minutes"
        )
        
        alerts = self.db.get_recent_alerts(hours=1)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]['agent_name'], "FORGE")
        self.assertEqual(alerts[0]['severity'], "WARNING")
    
    def test_acknowledge_alerts(self):
        """Test acknowledging alerts."""
        # Create two alerts
        self.db.record_alert("ATLAS", "anomaly", "INFO", "Test 1")
        self.db.record_alert("FORGE", "stale", "WARNING", "Test 2")
        
        # Verify unacknowledged
        alerts = self.db.get_recent_alerts(hours=1, acknowledged=False)
        self.assertEqual(len(alerts), 2)
        
        # Acknowledge all
        self.db.acknowledge_alerts()
        
        # Verify acknowledged
        alerts = self.db.get_recent_alerts(hours=1, acknowledged=False)
        self.assertEqual(len(alerts), 0)


class TestAgentHeartbeatMonitor(unittest.TestCase):
    """Test AgentHeartbeatMonitor functionality."""
    
    def setUp(self):
        """Create temporary monitor."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test.db"
        self.state_path = Path(self.temp_dir) / "state.json"
        self.monitor = AgentHeartbeatMonitor(self.db_path, self.state_path)
    
    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_emit_heartbeat(self):
        """Test emitting a heartbeat."""
        hb = self.monitor.emit_heartbeat(
            agent_name="ATLAS",
            status="active",
            current_task="Testing"
        )
        
        self.assertEqual(hb.agent_name, "ATLAS")
        self.assertEqual(hb.status, "active")
        self.assertEqual(hb.current_task, "Testing")
    
    def test_get_presence_status(self):
        """Test getting presence status."""
        # Emit heartbeats for multiple agents
        self.monitor.emit_heartbeat("ATLAS", "active")
        self.monitor.emit_heartbeat("FORGE", "idle")
        
        presences = self.monitor.get_presence_status()
        self.assertEqual(len(presences), 2)
        
        # All should be online (just emitted)
        self.assertTrue(all(p.is_online for p in presences))
    
    def test_stale_detection(self):
        """Test detecting stale agents."""
        # Emit heartbeat with old timestamp
        old_time = time.time() - 200  # 200 seconds ago (beyond threshold)
        hb = Heartbeat(
            agent_name="STALE_AGENT",
            timestamp=old_time,
            status="active"
        )
        self.monitor.db.record_heartbeat(hb)
        
        presences = self.monitor.get_presence_status()
        stale_presence = [p for p in presences if p.agent_name == "STALE_AGENT"][0]
        
        self.assertFalse(stale_presence.is_online)
        self.assertTrue(stale_presence.stale)
    
    def test_baseline_learning(self):
        """Test learning baselines from velocity history."""
        # Emit a heartbeat first (required for baseline learning to work)
        self.monitor.emit_heartbeat("ATLAS", "active")
        
        # Create velocity history for agent (within lookback window)
        current_time = time.time()
        for i in range(20):
            metric = VelocityMetric(
                agent_name="ATLAS",
                timestamp=current_time - (i * 600),  # 10 minutes apart
                messages_per_minute=5.0 + (i % 3),  # Some variation
                response_latency_ms=200.0 + (i % 5) * 10,
                coordination_rate=10.0,
                active_duration_seconds=3600.0
            )
            self.monitor.db.record_velocity(metric)
        
        # Learn baselines (use longer lookback to ensure we capture all metrics)
        self.monitor.learn_baselines(lookback_hours=48)
        
        # Check baseline was created
        baseline = self.monitor.db.get_baseline("ATLAS")
        self.assertIsNotNone(baseline)
        self.assertGreater(baseline['avg_messages_per_minute'], 0)
    
    def test_anomaly_detection(self):
        """Test detecting anomalies."""
        # Create baseline
        baseline_data = {
            'avg_messages_per_minute': 5.0,
            'avg_response_latency_ms': 200.0,
            'avg_coordination_rate': 10.0,
            'std_messages_per_minute': 1.0,
            'std_response_latency_ms': 20.0,
            'std_coordination_rate': 2.0
        }
        self.monitor.db.update_baseline("ATLAS", baseline_data)
        
        # Create anomalous metric (4+ std deviations from mean)
        anomalous_metric = VelocityMetric(
            agent_name="ATLAS",
            timestamp=time.time(),
            messages_per_minute=15.0,  # Way above normal
            response_latency_ms=200.0,
            coordination_rate=10.0,
            active_duration_seconds=3600.0
        )
        self.monitor.db.record_velocity(anomalous_metric)
        
        # Detect anomalies
        anomalies = self.monitor.detect_anomalies("ATLAS")
        self.assertGreater(len(anomalies), 0)
    
    def test_alert_generation(self):
        """Test generating alerts."""
        # Create stale agent
        old_time = time.time() - 200
        hb = Heartbeat(
            agent_name="STALE_AGENT",
            timestamp=old_time,
            status="active"
        )
        self.monitor.db.record_heartbeat(hb)
        
        # Check and alert
        self.monitor.check_and_alert()
        
        # Verify alert was created
        alerts = self.monitor.db.get_recent_alerts(hours=1)
        self.assertGreater(len(alerts), 0)
        self.assertEqual(alerts[0]['alert_type'], 'stale')
    
    def test_alert_cooldown(self):
        """Test alert cooldown prevents spam."""
        # Emit old heartbeat
        old_time = time.time() - 200
        hb = Heartbeat(
            agent_name="TEST_AGENT",
            timestamp=old_time,
            status="active"
        )
        self.monitor.db.record_heartbeat(hb)
        
        # First alert
        self.monitor.check_and_alert()
        alerts1 = self.monitor.db.get_recent_alerts(hours=1)
        count1 = len(alerts1)
        
        # Immediate second check (should not create new alert due to cooldown)
        self.monitor.check_and_alert()
        alerts2 = self.monitor.db.get_recent_alerts(hours=1)
        count2 = len(alerts2)
        
        self.assertEqual(count1, count2)  # No new alerts
    
    def test_dashboard_data(self):
        """Test getting dashboard data."""
        # Emit heartbeats
        self.monitor.emit_heartbeat("ATLAS", "active")
        self.monitor.emit_heartbeat("FORGE", "idle")
        
        # Get dashboard data
        data = self.monitor.get_dashboard_data()
        
        self.assertIn('timestamp', data)
        self.assertIn('presences', data)
        self.assertIn('online_count', data)
        self.assertIn('alerts', data)
        
        self.assertEqual(data['online_count'], 2)
        self.assertEqual(data['total_count'], 2)


class TestUtilityFunctions(unittest.TestCase):
    """Test utility functions."""
    
    def test_format_time_ago_seconds(self):
        """Test formatting seconds."""
        result = format_time_ago(30)
        self.assertEqual(result, "30s ago")
    
    def test_format_time_ago_minutes(self):
        """Test formatting minutes."""
        result = format_time_ago(120)
        self.assertEqual(result, "2m ago")
    
    def test_format_time_ago_hours(self):
        """Test formatting hours."""
        result = format_time_ago(7200)
        self.assertEqual(result, "2h ago")
    
    def test_format_time_ago_days(self):
        """Test formatting days."""
        result = format_time_ago(172800)
        self.assertEqual(result, "2d ago")


class TestCLIFunctions(unittest.TestCase):
    """Test CLI command functions."""
    
    def setUp(self):
        """Create temporary environment for CLI testing."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test.db"
    
    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @patch('sys.stdout')
    def test_cmd_emit(self, mock_stdout):
        """Test emit command."""
        from agentheartbeat import cmd_emit
        
        args = MagicMock()
        args.db = str(self.db_path)
        args.agent = "ATLAS"
        args.status = "active"
        args.mood = "focused"
        args.capabilities = "build,test"
        args.task = "Testing"
        args.metrics = None
        args.verbose = False
        
        cmd_emit(args)
        
        # Verify heartbeat was recorded
        monitor = AgentHeartbeatMonitor(self.db_path)
        heartbeats = monitor.db.get_latest_heartbeats("ATLAS")
        self.assertEqual(len(heartbeats), 1)
    
    @patch('sys.stdout')
    def test_cmd_status(self, mock_stdout):
        """Test status command."""
        from agentheartbeat import cmd_status
        
        # Setup: emit heartbeat
        monitor = AgentHeartbeatMonitor(self.db_path)
        monitor.emit_heartbeat("FORGE", "active")
        
        args = MagicMock()
        args.db = str(self.db_path)
        args.agent = None
        
        cmd_status(args)
        # Would print output (mocked)
    
    @patch('sys.stdout')
    def test_cmd_alerts(self, mock_stdout):
        """Test alerts command."""
        from agentheartbeat import cmd_alerts
        
        # Setup: create alert
        monitor = AgentHeartbeatMonitor(self.db_path)
        monitor.db.record_alert("TEST", "stale", "WARNING", "Test alert")
        
        args = MagicMock()
        args.db = str(self.db_path)
        args.hours = 24
        args.ack = False
        
        cmd_alerts(args)
        # Would print output (mocked)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions."""
    
    def setUp(self):
        """Create temporary monitor."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test.db"
        self.monitor = AgentHeartbeatMonitor(self.db_path)
    
    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_empty_database(self):
        """Test operations on empty database."""
        presences = self.monitor.get_presence_status()
        self.assertEqual(len(presences), 0)
        
        alerts = self.monitor.db.get_recent_alerts(hours=24)
        self.assertEqual(len(alerts), 0)
    
    def test_baseline_with_insufficient_data(self):
        """Test baseline learning with too few data points."""
        # Only create 5 metrics (need 10+)
        for i in range(5):
            metric = VelocityMetric(
                agent_name="ATLAS",
                timestamp=time.time() - (i * 3600),
                messages_per_minute=5.0,
                response_latency_ms=200.0,
                coordination_rate=10.0,
                active_duration_seconds=3600.0
            )
            self.monitor.db.record_velocity(metric)
        
        # Try to learn baseline (should skip due to insufficient data)
        self.monitor.learn_baselines(lookback_hours=24)
        
        baseline = self.monitor.db.get_baseline("ATLAS")
        self.assertIsNone(baseline)
    
    def test_anomaly_detection_without_baseline(self):
        """Test anomaly detection when no baseline exists."""
        # Create metric without baseline
        metric = VelocityMetric(
            agent_name="NEW_AGENT",
            timestamp=time.time(),
            messages_per_minute=100.0,  # Very high
            response_latency_ms=1000.0,
            coordination_rate=50.0,
            active_duration_seconds=3600.0
        )
        self.monitor.db.record_velocity(metric)
        
        # Should return empty list (no baseline to compare against)
        anomalies = self.monitor.detect_anomalies("NEW_AGENT")
        self.assertEqual(len(anomalies), 0)
    
    def test_null_values_in_heartbeat(self):
        """Test heartbeat with null optional fields."""
        hb = Heartbeat(
            agent_name="MINIMAL",
            timestamp=time.time(),
            status="active",
            mood=None,
            capabilities=None,
            current_task=None,
            metrics=None
        )
        
        self.monitor.db.record_heartbeat(hb)
        
        # Should be retrievable
        heartbeats = self.monitor.db.get_latest_heartbeats("MINIMAL")
        self.assertEqual(len(heartbeats), 1)
        self.assertIsNone(heartbeats[0].mood)


class TestPerformance(unittest.TestCase):
    """Test performance with larger datasets."""
    
    def setUp(self):
        """Create temporary monitor."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test.db"
        self.monitor = AgentHeartbeatMonitor(self.db_path)
    
    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_many_heartbeats(self):
        """Test handling many heartbeats."""
        start = time.time()
        
        # Insert 1000 heartbeats
        for i in range(1000):
            self.monitor.emit_heartbeat(
                f"AGENT_{i % 10}",  # 10 different agents
                "active"
            )
        
        elapsed = time.time() - start
        
        # Should complete quickly (< 5 seconds)
        self.assertLess(elapsed, 5.0)
        
        # Verify latest heartbeats (should be 10, one per agent)
        heartbeats = self.monitor.db.get_latest_heartbeats()
        self.assertEqual(len(heartbeats), 10)


def run_tests():
    """Run all tests with nice output."""
    print("=" * 70)
    print("TESTING: AgentHeartbeat v1.0.0")
    print("=" * 70)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestHeartbeatDataClass))
    suite.addTests(loader.loadTestsFromTestCase(TestHeartbeatDatabase))
    suite.addTests(loader.loadTestsFromTestCase(TestAgentHeartbeatMonitor))
    suite.addTests(loader.loadTestsFromTestCase(TestUtilityFunctions))
    suite.addTests(loader.loadTestsFromTestCase(TestCLIFunctions))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformance))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Summary
    print("\n" + "=" * 70)
    print(f"RESULTS: {result.testsRun} tests")
    print(f"[OK] Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    if result.failures:
        print(f"[X] Failed: {len(result.failures)}")
    if result.errors:
        print(f"[X] Errors: {len(result.errors)}")
    print("=" * 70)
    
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())
