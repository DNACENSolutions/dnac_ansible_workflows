# Non-Fabric Switch Refresh with PnP Identity Handoff

## Overview

This workflow refreshes one or more non-fabric switches in one execution. Its
batch structure follows `switch_refresh_sda_fabric_edge`: each batch contains a
`device_mapping` list, and each mapping binds exactly one old device to exactly
one replacement.

The workflow composes existing collection modules and adds no replacement logic
to PR85:

- `switch_refresh_non_fabric_playbook_config_generator` captures successful
  source Day-N deployments and creates a replacement input.
- `inventory_workflow_manager` and `pnp_workflow_manager` remove retired source
  controller records after an explicit checkpoint.
- `pnp_workflow_manager` claims each clean replacement with an existing Day-0
  template.
- `switch_refresh_non_fabric_workflow_manager` creates and deploys the generated
  `_refresh` templates to each mapped replacement.

This workflow is for **non-fabric** sites. It does not run LAN Automation or SDA
fabric assignment.

## Multi-Device Behavior

One playbook run processes every mapping in every batch. For two old and two new
devices, define two `device_mapping` entries:

```text
batch
├── pair-1: old-1 -> new-1
└── pair-2: old-2 -> new-2
```

PR85's generator and deployment modules accept one source/destination pair per
call. The wrapper therefore invokes them once per mapping, in deterministic
order, while keeping the entire operation in one workflow run. Pair-specific
directories prevent generated files from overwriting each other.

For a single-pair run, retain only one entry under `device_mapping` in your
local input file. All four phases use the same playbooks for one or more pairs.

## Files

```text
workflows/switch_refresh_non_fabric/
├── README.md
├── description.json
├── inventory/hosts.yml
├── playbook/
│   ├── 01_capture_source.yml
│   ├── 02_remove_source.yml
│   ├── 03_claim_replacement.yml
│   └── 04_restore_configuration.yml
├── schema/switch_refresh_non_fabric_schema.yml
├── tasks/
│   ├── resolve_controller.yml
│   ├── validate_inputs.yml
│   ├── validate_batch.yml
│   ├── verify_source_identity.yml
│   ├── capture_batch.yml
│   ├── capture_pair.yml
│   ├── remove_batch.yml
│   ├── remove_pair.yml
│   ├── claim_batch.yml
│   ├── claim_pair.yml
│   ├── restore_batch.yml
│   └── restore_pair.yml
└── vars/
    ├── switch_refresh_non_fabric_inputs.yml
    └── non_fabric_refresh_vault.example.yml
```

## Prerequisites and Scope

Run the playbooks on an Ansible control node with access to Catalyst Center.
Prepare the following before starting:

- **Existing source:** Each old switch is already onboarded, Managed/Reachable,
  and assigned to the intended non-fabric site. Its required Day-N templates
  have successful deployment history. Old-device discovery, onboarding, PnP
  claiming and initial source template provisioning are outside this workflow.
- **Non-fabric site:** Create the destination site and configure its applicable
  network settings and device credentials. This workflow neither creates SDA
  membership nor removes an active fabric role; release any fabric device
  through its supported removal process before reusing it here.
- **Replacement bootstrap:** The replacement has a working physical uplink,
  unique bootstrap addressing, and routing to the controller/PnP service. If
  your network uses IS-IS, configure the appropriate process, NET, interface
  settings and MTU consistently with its neighbor. IS-IS is a deployment
  prerequisite when used by your underlay, not a requirement imposed by PR85.
  DHCP-based PnP environments may supply the bootstrap settings instead.
- **PnP readiness:** Confirm the replacement serial is Unclaimed in Plug and
  Play and select an existing Day-0 claim template. Ensure DNS/time settings,
  HTTPS trust and any certificate revocation services required by the switch
  are working. Do not bypass certificate validation to work around enrollment.
- **Day-0 content:** The selected template must establish the reused management
  IP/hostname and required management access (for example, CLI/SNMP). It must
  preserve the routing needed for subsequent collection. Supply values through
  variables/Vault, not hardcoded credentials or lab IPs.
- **Identity handoff:** Retain console access and an approved way to isolate the
  old switch and release its IP after capture/controller retirement. Removing
  Inventory records does not remove the old switch's live IP or erase it.
- **Validation baseline:** Record source configurations, relevant routing
  neighbors and traffic tests before capture. Verify destination model/software
  supports the features being migrated; successful template deployment alone
  is not proof of operational equivalence.

The four phases start with existing sources and onboard **only replacement
switches**. They do not run Discovery or LAN Automation. Underlay bootstrap,
physical cabling and source IP release remain operator prerequisites/actions;
no extra source-onboarding logic is introduced.

For the ordered command checklist, see [Execution guide](EXECUTION.md).

## Required Collection

Use a `cisco.catalystcenter` collection revision containing the PR85 modules:

```bash
ansible-doc cisco.catalystcenter.switch_refresh_non_fabric_playbook_config_generator
ansible-doc cisco.catalystcenter.switch_refresh_non_fabric_workflow_manager
```

