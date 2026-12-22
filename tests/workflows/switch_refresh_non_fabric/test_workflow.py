"""Offline checks for the non-fabric batch workflow; never contact a controller."""

from pathlib import Path
import copy
import os
import re
import subprocess
import sys
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = ROOT / "workflows" / "switch_refresh_non_fabric"


class NonFabricSwitchRefreshWorkflowTests(unittest.TestCase):
    def run_offline_cases(self, cases):
        """Execute real built-in assertions with synthetic data, without APIs."""
        tasks = []
        for label, variables, checks, expected_success in cases:
            tasks.append({"name": label + " fixtures", "ansible.builtin.set_fact": variables})
            tasks.append({"ansible.builtin.set_fact": {"guard_rejected": False}})
            tasks.append({
                "name": label,
                "block": checks,
                "rescue": [{"ansible.builtin.set_fact": {"guard_rejected": True}}],
            })
            tasks.append({"name": label + " expected outcome", "ansible.builtin.assert": {
                "that": ["not guard_rejected" if expected_success else "guard_rejected"]}})
        with tempfile.TemporaryDirectory(prefix="nonfabric-offline-") as directory:
            path = Path(directory) / "checks.yml"
            path.write_text(yaml.safe_dump([{
                "name": "Offline workflow guards", "hosts": "localhost",
                "connection": "local", "gather_facts": False, "tasks": tasks,
            }]))
            env = dict(os.environ, ANSIBLE_LOCAL_TEMP=directory + "/local",
                       ANSIBLE_REMOTE_TEMP=directory + "/remote", ANSIBLE_NOCOLOR="1")
            command = [str(Path(sys.executable).with_name("ansible-playbook")),
                       "-i", "localhost,", str(path)]
            result = subprocess.run(command, env=env, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True, timeout=90)
            self.assertEqual(result.returncode, 0, result.stdout)

    @staticmethod
    def mapping(number):
        return {
            "name": "pair-" + str(number),
            "old": {"management_ip": "192.0.2." + str(number),
                    "serial_number": "OLD" + str(number)},
            "new": {"serial_number": "NEW" + str(number)},
            "logical_identity": {"hostname": "switch-" + str(number),
                                 "management_ip": "192.0.2." + str(number)},
        }

    def test_actual_preflight_accepts_single_and_two_pairs(self):
        checks = yaml.safe_load((WORKFLOW / "tasks" / "validate_inputs.yml").read_text())
        self.run_offline_cases([
            ("accept {} mappings".format(count), {
                "switch_refresh_non_fabric_batches": [{"name": "batch", "device_mapping": [
                    self.mapping(index) for index in range(1, count + 1)]}],
            }, checks, True) for count in (1, 2)
        ])

    def test_actual_preflight_rejects_collisions_and_unsafe_names(self):
        checks = yaml.safe_load((WORKFLOW / "tasks" / "validate_inputs.yml").read_text())
        cases = []
        for field in ("management_ip", "serial_number"):
            mappings = [self.mapping(1), self.mapping(2)]
            mappings[1]["old"][field] = mappings[0]["old"][field]
            if field == "management_ip":
                mappings[1]["logical_identity"][field] = mappings[0]["old"][field]
            cases.append(("duplicate source " + field, {
                "switch_refresh_non_fabric_batches": [{"name": "batch", "device_mapping": mappings}],
            }, checks, False))
        for label, change in (
            ("replacement serial collision", lambda m: m[1]["new"].update(serial_number="NEW1")),
            ("cross-paired serial", lambda m: m[1]["new"].update(serial_number="OLD1")),
            ("unsafe artifact name", lambda m: m[1].update(name="../other")),
            ("different logical IP", lambda m: m[1]["logical_identity"].update(management_ip="192.0.2.99")),
        ):
            mappings = [self.mapping(1), self.mapping(2)]
            change(mappings)
            cases.append((label, {"switch_refresh_non_fabric_batches": [
                {"name": "batch", "device_mapping": mappings}]}, checks, False))
        self.run_offline_cases(cases)

    def test_source_identity_guard_checks_current_owner_before_mutation(self):
        source = yaml.safe_load((WORKFLOW / "tasks" / "verify_source_identity.yml").read_text())
        assertion = source[-1]
        cases = []
        for label, response, passed in (
            ("correct source", [{"serialNumber": "OLD1", "managementIpAddress": "192.0.2.1"}], True),
            ("replacement owns old IP", [{"serialNumber": "NEW1", "managementIpAddress": "192.0.2.1"}], False),
            ("source missing", [], False),
        ):
            cases.append((label, {"refresh_batch": {"name": "batch"},
                                 "refresh_mapping": self.mapping(1),
                                 "source_identity_inventory": {"json": {"response": response}}},
                          [assertion], passed))
        self.run_offline_cases(cases)
        for filename, mutation in (
            ("capture_pair.yml", "Generate replacement configuration from source deployment history"),
            ("remove_pair.yml", "Delete source-owned templates when explicitly listed"),
        ):
            tasks = yaml.safe_load((WORKFLOW / "tasks" / filename).read_text())
            guard = next(i for i, task in enumerate(tasks)
                         if task.get("ansible.builtin.include_tasks") == "verify_source_identity.yml")
            self.assertLess(guard, [task["name"] for task in tasks].index(mutation))
        for task in source[:-1]:
            self.assertIs(task["no_log"], True)
            self.assertIn("non_fabric_controller.verify", task["ansible.builtin.uri"]["validate_certs"])

    def test_actual_checkpoints_reject_wrong_pair_or_incomplete_claim(self):
        cases = []
        definitions = (
            ("claim_pair.yml", "Require source-removal checkpoint for this mapping",
             "source_removal_record", {
                 "batch": "batch", "mapping": "pair-1", "source_serial_number": "OLD1",
                 "source_management_ip": "192.0.2.1", "controller_records_removed": True},
             ("mapping", "source_serial_number", "controller_records_removed")),
            ("restore_pair.yml", "Require a completed replacement checkpoint for this mapping",
             "replacement_claim_record", {
                 "batch": "batch", "mapping": "pair-1", "replacement_serial_number": "NEW1",
                 "logical_hostname": "switch-1", "logical_management_ip": "192.0.2.1",
                 "pnp_provisioned": True, "inventory_managed_reachable": True},
             ("mapping", "replacement_serial_number", "pnp_provisioned", "inventory_managed_reachable")),
        )
        for filename, name, variable, record, fields in definitions:
            tasks = yaml.safe_load((WORKFLOW / "tasks" / filename).read_text())
            check = next(task for task in tasks if task["name"] == name)
            fixtures = {"refresh_batch": {"name": "batch"}, "refresh_mapping": self.mapping(1)}
            cases.append((filename + " matching checkpoint", dict(fixtures, **{variable: record}), [check], True))
            for field in fields:
                invalid = copy.deepcopy(record)
                invalid[field] = False if isinstance(invalid[field], bool) else "wrong"
                cases.append((filename + " rejects " + field,
                              dict(fixtures, **{variable: invalid}), [check], False))
        self.run_offline_cases(cases)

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

    def test_claim_checkpoint_follows_real_readiness_checks(self):
        tasks = yaml.safe_load((WORKFLOW / "tasks" / "claim_pair.yml").read_text())
        names = [task["name"] for task in tasks]
        required = (
            "Wait for replacement PnP completion or a terminal error",
            "Require successful PnP provisioning",
            "Wait for replacement to appear in inventory by serial",
            "Wait for replacement inventory identity and management readiness",
        )
        checkpoint = names.index("Record sanitized replacement claim checkpoint")
        for name in required:
            self.assertLess(names.index(name), checkpoint)
        readiness = next(task for task in tasks if task["name"] == required[-1])
        for field in ("serialNumber", "managementIpAddress", "hostname",
                      "reachabilityStatus", "collectionStatus"):
            self.assertIn(field, readiness["until"])
        self.assertIn("Managed", readiness["until"])
        self.assertIn("Reachable", readiness["until"])
        self.assertIn("switch_refresh_non_fabric_readiness_retries", readiness["retries"])

    def test_inventory_readiness_retries_incomplete_identity_without_error(self):
        tasks = yaml.safe_load((WORKFLOW / "tasks" / "claim_pair.yml").read_text())
        readiness = next(task for task in tasks if task["name"] ==
                         "Wait for replacement inventory identity and management readiness")
        ready = {"serialNumber": "NEW1", "managementIpAddress": "192.0.2.1",
                 "hostname": "switch-1.example.test", "reachabilityStatus": "Reachable",
                 "collectionStatus": "Managed"}
        responses = [("no inventory yet", [], False), ("managed identity", [ready], True)]
        for field in ready:
            for value in (None, "wrong"):
                row = dict(ready, **{field: value})
                responses.append((field + " " + str(value), [row], False))
            row = dict(ready)
            del row[field]
            responses.append((field + " missing", [row], False))
        cases = []
        for label, response, expected in responses:
            cases.append((label, {
                "refresh_mapping": self.mapping(1),
                "replacement_inventory_status": {"json": {"response": response}},
            }, [
                {"ansible.builtin.set_fact": {"inventory_ready": "{{ " + readiness["until"] + " }}"}},
                {"ansible.builtin.assert": {"that": ["inventory_ready | bool" if expected
                                                       else "not (inventory_ready | bool)"]}},
            ], True))
        self.run_offline_cases(cases)

    def test_readiness_api_calls_preserve_tls_and_hide_tokens(self):
        tasks = yaml.safe_load((WORKFLOW / "tasks" / "claim_pair.yml").read_text())
        api_tasks = [task for task in tasks if "ansible.builtin.uri" in task]
        self.assertGreater(len(api_tasks), 0)
        for task in api_tasks:
            uri = task["ansible.builtin.uri"]
            self.assertTrue(uri["url"].startswith("https://"))
            self.assertIn("non_fabric_controller.verify", uri["validate_certs"])
            self.assertIn("catalyst_center_ca_path", uri["ca_path"])
            self.assertIs(task["no_log"], True)


if __name__ == "__main__":
    unittest.main()
