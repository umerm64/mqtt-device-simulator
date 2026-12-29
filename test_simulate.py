import unittest
from simulate import events


class Simulation(unittest.TestCase):
    def test_gaps_and_duplicates(self):
        rows = list(events(1, 6, 3, 2))
        self.assertEqual([row[2]["seq"] for row in rows], [0, 1, 1, 3, 3, 4])
        self.assertEqual(rows[1], rows[2])

    def test_topics(self):
        rows = list(events(2, 5, 0, 0))
        self.assertEqual(len(rows), 10)
        self.assertEqual(rows[1][1], "lab/device-02/telemetry")
        self.assertEqual(rows[-1][2]["uptime_ms"], 10000)
