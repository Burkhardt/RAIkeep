"""Reporting and workload checks; these cases operate on measurement records."""
import unittest
from types import SimpleNamespace
from measure import ROUTES, proposal, scenarios


class FleetMeasurementTests(unittest.TestCase):
	def setUp(self):
		self.rows = [
			dict(writer=a, reader=b, status="ok", samples=[
				dict(kind=k, seconds=duration, write_s=0.5, round=r)
				for r in (1, 2, 3) for k, duration in (
					("flag", 7.2), ("delta", 4), ("pit", 14), ("pit-large", 22), ("burst", 29.1))])
			for a, b in ROUTES]

	def test_worst_route_and_burst_inform_proposal(self):
		self.rows[-1]["samples"][-1]["seconds"] = 40.1
		result = proposal(self.rows, 3)
		self.assertEqual(result["SyncPitDurationSeconds"], 41)
		self.assertEqual(result["SyncFlagDurationSeconds"], 8)
		self.assertEqual(result["BufferSeconds"], 11)
		self.assertGreater(result["TicketDurationSeconds"], 41 + 8 + 11 + 5)

	def test_incomplete_or_timed_out_runs_do_not_qualify(self):
		self.assertIsNone(proposal(self.rows, 1))
		self.assertIsNone(proposal(self.rows[:-1], 3))
		self.rows[-1]["status"] = "failed"
		self.assertIsNone(proposal(self.rows, 3))

	def test_changes_are_unique_and_canonical_files_overwritten(self):
		args = SimpleNamespace(pit_kib=16, large_pit_kib=32, burst=8)
		changes = set()
		for n in range(3):
			work = dict(scenarios(n, args))
			new = set(work["delta"]) | set(work["burst"])
			self.assertEqual(len(new), 9)
			self.assertTrue(new.isdisjoint(changes))
			changes.update(new)
			self.assertEqual(set(work["pit"]), set(work["pit-large"]))
			self.assertEqual(set(work["flag"]), {"Master.flag"})
