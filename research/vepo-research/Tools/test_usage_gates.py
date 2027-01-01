"""Synthetic controls for the live revision evidence gate."""
import json
import tempfile
import unittest
from pathlib import Path

from usage import roles, summary


class RevisionEvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.run = self.root / 'Operations' / 'Runs' / 'algebra' / 'example'
        self.ref = roles['algebra']['ref']
        self.head = 'a' * 64
        self.build = {'sha': 'example', 'dirty': False}
        self.receipt = dict(role='algebra', ref=self.ref, head=self.head,
                            model='test-model', effort='high', build=self.build)
        self.checkin = dict(role='algebra', ref=self.ref, run=self.run.name,
                            thread='6ce64f78-84fe-466a-9fb4-7eaa0cb7ccbd',
                            model='test-model', effort='high',
                            cli_id=self.head, mcp_id=self.head)
        self.cli = dict(kind='command', command='read')
        self.mcp = dict(kind='mcp_tool', tool='vepo_read')
        self.run.mkdir(parents=True)
        self.write('verified.json', self.receipt)
        self.write('checkin.json', self.checkin)

    def write(self, name, value):
        (self.run / name).write_text(json.dumps(value))

    def events(self, *events, folder='work'):
        path = self.run / folder / 'events'
        path.mkdir(parents=True, exist_ok=True)
        defaults = dict(schema=1, time='2026-12-19T00:00:00Z', build=self.build,
                        outcome='ok')
        (path / 'test.jsonl').write_text(''.join(
            json.dumps(defaults | event) + '\n' for event in events))

    def alerts(self):
        return summary('algebra', self.run)['alerts']

    def test_agreement_with_native_or_explicit_attribution(self):
        self.events(self.cli, self.mcp)
        self.assertEqual(self.alerts(), [])
        self.events(dict(self.cli, ref=self.head), dict(self.mcp, ref=self.ref))
        self.assertEqual(self.alerts(), [])

    def test_wrong_labels_do_not_qualify_and_are_reported(self):
        self.events(dict(self.cli, ref='wrong-ref'), dict(self.mcp, role='director'))
        alerts = self.alerts()
        self.assertIn('no successful CLI revision read observed', alerts)
        self.assertIn('no successful MCP revision read observed', alerts)
        self.assertIn('work event ref mismatch', alerts)
        self.assertIn('work event role mismatch', alerts)

    def test_unrelated_unsuccessful_and_lifecycle_events_do_not_qualify(self):
        self.events(dict(kind='command', command='status'),
                    dict(self.cli, outcome='not_found'),
                    dict(kind='mcp_tool', tool='vepo_search'),
                    dict(self.mcp, outcome='error'))
        self.events(self.cli, self.mcp, folder='lifecycle')
        self.events(self.cli, self.mcp, folder='setup')
        alerts = self.alerts()
        self.assertIn('no successful CLI revision read observed', alerts)
        self.assertIn('no successful MCP revision read observed', alerts)

    def test_dirty_and_unknown_reads_do_not_fill_missing_pinned_surfaces(self):
        dirty = self.build | {"dirty": True}
        unknown = {"sha": "unknown", "dirty": False}
        for event, source in [(self.cli, "CLI"), (self.mcp, "MCP")]:
            other = self.mcp if source == "CLI" else self.cli
            counterpart = "MCP" if source == "CLI" else "CLI"
            for build in [dirty, unknown]:
                with self.subTest(surface=source, build=build):
                    self.events(event | {"build": build}, other)
                    result = summary("algebra", self.run)
                    self.assertIn(f"no successful {source} revision read observed", result["alerts"])
                    self.assertNotIn(f"no successful {counterpart} revision read observed", result["alerts"])
                    self.assertIn("build mismatch", result["alerts"])
                    self.assertEqual(result["counts"]["command"], 1)
                    self.assertEqual(result["counts"]["mcp_tool"], 1)

                    self.events(event | {"build": build}, other, event)
                    self.assertEqual(self.alerts(), ["build mismatch"])

    def test_malformed_build_cannot_supply_revision_evidence(self):
        malformed = self.build | {"dirty": "false"}
        self.events(self.cli | {"build": malformed}, self.mcp)
        result = summary("algebra", self.run)
        self.assertIn("no successful CLI revision read observed", result["alerts"])
        self.assertIn("incomplete events", result["alerts"])
        self.assertEqual(result["counts"]["unreadable"], 1)

    def test_partition_counts_and_failures_by_emitting_build(self):
        dirty = self.build | {"dirty": True}
        unknown = {"sha": "unknown", "dirty": False}
        self.events(self.cli,
                    self.mcp | {"build": dirty, "outcome": "not_found"},
                    {"kind": "command", "command": "status", "build": unknown},
                    {"kind": "save", "build": self.build | {"dirty": "false"}})
        self.events({"kind": "save", "outcome": "lease"}, self.cli | {"build": dirty},
                    folder="lifecycle")
        record = summary("algebra", self.run)
        self.assertEqual(record["counts"], {"command": 2, "mcp_tool": 1, "save": 1,
                                            "unreadable": 1})
        self.assertEqual(record["failures"], {"vepo_read/not_found": 1, "save/lease": 1})
        self.assertEqual(record["by_build"], {
            "example": {"counts": {"command": 1, "save": 1}, "failures": {"save/lease": 1}},
            "example-dirty": {"counts": {"mcp_tool": 1}, "failures": {"vepo_read/not_found": 1}},
            "unknown": {"counts": {"command": 1}, "failures": {}},
        })
        self.assertIn("build mismatch", record["alerts"])
        self.assertIn("no successful MCP revision read observed", record["alerts"])

    def test_legacy_stale_and_misattributed_checkins_alert(self):
        self.events(self.cli, self.mcp)
        revision_alert = 'live revision evidence missing or mismatched'
        for field in ('cli_id', 'mcp_id'):
            with self.subTest(field=field):
                missing = {key: value for key, value in self.checkin.items() if key != field}
                self.write('checkin.json', missing)
                self.assertIn(revision_alert, self.alerts())
                self.write('checkin.json', self.checkin | {field: 'b' * 64})
                self.assertIn(revision_alert, self.alerts())
        self.write('checkin.json', self.checkin | {'run': 'older-run'})
        self.assertIn('check-in mismatch', self.alerts())

    def test_matching_short_ids_are_not_revision_evidence(self):
        self.events(self.cli, self.mcp)
        short = self.head[:12]
        self.write('verified.json', self.receipt | {'head': short})
        self.write('checkin.json', self.checkin | {'cli_id': short, 'mcp_id': short})
        self.assertIn('live revision evidence missing or mismatched', self.alerts())

    def test_diagnostic_and_sync_fixtures_remain_separate(self):
        self.run = self.root / 'Operations' / 'Tests' / 'algebra' / 'diagnostic'
        self.run.mkdir(parents=True)
        self.write('verified.json', self.receipt)
        self.events(self.cli, self.mcp)
        self.assertEqual(self.alerts(), [])
        self.run = self.root / 'Operations' / 'Tests' / 'sync' / 'diagnostic'
        self.run.mkdir(parents=True)
        self.events(self.cli, self.mcp)
        self.assertEqual(summary('sync', self.run)['alerts'], [])


if __name__ == '__main__':
    unittest.main()
