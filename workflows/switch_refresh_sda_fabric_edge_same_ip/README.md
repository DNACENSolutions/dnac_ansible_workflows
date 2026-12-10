# SDA Fabric Edge Switch Refresh - Same Management IP

## Overview

The same-IP SDA fabric edge refresh workflow replaces one or more existing
fabric edge switches while reusing their management IP addresses and preserving
supported Catalyst Center configuration.

This workflow wraps
`cisco.catalystcenter.switch_refresh_sda_fabric_edge_same_ip` and provides two
separate phase playbooks:

Both wrappers accept Inventory connection variables named `catalyst_center_*`
or `catalystcenter_*`, preferring the former when both are defined. They resolve
credentials before invoking the role without logging their values. Environment
lookups in Inventory still require the corresponding job environment variables.

| Phase | Purpose |
| --- | --- |
| **Capture and Remove** | Capture and validate old-device configuration, save durable recovery manifests, and remove old controller configuration and identities. |
| **Restore** | Validate the saved capture, onboard the replacements at the reused IPs, restore supported intent, verify results, and record completion. |

This workflow is intended for replacements that must retain the existing
management IP addresses. It captures the source configuration before removal
and restores supported intent after the replacements are ready.

> **Maintenance window:** Capture and Remove deletes old-device configuration
> from Catalyst Center. Before Restore, isolate the old switches and prepare the
> replacement connections and management access. Retain console or out-of-band
> access throughout the change.

**Package status:** Draft. Input schema and offline tests are provided; this
package is not independently live validated or Cisco-certified. Sample vars
require environment review.

## Workflow Capabilities

- Process multiple old/replacement mappings as one batch.
- Capture supported inventory, wired provisioning, fabric membership, original
  host-port cleanup data, and mapped replacement host-port intent.
- Preserve protected snapshots before controller teardown.
- Onboard replacements using Discovery or LAN Automation.
- Validate replacement IP, serial, UUID, hostname, collection and management state.
- Restore inventory role, provisioning, fabric edge membership and supported
  host-port/port-channel intent.
- Verify restored configuration and save durable checkpoints for continuation.
- Optionally prepare a golden image before LAN Automation when supported by the
  installed role and explicitly configured.

