# Non-Fabric Switch Refresh Execution Guide

## 1. Prepare the environment

Use an Ansible control node with the PR85 collection modules installed. Run all
shell commands below from this repository's root. Read the
[prerequisites](README.md#prerequisites-and-scope) first. Existing old/source
switch onboarding is excluded; start with Managed/Reachable sources and
successful source Day-N template history.

```bash
ansible-doc cisco.catalystcenter.switch_refresh_non_fabric_playbook_config_generator
ansible-doc cisco.catalystcenter.switch_refresh_non_fabric_workflow_manager
```

Configure controller variables in inventory/environment and device mappings in
`vars/switch_refresh_non_fabric_inputs.yml`, following the README's
[variable reference](README.md#variables-and-secrets). Supply passwords and
sensitive Day-0 parameters through an encrypted Vault file. Set
`VARS_FILE_PATH` to your local workflow input file and `REFRESH_VAULT_FILE` to
your encrypted Vault file; these shell variables are local file paths.

For one old/new pair retain one mapping; for two old/new pairs retain two
mappings. Every mapping needs unique source/replacement serials, logical IP and
hostname, non-fabric site, Day-0 project/template parameters, and generator
options. All phases process mappings sequentially. Use a new protected work
directory for each fresh execution. Do not reuse completed-run inputs after a
replacement owns the source IP.

## 2. Capture existing source configurations

```bash
ansible-playbook -i workflows/switch_refresh_non_fabric/inventory/hosts.yml \
  workflows/switch_refresh_non_fabric/playbook/01_capture_source.yml \
  -e "VARS_FILE_PATH=$VARS_FILE_PATH" -e "@$REFRESH_VAULT_FILE" --ask-vault-pass
```

For each batch/pair in the configured work directory, preserve
`generated_refresh.yml` and `generated_refresh_backup.yml`. Copy the generated
file to `reviewed_refresh.yml` (mode 0600). Review the replacement serial,
project/template names, realized configuration, interface mappings, include and
exclude lists, and excluded commands before continuing. Keep the backup intact.

## 3. Remove source controller records

```bash
ansible-playbook -i workflows/switch_refresh_non_fabric/inventory/hosts.yml \
  workflows/switch_refresh_non_fabric/playbook/02_remove_source.yml \
  -e "VARS_FILE_PATH=$VARS_FILE_PATH" -e "@$REFRESH_VAULT_FILE" \
  -e '{"source_removal_approved": true}' --ask-vault-pass
```

This removes explicitly listed source templates and source Inventory/PnP
records. It does not erase the physical switch (`clean_config: false`). Keep
templates shared with other users out of the cleanup list.

## 4. Perform the physical identity handoff

Using console access and your approved network change procedure, isolate each
old switch and release its reused management IP. Confirm the old device no
longer answers at that IP. Connect the released clean replacement with its
working bootstrap underlay and confirm its serial is Unclaimed in PnP. Do not
assign the reused IP to both old and new switches at the same time.

Bootstrap/IS-IS configuration is site and platform specific; this workflow does
not push a generic underlay configuration or onboard the old devices.

## 5. Claim replacements through PnP Day-0

```bash
ansible-playbook -i workflows/switch_refresh_non_fabric/inventory/hosts.yml \
  workflows/switch_refresh_non_fabric/playbook/03_claim_replacement.yml \
  -e "VARS_FILE_PATH=$VARS_FILE_PATH" -e "@$REFRESH_VAULT_FILE" \
  -e '{"identity_handoff_approved": true}' --ask-vault-pass
```

Require PnP Provisioned, exact replacement serial, reused logical IP/hostname,
and Inventory Managed/Reachable. If collection reports a serial conflict,
investigate its ownership; do not delete an unrelated Inventory record or
fabricate the claim checkpoint. Keep HTTPS trust/revocation checks functional.

## 6. Restore reviewed Day-N configurations

```bash
ansible-playbook -i workflows/switch_refresh_non_fabric/inventory/hosts.yml \
  workflows/switch_refresh_non_fabric/playbook/04_restore_configuration.yml \
  -e "VARS_FILE_PATH=$VARS_FILE_PATH" -e "@$REFRESH_VAULT_FILE" \
  -e '{"restore_approved": true}' --ask-vault-pass
```

The PR85 workflow manager deploys each mapping's reviewed configuration to its
replacement. The source's realized Jinja values are migrated; this does not
reconstruct its original reusable Jinja parameter interface.

## 7. Validate and retain evidence

In Catalyst Center, check Inventory identity/site/readiness; Plug and Play
claim history; CLI Templates in the project specified in each reviewed file;
and device deployment histories for expected `_refresh` templates. Task labels
and identifiers are controller generated; retain the actual execution logs.

On each replacement, compare the running configuration with its reviewed file.
Use appropriate read-only CLI checks for the features present, for example:

```text
show running-config
show ip interface brief
show ip route
show ip ospf neighbor
show ip bgp summary
show interfaces tunnel <mapped-tunnel-number>
ping <peer-address> source <source-interface>
```

Substitute the reviewed interfaces and addresses. Check include/exclude results,
interface substitutions, routing adjacency, and traffic against the source
baseline. A successful deployment is not a protocol/traffic pass. Retain the
per-pair capture, removal, claim and restore results with the reviewed YAML and
before/after CLI evidence. Resolve failed operational checks before acceptance.

For complete input details, recovery boundaries and retry settings, see
[README.md](README.md).