## Variables and Secrets

No lab IP, serial, hostname, username, or password is committed. Controller
connection variables come from inventory, environment variables, or encrypted
inventory. Device values come from the vars file and environment. Passwords and
sensitive Day-0 parameters belong in Ansible Vault.

The included two-pair vars file reads these common variables:

| Variable | Purpose |
| --- | --- |
| `NON_FABRIC_REFRESH_WORK_DIR` | Protected root for generated artifacts. |
| `NON_FABRIC_BATCH_NAME` | Path-safe batch label. |
| `NON_FABRIC_DAY0_IP_PARAMETER` | Day-0 Jinja variable name that receives the reused IP. |
| `NON_FABRIC_DAY0_HOSTNAME_PARAMETER` | Day-0 Jinja variable name that receives the reused hostname. |

For each `N` in `PAIR1` and `PAIR2`, export:

```text
NON_FABRIC_PAIRN_MANAGEMENT_IP
NON_FABRIC_PAIRN_SOURCE_SERIAL
NON_FABRIC_PAIRN_REPLACEMENT_SERIAL
NON_FABRIC_PAIRN_LOGICAL_HOSTNAME
NON_FABRIC_PAIRN_REPLACEMENT_PID
NON_FABRIC_PAIRN_SUDI_REQUIRED
NON_FABRIC_PAIRN_SITE_NAME
NON_FABRIC_PAIRN_DAY0_PROJECT
NON_FABRIC_PAIRN_DAY0_TEMPLATE
NON_FABRIC_PAIRN_INTERFACE_MIGRATION
```

The same `MANAGEMENT_IP` and `LOGICAL_HOSTNAME` are used for the old identity and
the replacement claim. The playbooks reject a mapping whose old IP differs from
its logical IP.

Generator lists remain variables and can be defined in inventory, a separate
vars file, or Vault when sensitive:

```yaml
non_fabric_pair1_interface_mappings:
  - source_interface_name: "{{ pair1_source_interface }}"
    destination_interface_name: "{{ pair1_destination_interface }}"
non_fabric_pair1_exclude_templates:
  - project_name: "{{ excluded_project }}"
    template_name: "{{ excluded_template }}"
non_fabric_pair1_include_templates:
  - project_name: "{{ included_project }}"
    template_name: "{{ included_template }}"
non_fabric_pair1_exclude_commands:
  - "{{ excluded_command_pattern }}"
```

Repeat with the `non_fabric_pair2_` prefix for pair 2. Exclusion wins when a
template appears in both lists.

### Vault

Copy the example outside tracked paths, supply the real values, and encrypt it:

```bash
mkdir -p local_secrets
cp workflows/switch_refresh_non_fabric/vars/non_fabric_refresh_vault.example.yml \
  local_secrets/non_fabric_refresh_vault.yml
ansible-vault encrypt local_secrets/non_fabric_refresh_vault.yml
```

`vault_non_fabric_pair1_day0_extra_template_params` and its pair-2 equivalent
are merged into the Day-0 parameters. Use them for CLI/SNMP credentials and any
other sensitive Jinja values. Never commit a decrypted Vault file.

## Phase 1: Capture All Sources

Confirm each source is managed at a non-fabric site and its required Day-N
deployment history is `SUCCESS`, then run:

```bash
ansible-playbook \
  -i workflows/switch_refresh_non_fabric/inventory/hosts.yml \
  workflows/switch_refresh_non_fabric/playbook/01_capture_source.yml \
  -e VARS_FILE_PATH=workflows/switch_refresh_non_fabric/vars/switch_refresh_non_fabric_inputs.yml \
  -e @/secure/path/non_fabric_refresh_vault.yml \
  --ask-vault-pass
```

Each mapping produces:

```text
${NON_FABRIC_REFRESH_WORK_DIR}/<batch>/<pair>/
├── generated_refresh.yml
├── generated_refresh_backup.yml
└── capture_summary.json
```

Copy each generated file to `reviewed_refresh.yml`, then review destination
serial, templates, variables, interface mappings, include/exclude behavior, and
excluded commands. Keep the backup unchanged.

```bash
cp "$NON_FABRIC_REFRESH_WORK_DIR/<batch>/<pair>/generated_refresh.yml" \
   "$NON_FABRIC_REFRESH_WORK_DIR/<batch>/<pair>/reviewed_refresh.yml"
chmod 600 "$NON_FABRIC_REFRESH_WORK_DIR/<batch>/<pair>/reviewed_refresh.yml"
```

## Phase 2: Remove Source Controller Records

This phase removes every mapped source from Inventory and PnP only after both
generated files exist. Inventory deletion uses `clean_config: false`; it does
not erase the physical switch. Template deletion occurs only for templates
explicitly listed under `old.template_cleanup`.

Before capture and again before any source deletion, the workflow verifies that
the device currently at the source management IP has the mapped old serial.
Completed-run inputs cannot be reused once the replacement owns that IP.

