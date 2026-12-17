"""Offline checks for the non-fabric batch workflow; never contact a controller."""

from pathlib import Path
import re
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = ROOT / "workflows" / "switch_refresh_non_fabric"


class NonFabricSwitchRefreshWorkflowTests(unittest.TestCase):
    def test_two_pair_sample_uses_batch_mapping(self):
        data = yaml.safe_load(
            (WORKFLOW / "vars" / "switch_refresh_non_fabric_inputs.yml").read_text()
        )
        batches = data["switch_refresh_non_fabric_batches"]
        self.assertEqual(len(batches), 1)
        self.assertEqual(len(batches[0]["device_mapping"]), 2)
        self.assertEqual(
            {mapping["name"] for mapping in batches[0]["device_mapping"]},
            {"pair-1", "pair-2"},
        )

    def test_each_phase_iterates_all_batches(self):
        for playbook_name in (
            "01_capture_source.yml",
            "02_remove_source.yml",
            "03_claim_replacement.yml",
            "04_restore_configuration.yml",
        ):
            play = yaml.safe_load((WORKFLOW / "playbook" / playbook_name).read_text())[0]
            batch_tasks = [
                task for task in play["tasks"]
                if task.get("loop") == "{{ switch_refresh_non_fabric_batches }}"
            ]
            self.assertEqual(len(batch_tasks), 1, playbook_name)
            self.assertEqual(batch_tasks[0]["loop_control"]["loop_var"], "refresh_batch")

    def test_pair_tasks_call_pr85_once_per_mapping(self):
        capture = (WORKFLOW / "tasks" / "capture_pair.yml").read_text()
        restore = (WORKFLOW / "tasks" / "restore_pair.yml").read_text()
        self.assertIn("switch_refresh_non_fabric_playbook_config_generator", capture)
        self.assertIn("switch_refresh_non_fabric_workflow_manager", restore)
        self.assertIn("/{{ refresh_mapping.name }}/generated_refresh.yml", capture)
        self.assertIn("/{{ refresh_mapping.name }}/reviewed_refresh.yml", restore)

    def test_destructive_phases_require_approval(self):
        expectations = {
            "02_remove_source.yml": "source_removal_approved",
            "03_claim_replacement.yml": "identity_handoff_approved",
            "04_restore_configuration.yml": "restore_approved",
        }
        for playbook_name, approval in expectations.items():
            text = (WORKFLOW / "playbook" / playbook_name).read_text()
            self.assertIn(approval, text)
            self.assertIn("default(false)", text)

    def test_multi_device_preflight_rejects_identity_collisions(self):
        text = (WORKFLOW / "tasks" / "validate_inputs.yml").read_text()
        for identity_list in (
            "refresh_batch_names",
            "refresh_mapping_keys",
            "refresh_source_ips",
            "refresh_source_serials",
            "refresh_replacement_serials",
            "refresh_logical_hostnames",
        ):
            self.assertIn("{} | unique | length".format(identity_list), text)
        self.assertIn("intersect(refresh_replacement_serials)", text)
        self.assertIn("no_log: true", text)

    def test_workflow_contains_no_lab_values_or_plaintext_credentials(self):
        text = "\n".join(
            path.read_text()
            for path in WORKFLOW.rglob("*")
            if path.is_file()
        )
        forbidden = (
            r"10\.195\.",
            r"204\.1\.",
            r"Cisco#",
            r"Lablab",
            r"C1sco",
            r"(?:FJC|FCW)[0-9A-Z]{6,}",
        )
        for pattern in forbidden:
            self.assertIsNone(re.search(pattern, text), pattern)


if __name__ == "__main__":
    unittest.main()
