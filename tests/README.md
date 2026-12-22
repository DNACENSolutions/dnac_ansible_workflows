# Offline Workflow Tests

Run from the repository root with Python, Yamale, PyYAML and Ansible installed
in the selected virtual environment:

```bash
python -m unittest discover -s tests/workflows/switch_refresh_sda_fabric_border -p 'test_*.py'
python -m unittest discover -s tests/workflows/switch_refresh_sda_fabric_edge_same_ip -p 'test_*.py'
python -m unittest discover -s tests/workflows/switch_refresh_non_fabric -p 'test_*.py'
```

Border tests execute wrapper playbooks against a temporary stub collection.
Same-IP tests validate schema inputs, inspect approval/phase wiring and execute
both wrappers with a stub role using both controller variable naming formats. No
suite invokes a live Catalyst Center. These are development regression tests,
not a prerequisite automatically executed by dashboard workflow launches.

Non-fabric tests verify the two-pair batch sample, per-phase iteration, PR85
generator/deployer wiring, destructive-phase approvals, isolated artifact paths,
and absence of committed lab values or plaintext credentials. They are offline.
They also execute the real Ansible preflight assertions for single/two-pair
inputs, identity collisions, wrong source ownership and mismatched/incomplete
checkpoints. API responses in these tests are synthetic; they do not replace
live end-to-end testing.

For same-IP server runs, select a persistent writable snapshot path. The samples
use `/var/lib/catalystcenter-runner/snapshots/sameip`; use the demo state directory
for 8601. Keep snapshot paths consistent across phases. Do not change paths or
batch mappings to resume a previously captured operation.