```bash
ansible-playbook \
  -i workflows/switch_refresh_non_fabric/inventory/hosts.yml \
  workflows/switch_refresh_non_fabric/playbook/02_remove_source.yml \
  -e VARS_FILE_PATH=workflows/switch_refresh_non_fabric/vars/switch_refresh_non_fabric_inputs.yml \
  -e @/secure/path/non_fabric_refresh_vault.yml \
  -e '{"source_removal_approved": true}' \
  --ask-vault-pass
```

## Physical Identity Handoff

For every pair:

1. Isolate the old switch.
2. Remove or release its management IP.
3. Confirm it no longer answers at that address.
4. Boot the clean replacement and confirm its serial is `Unclaimed` in PnP.

Controller deletion alone does not remove the live IP from a physical device.
Do not claim replacements while any old device still owns its reused address.

## Phase 3: Claim All Replacements

```bash
ansible-playbook \
  -i workflows/switch_refresh_non_fabric/inventory/hosts.yml \
  workflows/switch_refresh_non_fabric/playbook/03_claim_replacement.yml \
  -e VARS_FILE_PATH=workflows/switch_refresh_non_fabric/vars/switch_refresh_non_fabric_inputs.yml \
  -e @/secure/path/non_fabric_refresh_vault.yml \
  -e '{"identity_handoff_approved": true}' \
  --ask-vault-pass
```

Continue only when every replacement is PnP `Provisioned`, Inventory `Managed`
and reachable, and its serial matches its mapping.

The claim phase waits for PnP completion, finds Inventory by replacement serial,
and verifies the reused management IP and hostname before saving its checkpoint.
If Inventory initially uses the bootstrap IP, it updates the management address
to the mapped logical IP and waits for collection again. A terminal PnP error
stops the phase. Configure `switch_refresh_non_fabric_readiness_retries` (default
60) and `switch_refresh_non_fabric_readiness_interval` (default 10 seconds) for
the lab's collection time; each polling task has its own retry budget.

Keep controller certificate validation enabled. For a private CA, set
`catalyst_center_ca_path` to the trusted PEM bundle for the built-in HTTPS
readiness calls, and configure the collection SDK's trust store (for example,
`REQUESTS_CA_BUNDLE`) to the same bundle. The clean switch also needs working
underlay connectivity and trusted HTTPS PnP transport before claiming; this
workflow does not install a switch CA or bootstrap the physical links.

Removal and replacement checkpoints must match the current batch, pair and
device identities. Restore also requires the saved claim checkpoint to record
successful PnP provisioning and Inventory readiness. A checkpoint copied from
another pair or left over after changing a mapping is rejected. Use a new work
directory for each fresh execution; these checks do not establish checkpoint
freshness when the same mapping is reused unchanged.

## Phase 4: Restore All Configurations

```bash
ansible-playbook \
  -i workflows/switch_refresh_non_fabric/inventory/hosts.yml \
  workflows/switch_refresh_non_fabric/playbook/04_restore_configuration.yml \
  -e VARS_FILE_PATH=workflows/switch_refresh_non_fabric/vars/switch_refresh_non_fabric_inputs.yml \
  -e @/secure/path/non_fabric_refresh_vault.yml \
  -e '{"restore_approved": true}' \
  --ask-vault-pass
```

The deploy playbook validates each reviewed file's destination serial before
calling PR85. A mismatch stops that mapping instead of deploying to the wrong
device.

## Validation

Run the offline regression suite from the repository root in an environment
containing Python, PyYAML and Ansible:

```bash
python -m unittest discover -s tests/workflows/switch_refresh_non_fabric -p 'test_*.py'
```

This suite executes real preflight assertions with synthetic inputs for one
pair, two pairs, duplicate identities, wrong source IP ownership and mismatched
checkpoints. It does not contact Catalyst Center. Validate the complete live
flow separately for one and multiple pairs before deployment.

For every pair, verify:

1. The replacement uses the old logical hostname and management IP but its own
   serial number.
2. Catalyst Center shows it reachable at the intended non-fabric site.
3. Expected `_refresh` templates show successful deployment history.
4. Included templates exist, excluded templates and commands do not, and mapped
   interfaces use destination names.
5. Device CLI output matches the reviewed generated configuration.

## Adding More Devices

Add another mapping under `device_mapping`, give it a unique path-safe `name`,
and provide its old, new, logical identity, PnP claim, and generator variables.
The playbooks require no code change for three or more pairs.

### Incomplete Inventory collection

During PnP onboarding, Inventory may temporarily omit the serial, hostname,
management IP, or collection status. The readiness check treats incomplete
identity fields as not ready and retries within the configured limit. It never
marks such a record as successfully claimed. A serial conflict involving a
partial bootstrap record requires operator investigation; this workflow does
not infer its ownership or alter another device to recover automatically.

Template deployment success confirms controller deployment. Independently
verify routing adjacencies and traffic against the source baseline before
accepting a replacement as operational.
