# Offline Workflow Tests

Run from the repository root with Python, Yamale, PyYAML and Ansible installed
in the selected virtual environment:

```bash
python -m unittest discover -s tests/workflows/switch_refresh_sda_fabric_border -p 'test_*.py'
python -m unittest discover -s tests/workflows/switch_refresh_sda_fabric_edge_same_ip -p 'test_*.py'
```

Border tests execute wrapper playbooks against a temporary stub collection.
Same-IP tests validate schema inputs, inspect approval/phase wiring and execute
both wrappers with a stub role using both controller variable naming formats. Neither
suite invokes a live Catalyst Center. These are development regression tests,
not a prerequisite automatically executed by dashboard workflow launches.

For same-IP server runs, select a persistent writable snapshot path. The samples
use `/var/lib/catalystcenter-runner/snapshots/sameip`; use the demo state directory
for 8601. Keep snapshot paths consistent across phases. Do not change paths or
batch mappings to resume a previously captured operation.
