import sys
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from daily_schedule_gate import should_proceed


MOSCOW = ZoneInfo("Europe/Moscow")


class DailyScheduleGateTests(unittest.TestCase):
    def test_enabled_schedule_is_blocked_before_0705(self):
        self.assertFalse(should_proceed("schedule", "true", datetime(2026, 12, 3, 7, 4, 59, tzinfo=MOSCOW)))

    def test_enabled_schedule_is_allowed_at_0705(self):
        self.assertTrue(should_proceed("schedule", "true", datetime(2026, 12, 3, 7, 5, tzinfo=MOSCOW)))

    def test_enabled_schedule_is_allowed_after_0705(self):
        self.assertTrue(should_proceed("schedule", "true", datetime(2026, 12, 3, 7, 6, tzinfo=MOSCOW)))

    def test_manual_run_is_not_time_gated(self):
        self.assertTrue(should_proceed("workflow_dispatch", "true", datetime(2026, 12, 3, 1, 0, tzinfo=MOSCOW)))

    def test_schedule_without_publish_flag_is_not_time_gated(self):
        self.assertTrue(should_proceed("schedule", "false", datetime(2026, 12, 3, 1, 0, tzinfo=MOSCOW)))


if __name__ == "__main__":
    unittest.main()
