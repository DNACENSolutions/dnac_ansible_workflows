"""Offline same-IP schema and wrapper checks; never contact a controller."""
import copy
from pathlib import Path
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


if __name__ == '__main__':
    unittest.main()