The wrapper does not provide automatic rollback or replace a complete device
configuration backup.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Workflow Structure](#workflow-structure)
- [Collection Requirements](#collection-requirements)
- [Catalyst Center Inventory](#catalyst-center-inventory)
- [Mandatory Input Information](#mandatory-input-information)
- [Configure the Variables File](#configure-the-variables-file)
- [Discovery and LAN Automation](#discovery-and-lan-automation)
- [Discovery Input Example](#discovery-input-example)
- [LAN Automation Input Example](#lan-automation-input-example)
- [Input and Syntax Validation](#input-and-syntax-validation)
- [Executing Capture and Remove](#executing-capture-and-remove)
- [Physical and Management-IP Handoff](#physical-and-management-ip-handoff)
- [Executing Restore](#executing-restore)
- [Final Validation](#final-validation)
- [Manifest Storage and Recovery](#manifest-storage-and-recovery)
- [Logging](#logging)
- [Optional SWIM](#optional-swim)
- [Runner Considerations](#runner-considerations)
- [Troubleshooting and Stop Conditions](#troubleshooting-and-stop-conditions)
- [Success Criteria](#success-criteria)

## Prerequisites

- A supported Catalyst Center release, API access and an appropriately permitted
  automation account.
- A tested collection containing the same-IP role and its generator dependencies.
- The target fabric scope, virtual networks, pools and host-port intent exist.
- Old device IPs resolve to the intended source serials and fabric identities.
- Full required source intent is available through controller APIs; retained data
  for an unreachable source must be evaluated rather than presumed complete.
- Replacement serials, platform/software support, physical topology and mappings
  are reviewed before capture.
- A durable, writable snapshot directory is available on the control node.
- Known-good device backups, traffic baselines and an approved manual recovery
  procedure exist.
- No conflicting refresh, Discovery, LAN Automation or provisioning jobs are
  changing these devices.

Verify that the selected software image and boot mode are supported by the
replacement platform and Catalyst Center release.

### Device Prechecks

```text
show inventory
show version
show boot
show ip interface brief
show cdp neighbors
show isis neighbors
show system mtu
show ip ssh
show running-config | section line vty
show snmp user
show snmp group
```

Before destructive work, establish which physical devices currently own each
management IP. A reused IP alone is not adequate identity evidence.

## Workflow Structure

Paths are relative to the IaC repository root.

| Path | Purpose |
| --- | --- |
| `workflows/switch_refresh_sda_fabric_edge_same_ip/playbook/switch_refresh_sda_fabric_edge_same_ip_capture_and_remove.yml` | Capture and remove old devices. |
| `workflows/switch_refresh_sda_fabric_edge_same_ip/playbook/switch_refresh_sda_fabric_edge_same_ip_restore.yml` | Restore or continue replacement onboarding/configuration. |
| `workflows/switch_refresh_sda_fabric_edge_same_ip/vars/discovery_two_devices.yml` | Two-device Discovery example. |
| `workflows/switch_refresh_sda_fabric_edge_same_ip/vars/lan_automation_two_devices.yml` | Two-device historical LAN Automation example. |
| `workflows/switch_refresh_sda_fabric_edge_same_ip/inventory/hosts.yml` | Environment-backed controller inventory template. |
| `workflows/switch_refresh_sda_fabric_edge_same_ip/description.json` | Workflow metadata. |

Both playbooks require explicit phase approval through
`same_ip_phase_approved`. Pass it as a JSON boolean, as shown in the commands.

## Collection Requirements

The playbooks use the installed collection. A nearby development checkout is
not automatically executed.

```bash
ansible-galaxy collection list cisco.catalystcenter
ls ~/.ansible/collections/ansible_collections/cisco/catalystcenter/roles/switch_refresh_sda_fabric_edge_same_ip/
```

Install the collection built from the reviewed source revision. Record its commit
and archive filename in the test evidence; a development version number alone is
not sufficient. Rebuilding without installing does not update the executing role.

## Catalyst Center Inventory

The bundled inventory defines `catalyst_center_hosts` and uses the collection's
`catalystcenter_*` connection names. It reads:

- `CATALYST_CENTER_HOST`
- `CATALYST_CENTER_USERNAME`
- `CATALYST_CENTER_PASSWORD`

Populate these securely in the runner environment. Discovery switch secrets are
separate and are referenced as `vault_*` variables by the Discovery sample.

TLS verification is enabled in the inventory. Configure CA trust. Only for a
reviewed lab exception, add:

```bash
-e '{"catalystcenter_verify": false}'
```

Do not place plaintext secrets in committed vars, console output or issue
attachments. Use ordinary ASCII quotation marks in YAML, not smart quotes.

## Mandatory Input Information

| Input | Requirement |
| --- | --- |
| Batch name | Stable unique name identifying this capture and restore. |
| Fabric hierarchy | Exact existing scope accepted by the installed role. |
| Management IP | Current old-device address, reused by its replacement. |
| Replacement serial | Actual replacement hardware serial, not the old device serial. |
| Onboarding method | `discovery` or `lan_automation`, selected before capture. |
| Interface mappings | Actual captured source intent mapped to existing replacement interfaces. |
| Snapshot directory | Same durable absolute path for both phases. |
| Credentials | Controller credentials plus credentials needed by the selected onboarding method. |

Use a fabric hierarchy supported by the installed same-IP role. Confirm
fabric-zone support before selecting a zone hierarchy.

## Configure the Variables File

Choose one bundled vars file and review it before execution. The examples use
lab identities and intentionally minimal port mappings; they are not a complete
migration of the lab's original configuration.

Key controls:

```yaml
switch_refresh_sda_fabric_edge_same_ip_snapshot_dir: /absolute/durable/path/sameip
switch_refresh_sda_fabric_edge_same_ip_config_verify: true
switch_refresh_sda_fabric_edge_same_ip_swim_enabled: false
switch_refresh_sda_fabric_edge_same_ip_timeout: 1200
switch_refresh_sda_fabric_edge_same_ip_poll_interval: 10
```

A device mapping associates the reused IP with a new physical identity:

```yaml
device_mapping:
  - management_ip: "204.1.2.5"
    replacement_serial_number: "FVH2947LA9K"
    interface_migration:
      only_mapped: true
      port_assignments:
        - source: GigabitEthernet1/0/5
          destination: GigabitEthernet1/0/5
      port_channels: []
```

When `only_mapped: true`, only listed source interfaces are migrated. Review all
required ports before removal. Destinations must be unique across assignments
and port-channel mappings within each device. A physical interface existing on
the switch does not prove that Catalyst Center has a source assignment for it.

Keep the approved inputs unchanged between phases. Do not fix a capture/restore
fingerprint mismatch by editing a manifest or silently changing batch names.

## Discovery and LAN Automation

| Requirement | Discovery | LAN Automation |
| --- | --- | --- |
| Replacement IP and routing before restore | Required | Established through selected onboarding settings |
| SSH and SNMP access | Preconfigure and verify | Supplied through controller onboarding |
| Seed discovery ports and eligible pools | Not required | Required |
| PnP-ready replacement | Not required | Required |
| Old-device historical LAN session | Not required | Required by the bundled historical example |
| Physical address isolation before reuse | Required | Required |

### Discovery Preparation

After Capture and Remove succeeds:

1. Isolate all old-device network paths.
2. Configure the replacement loopbacks with the captured management IPs.
3. Configure routed uplink pairs, unique IS-IS identities, matching MTU and
   required authentication.
4. Ensure controller-to-device and device-to-controller return routing.
5. Configure SSH/local authentication and SNMPv3 access matching the sample's
   credentials.
6. Verify Inventory reports the expected FQDN or its matching short hostname.
   This requires the updated collection; a different or repeated domain suffix
   remains invalid. Updating the CVP checkout does not install the collection.

For the documented lab topology, replacements can stay on IM Gi2/0/7 and
Gi2/0/8. Discovery does not require reusing historical LAN Automation ports.
If reusing old point-to-point subnets, first isolate old peers and remove the
conflicting addresses from IM's old interfaces. Do not change active uplinks
outside the approved maintenance procedure.

Do not configure fabric overlays or host-port intent manually as a substitute
for the role's restore phase.

### LAN Automation Preparation

The bundled LAN vars example reconstructs settings from controller-retained old
LAN Automation history. It does not contain explicit seed/pool overrides.

- Inspect generated `lan_automation.yml` before restore.
- Confirm pool names, requested address eligibility, seed IPs and discovery ports.
- Historical ports are not automatically remapped to differently cabled
  replacements.
- Prepare selected seed interfaces as eligible Default/L2 ports, then resync.
- Verify the correct serial list and PnP readiness.
- Confirm the assigned image matches the replacement platform.

The sample .5/.6 management addresses are not asserted to belong to this lab's
LAN pools. If matching history is unavailable or different ports/pools are
required, use a reviewed explicit override supported by the installed role
before the initial capture. Never retrofit an existing protected capture by hand.

## Discovery Input Example

Use Discovery when the replacements will have working management IPs, underlay
routing, captured hostnames and SSH/SNMP access before Restore.

The addresses below are documentation examples. Replace addresses, serials,
site hierarchy, snapshot path and mappings before the initial capture. Controller
connection settings belong in inventory; supply the referenced secrets through
Ansible Vault or another approved secret source.

```yaml
---
switch_refresh_sda_fabric_edge_same_ip_snapshot_dir: >-
  /var/lib/catalystcenter/sameip
switch_refresh_sda_fabric_edge_same_ip_config_verify: true
switch_refresh_sda_fabric_edge_same_ip_swim_enabled: false
switch_refresh_sda_fabric_edge_same_ip_timeout: 1200
switch_refresh_sda_fabric_edge_same_ip_poll_interval: 10

switch_refresh_sda_fabric_edge_same_ip_batches:
  - name: discovery-two-edge-refresh
    fabric_site_name_hierarchy: Global/USA/San Jose/BLDG23
    onboarding_method: discovery
    allow_empty_host_port_config: false

    new_devices:
      discovery:
        protocol_order: ssh
        retry: 2
        use_global_credentials: false
        discovery_specific_credentials:
          cli_credentials_list:
            - username: "{{ vault_switch_username }}"
              password: "{{ vault_switch_password }}"
              enable_password: "{{ vault_switch_enable_password }}"
          snmp_v3_credential:
            username: "{{ vault_snmp_username }}"
            snmp_mode: AUTHPRIV
            auth_type: SHA
            auth_password: "{{ vault_snmp_auth_password }}"
            privacy_type: AES128
            privacy_password: "{{ vault_snmp_privacy_password }}"

    device_mapping:
      - management_ip: "192.0.2.5"
        replacement_serial_number: "FVH2947LA9K"
        interface_migration:
          only_mapped: true
          port_assignments:
            - source: GigabitEthernet1/0/5
              destination: GigabitEthernet1/0/5
          port_channels: []
      - management_ip: "192.0.2.6"
        replacement_serial_number: "FVH2947LADJ"
        interface_migration:
          only_mapped: true
          port_assignments:
            - source: GigabitEthernet2/0/6
              destination: GigabitEthernet2/0/6
          port_channels: []
```

Each management IP identifies an old device during capture and its replacement
during restore. Isolate the old devices before configuring the reused addresses
on replacements. No LAN Automation pools or seed-port settings are needed for
Discovery.

## LAN Automation Input Example

Use LAN Automation when Catalyst Center should onboard the replacement through
PnP and configure its underlay. This example reuses seed, discovery-interface
and pool settings from the old device's matching controller-retained LAN
Automation history.

```yaml
---
switch_refresh_sda_fabric_edge_same_ip_snapshot_dir: >-
  /var/lib/catalystcenter/sameip
switch_refresh_sda_fabric_edge_same_ip_config_verify: true
switch_refresh_sda_fabric_edge_same_ip_swim_enabled: false
switch_refresh_sda_fabric_edge_same_ip_swim_config_verify: false
switch_refresh_sda_fabric_edge_same_ip_timeout: 1200
switch_refresh_sda_fabric_edge_same_ip_poll_interval: 10
switch_refresh_sda_fabric_edge_same_ip_lan_automation_timeout: 604800
switch_refresh_sda_fabric_edge_same_ip_lan_automation_poll_interval: 30

switch_refresh_sda_fabric_edge_same_ip_batches:
  - name: lan-automation-edge-refresh
    fabric_site_name_hierarchy: Global/Region/Campus/Building
    onboarding_method: lan_automation
    allow_empty_host_port_config: false
    device_mapping:
      - management_ip: "192.0.2.10"
        replacement_serial_number: "FCW1234A001"
        interface_migration:
          only_mapped: true
          port_assignments:
            - source: GigabitEthernet1/0/5
              destination: GigabitEthernet1/0/5
            - source: GigabitEthernet1/0/13
              destination: GigabitEthernet1/0/13
            - source: GigabitEthernet1/0/24
              destination: GigabitEthernet1/0/24
          port_channels:
            - source: GigabitEthernet1/0/14
              destination: GigabitEthernet1/0/14
            - source: GigabitEthernet1/0/15
              destination: GigabitEthernet1/0/15
            - source: GigabitEthernet1/0/16
              destination: GigabitEthernet1/0/16
            - source: GigabitEthernet1/0/17
              destination: GigabitEthernet1/0/17
```

Replace the documentation IP, example serial, fabric hierarchy and snapshot path
before capture. The management IP is the old device's current address to be reused
by the replacement, not a newly selected address. Include port-channel mappings
only for source interfaces with captured port-channel intent.

No pools or seed ports are entered in this historical-session format. Capture
retrieves them from Catalyst Center and saves the resulting onboarding
configuration. Inspect `lan_automation.yml` before restore and confirm:

- The old device has matching, usable LAN Automation history.
- The saved seed ports match the replacement's intended physical connection.
- The seed ports are eligible for discovery and the seed has been resynced.
- The reused management IP is eligible for the selected LAN pool.
- The replacement serial and assigned image match the intended hardware.

If history is unavailable, or replacement seed ports/pools differ, supply the
supported `new_devices.lan_automation_config` override before the initial capture.
An old device onboarded by ordinary Discovery may have no usable LAN Automation
history. Do not add overrides or change identity inputs to bypass an existing
manifest's fingerprint check.

Add further `device_mapping` entries to capture and restore multiple devices.
The bundled `vars/lan_automation_two_devices.yml` illustrates a two-device batch.
All timeout and polling controls shown above are in seconds;
`604800` permits a seven-day LAN Automation wait and should be reviewed against
the approved change window.
## Input and Syntax Validation

Run from the IaC repository root with the intended environment activated.

```bash
export CVP_DIR="$PWD/workflows/switch_refresh_sda_fabric_edge_same_ip"
export INVENTORY_PATH="$CVP_DIR/inventory/hosts.yml"
export INPUT_PATH="$CVP_DIR/vars/discovery_two_devices.yml"
```

To select historical LAN Automation instead, set `INPUT_PATH` to
`$CVP_DIR/vars/lan_automation_two_devices.yml` before capture and retain it.

Validate YAML and playbook syntax:

```bash
python -c 'import os,yaml; yaml.safe_load(open(os.environ["INPUT_PATH"])); print("YAML valid")'
ansible-playbook -i "$INVENTORY_PATH" "$CVP_DIR/playbook/switch_refresh_sda_fabric_edge_same_ip_capture_and_remove.yml" --syntax-check
ansible-playbook -i "$INVENTORY_PATH" "$CVP_DIR/playbook/switch_refresh_sda_fabric_edge_same_ip_restore.yml" --syntax-check
```

Validate basic input structure using the dedicated schema:

```bash
yamale -s "$CVP_DIR/schema/switch_refresh_sda_fabric_edge_same_ip_schema.yml" "$INPUT_PATH"
python -m unittest discover -s tests/workflows/switch_refresh_sda_fabric_edge_same_ip -p 'test_*.py'
```

The schema checks basic structure and types, not controller readiness. Detailed
Discovery, LAN Automation and golden-image settings, legacy input constraints,
IP/serial identities, uniqueness and recovery eligibility remain validated by
the installed role. Tests cover examples, invalid controls, recovery input,
interface structure and wrapper approval/phase wiring without a controller.
Syntax checks do not execute the dynamically included role or prove readiness.
The role rejects check mode; use syntax checks rather than presenting
`--check` as a dry run of capture/removal.

## Executing Capture and Remove

Proceed only after baseline review and maintenance approval.

```bash
ANSIBLE_LOG_PATH="$PWD/sameip-capture-$(date +%Y%m%d-%H%M%S).log" \
ansible-playbook \
  -i "$INVENTORY_PATH" \
  "$CVP_DIR/playbook/switch_refresh_sda_fabric_edge_same_ip_capture_and_remove.yml" \
  -e "VARS_FILE_PATH=$INPUT_PATH" \
  -e "ansible_python_interpreter=$(command -v python)" \
  -e @/absolute/path/secrets.vault.yml --ask-vault-pass \
  -e '{"same_ip_phase_approved": true}'
```

Replace the secrets path with your actual encrypted file. For historical LAN
Automation, omit Vault arguments only when no referenced secret requires them.
Controller credentials must still be available from the configured inventory.

Capture and Remove resolves identities, gathers and validates batch
configuration, publishes a protected manifest, removes original host ports,
removes fabric memberships and removes old inventory state with verification.
Checkpointed execution can skip work already completed.

Require a successful recap and a saved `awaiting_ip_release` checkpoint before
the normal customer handoff. An API returning `changed` does not itself prove
removal. Verify the old serials/UUIDs and fabric memberships are absent.

## Physical and Management-IP Handoff

- Isolate old switches physically or through an approved complete isolation plan.
- Controller removal does not erase switch configuration or release physical IPs.
- Prepare replacements for the selected method as described above.
- Move endpoint and uplink cables according to reviewed destination mappings.
- Keep console access, recovery media and the manual restoration plan available.
- Do not power up or reconnect old devices with conflicting IPs or routing IDs.

For Discovery, verify IS-IS adjacency and management routing before restore:

```text
show isis neighbors
show ip interface brief
show ip route <controller-address>
ping <controller-address> source Loopback0
show ip ssh
show snmp user
show snmp group
```

Ping is not proof of successful SSH/SNMP access. Verify the management path from
the controller network. Full hostname/domain convergence is part of replacement
readiness in the inspected role.

## Executing Restore

Use the same `INPUT_PATH`, batch names and snapshot directory used for capture.

```bash
ANSIBLE_LOG_PATH="$PWD/sameip-restore-$(date +%Y%m%d-%H%M%S).log" \
ansible-playbook \
  -i "$INVENTORY_PATH" \
  "$CVP_DIR/playbook/switch_refresh_sda_fabric_edge_same_ip_restore.yml" \
  -e "VARS_FILE_PATH=$INPUT_PATH" \
  -e "ansible_python_interpreter=$(command -v python)" \
  -e @/absolute/path/secrets.vault.yml --ask-vault-pass \
  -e '{"same_ip_phase_approved": true}'
```

Restore validates captured state, checks the old-device removal boundary, onboards
or validates replacements, waits for Inventory readiness, restores role and
provisioning, adds fabric membership, restores mapped host ports and verifies
readback. Both replacement identities must satisfy the batch checks.

Restore resumes from the saved checkpoint and skips completed operations where
supported.

## Final Validation

Require `failed=0`, `unreachable=0` and a `complete` batch checkpoint, then verify:

- Each management IP has exactly one expected replacement serial and UUID.
- Inventory collection and management are Managed, with expected hostname/FQDN.
- Inventory role, provisioning site and fabric edge membership match the capture.
- Required host-port and port-channel intent exists on mapped interfaces.
- Old fabric/inventory identities are absent.
- Underlay routes/adjacencies and endpoint addressing, authentication, policy,
  VN/shared-service paths and application tests pass.
- Logs, snapshots and test evidence are retained securely.

A successful playbook/configuration comparison is not proof of uninterrupted
traffic or complete service restoration.

## Manifest Storage and Recovery

For server execution, the sample root is
`/var/lib/catalystcenter-runner/snapshots/sameip`. On 8601 use a directory under
`/var/lib/catalystcenter-runner-demo` instead. Both phases must use the same
complete capture; moving execution hosts requires securely transferring that
capture, not creating an empty replacement directory.

For a supported phase-2 serial correction, use the original snapshot as the
source, a distinct recovery directory, and the exact incorrect saved serial:

```yaml
switch_refresh_sda_fabric_edge_same_ip_snapshot_dir: /protected/original
switch_refresh_sda_fabric_edge_same_ip_recovery_snapshot_dir: /protected/recovered
switch_refresh_sda_fabric_edge_same_ip_serial_corrections:
  - batch: example-batch
    management_ip: "192.0.2.10"
    expected_saved_serial: "WRONG123456"
```

The matching device mapping must contain the corrected replacement serial.
Use Restore, not capture-and-remove. The updated collection checks correction
eligibility and preserves the source snapshot. Do not manually edit manifests.

Manifests reside on the Ansible control node:

```text
<snapshot_dir>/<batch_name>/manifest.json
```

This is a path pattern, not a shell command. Captures also include files such as
`inventory.yml`, `provision.yml`, `fabric.yml`, `cleanup.yml`, `restore.yml`,
and, when applicable, `lan_automation.yml`.

Checkpoints include:

```text
captured -> ports_removed -> fabric_removed -> old_inventory_absent
-> awaiting_ip_release -> restore_started -> onboarded
-> inventory_ready -> provisioned -> fabric_added -> ports_restored -> complete
```

Older manifest schemas may use `lan_automated` instead of `onboarded`.

- Retain the exact snapshot root and batch name.
- Do not edit payload hashes, fingerprints, identities or checkpoint stages.
- Missing manifests cannot be recreated by running restore.
- A wrong snapshot root can look like a missing capture.
- If removal was interrupted, inspect the checkpoint and controller state before
  choosing the appropriate continuation phase.
- After `restore_started`, do not repeat capture/removal to recover replacements.
- Changing serials, mappings or onboarding method can invalidate the fingerprint.
  Obtain a supported correction procedure; do not delete the capture to bypass it.
- There is no automatic rollback. A fresh test requires an explicitly restored
  baseline, not merely a new directory.

Locks are local to the snapshot path/control-node filesystem; coordinate other
runners and snapshot roots separately. Remove a stale empty `.lock` with
`rmdir` only after confirming no owning refresh process or conflicting controller
work is active. Do not use recursive deletion on the snapshot root.

### Unreachable Old Devices

Capture and removal depend on the configuration available through Catalyst
Center and the controller APIs. If required data or removal verification fails,
preserve the manifest and resolve the reported error before continuing. Isolate
the old switch before its IP addresses are reused.

## Logging

The execution examples save timestamped Ansible output through
`ANSIBLE_LOG_PATH`. Sensitive tasks remain redacted by `no_log`.

Collection debug-log availability depends on the installed role. In the reviewed
revision, several calls explicitly disable module logging, so the parameters
below do not enable debug output for every operation. Ansible task logs remain
available through `ANSIBLE_LOG_PATH`.

Collection log parameters, when supported, are:

```yaml
catalystcenter_log: true
catalystcenter_log_level: DEBUG
catalystcenter_log_file_path: /absolute/protected/path/catalystcenter-debug.log
catalystcenter_log_append: true
```

These are local collection logs, not Catalyst Center server service logs.
Controller-side troubleshooting requires a separately collected support bundle.
Restrict access to logs and snapshots, redact secrets before sharing, and do not
disable `no_log` just to inspect a failed readiness condition.

## Optional SWIM

The samples disable same-IP SWIM. For LAN Automation, the role can optionally
import and golden-tag an image before onboarding when
`new_devices.golden_image` is configured. Review the installed role's supported
image settings before enabling this option.

Disabling role SWIM does not guarantee that an existing controller-side PnP
image assignment will be skipped. Inspect the exact assigned image and platform
before permitting activation. Never choose image compatibility from a hostname
or version number alone.

## Runner Considerations

Use the virtual environment containing the tested collection and SDK. On macOS,
if required by the runner:

```bash
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
```

Ctrl+Z suspends a job; it does not cancel it or release its lock. Aborting Ansible
does not automatically cancel operations already accepted by Catalyst Center.
Do not start overlapping runs or replace the installed collection while an
operation is active.

## Troubleshooting and Stop Conditions

| Condition | Required action |
| --- | --- |
| Smart-quote/Latin-1 authentication error | Correct loaded credential quotation marks without printing passwords. |
| Controller authentication or TLS fails | Verify credential sources, permissions and CA trust. |
| Duplicate destination or missing source assignment | Review mappings before initial capture; do not arbitrarily drop required ports. |
| Required source data unavailable | Stop before deletion and identify the missing API/configuration. |
| Old device Unreachable | Verify required controller data is available and review any capture or removal API error. |
| Lock already exists | Identify the owning running/suspended job before any cleanup. |
| Missing manifest | Verify snapshot root, batch name and completed phase-1 capture. |
| Fingerprint mismatch | Compare original inputs; preserve manifests and request controlled recovery. |
| Readiness keeps retrying | Compare exact Inventory IP, serial, UUID, FQDN, Managed states and reachability. |
| Replacement hostname differs from capture | Updated collection accepts the expected FQDN or matching short name; inspect expected/observed values before changing device settings. |
| Wrong image assigned in PnP | Stop through supported controls and resolve controller image selection; deleting local files is not a fix. |
| LAN Automation stop requested | Inspect individual PnP task state; session stop is not proof an image task was canceled. |
| Verification or traffic fails | Preserve evidence and use the approved manual recovery procedure. |

## Success Criteria

- Captured configuration and identities were validated before destructive actions.
- Old devices are absent from the intended controller scopes and physically isolated.
- Replacements own the reused IPs without duplicates and match captured identity
  expectations and intended serial mappings.
- Supported inventory, provisioning, fabric and host-port intent is restored.
- Configuration verification and required traffic/application tests pass.
- Batch checkpoints are complete and recovery evidence is retained.
