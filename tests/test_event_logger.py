
import json
import logging
import unittest

from simulation.event_logger import get_logger, log_event, LOG_FILE


class TestEventLogger(unittest.TestCase):

    def setUp(self):
        self.logger = get_logger("AetherHoundTest")

    def test_log_file_created(self):
        log_event(self.logger, "Test event")
        self.assertTrue(LOG_FILE.exists())

    def test_structured_event_logged(self):
        log_event(
            self.logger,
            "RF anomaly detected",
            subsystem="RF",
            status="SUSPICIOUS",
            severity=logging.WARNING,
            details={"frequency": 250}
        )

        with LOG_FILE.open("r", encoding="utf-8") as file:
            records = [json.loads(line) for line in file]

        record = records[-1]

        self.assertEqual(record["severity"], "WARNING")
        self.assertEqual(record["subsystem"], "RF")
        self.assertEqual(record["status"], "SUSPICIOUS")
        self.assertEqual(record["details"]["frequency"], 250)

    def test_timestamp_present(self):
        log_event(self.logger, "Timestamp test")

        with LOG_FILE.open("r", encoding="utf-8") as file:
            record = json.loads(file.readlines()[-1])

        self.assertIn("timestamp", record)

    def test_empty_details_default(self):
        log_event(self.logger, "Default details test")

        with LOG_FILE.open("r", encoding="utf-8") as file:
            record = json.loads(file.readlines()[-1])

        self.assertEqual(record["details"], {})


if __name__ == "__main__":
    unittest.main()
