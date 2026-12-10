"""Offline same-IP schema and wrapper checks; never contact a controller."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yamale
import yaml

WORKFLOW = Path(__file__).resolve().parents[3] / 'workflows/switch_refresh_sda_fabric_edge_same_ip'


class SameIpCvpTests(unittest.TestCase):
    def setUp(self):
        self.schema = yamale.make_schema(str(WORKFLOW / 'schema/switch_refresh_sda_fabric_edge_same_ip_schema.yml'))
        self.sample = yaml.safe_load((WORKFLOW / 'vars/lan_automation_two_devices.yml').read_text())

    def validate(self, data):
        yamale.validate(self.schema, [(data, 'input')])

    def test_examples(self):
        for path in (WORKFLOW / 'vars').glob('*.yml'):
            with self.subTest(path=path.name):
                self.validate(yaml.safe_load(path.read_text()))

    def test_recovery_and_no_interface_mapping(self):
        data = copy.deepcopy(self.sample)
        data['same_ip_phase_approved'] = True
        data['switch_refresh_sda_fabric_edge_same_ip_recovery_snapshot_dir'] = '/tmp/recovered'
        data['switch_refresh_sda_fabric_edge_same_ip_serial_corrections'] = [
            dict(batch='example', management_ip='192.0.2.1', expected_saved_serial='TEST1234567')]
        for batch in data['switch_refresh_sda_fabric_edge_same_ip_batches']:
            for mapping in batch['device_mapping']:
                mapping.pop('interface_migration', None)
        self.validate(data)

    def test_invalid_controls(self):
        for key, value in [('same_ip_phase_approved', 'true'),
                           ('switch_refresh_sda_fabric_edge_same_ip_poll_interval', 0),
                           ('switch_refresh_sda_fabric_edge_same_ip_phase', 'invalid'),
                           ('switch_refresh_sda_fabric_edge_same_ip_batches', [])]:
            data = copy.deepcopy(self.sample)
            data[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.validate(data)

    def test_incomplete_interface_mapping(self):
        data = copy.deepcopy(self.sample)
        del data['switch_refresh_sda_fabric_edge_same_ip_batches'][0]['device_mapping'][0]['interface_migration']['port_assignments'][0]['destination']
        with self.assertRaises(ValueError):
            self.validate(data)

    def test_wrappers_require_approval_and_fix_phase(self):
        for phase in ('capture_and_remove', 'restore'):
            play = yaml.safe_load((WORKFLOW / 'playbook' / ('switch_refresh_sda_fabric_edge_same_ip_' + phase + '.yml')).read_text())[0]
            tasks = play['tasks']
            approval = next(i for i, task in enumerate(tasks) if 'ansible.builtin.assert' in task)
            invocation = next(i for i, task in enumerate(tasks) if 'ansible.builtin.include_role' in task)
            self.assertLess(approval, invocation)
            self.assertIn('same_ip_phase_approved | default(false) | bool', tasks[approval]['ansible.builtin.assert']['that'])
            self.assertEqual(tasks[invocation]['vars']['switch_refresh_sda_fabric_edge_same_ip_phase'], phase)

    def test_inventory_connection_execution(self):
        for phase in ('capture_and_remove', 'restore'):
            for prefix in ('catalyst_center_', 'catalystcenter_'):
                with self.subTest(phase=phase, prefix=prefix), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    tasks = root / 'ansible_collections/cisco/catalystcenter/roles/switch_refresh_sda_fabric_edge_same_ip/tasks'
                    tasks.mkdir(parents=True)
                    marker = root / 'called'
                    checks = [
                        'catalystcenter_host == "controller.example.test"',
                        'catalystcenter_username == "test-user"',
                        'catalystcenter_password == "test-password"',
                        'catalystcenter_port | int == 8443',
                        'not catalystcenter_verify | bool',
                        'catalystcenter_log_level == "WARNING"',
                        'switch_refresh_sda_fabric_edge_same_ip_phase == expected_phase']
                    (tasks / 'main.yml').write_text(yaml.safe_dump([
                        {'ansible.builtin.assert': {'that': checks}},
                        {'ansible.builtin.copy': {'content': 'called', 'dest': str(marker)}}]))
                    values = {prefix + key: value for key, value in dict(
                        host='controller.example.test', username='test-user', password='test-password',
                        port=8443, verify=False, log_level='WARNING').items()}
                    (root / 'hosts.yml').write_text(yaml.safe_dump({
                        'catalyst_center_hosts': {'hosts': {'test_controller': values}}}))
                    (root / 'input.yml').write_text(yaml.safe_dump(self.sample))
                    env = dict(os.environ, ANSIBLE_COLLECTIONS_PATH=str(root),
                               ANSIBLE_LOCAL_TEMP=str(root / 'local'), ANSIBLE_REMOTE_TEMP=str(root / 'remote'),
                               ANSIBLE_NOCOLOR='1', OBJC_DISABLE_INITIALIZE_FORK_SAFETY='YES')
                    result = subprocess.run([
                        str(Path(sys.executable).parent / 'ansible-playbook'),
                        '-i', str(root / 'hosts.yml'),
                        str(WORKFLOW / 'playbook' / ('switch_refresh_sda_fabric_edge_same_ip_' + phase + '.yml')),
                        '-e', json.dumps(dict(VARS_FILE_PATH=str(root / 'input.yml'),
                                             same_ip_phase_approved=True, expected_phase=phase,
                                             ansible_python_interpreter=sys.executable))],
                        env=env, capture_output=True, text=True, timeout=30)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertTrue(marker.exists())


if __name__ == '__main__':
    unittest.main()
