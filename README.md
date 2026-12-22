# catalyst-center-ansible-iac
[![published](https://static.production.devnetcloud.com/codeexchange/assets/images/devnet-published.svg)](https://developer.cisco.com/codeexchange/github/repo/DNACENSolutions/dnac_ansible_workflows)
[![Run in Cisco Cloud IDE](https://static.production.devnetcloud.com/codeexchange/assets/images/devnet-runable-icon.svg)](https://developer.cisco.com/codeexchange/devenv/DNACENSolutions/dnac_ansible_workflows/)
![Catalyst Center Cisco Validated Ansible Playbooks Official](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac.git)

## Overview
This repository provides Cisco-validated Ansible playbooks to automate Catalyst Center configurations, accelerating your network automation journey. It includes:

## Ready-to-use playbooks
Streamline Catalyst Center provisioning with ready-to-use Ansible playbooks. Automate configurations and simplify network management tasks.

## Input validation schemas
Yamale-based input validation schemas ensure user input accuracy for the playbooks by validating user input before execution. This significantly reduces the potential for human error and ensures consistent, reliable results. Prevent costly mistakes and maintain configuration integrity with automated input checks.

## Comprehensive guides
Comprehensive guides provide detailed instructions and practical examples for various Catalyst Center configuration use cases. Learn how to deploy, update, and maintain your network infrastructure with step-by-step guidance and best practices. These resources empower you to effectively manage your network throughout its lifecycle.

## Sample inputs
Jumpstart your automation journey with sample input files that demonstrate proper formatting and supported values. Quickly create your own input configurations by adapting these examples, saving time and reducing errors. Use these pre-populated templates as a foundation for customizing your Catalyst Center deployments.

## Sample Jinja-based templates
Enhance scalability and flexibility with Jinja-based templates support. These templates empower you to dynamically generate input configurations, adapting to various deployments with ease. Simplify complex configurations and streamline repetitive tasks by leveraging the power of Jinja templating within your Ansible playbooks.

### Embrace infrastructure as code and manage your entire Catalyst Center configuration through Git. This repository provides the tools and guidance to make Git your single source of truth, ensuring:

- Complete version control: Track every change and easily revert to previous states.
- Increased collaboration: Simplify teamwork with a centralized and transparent platform.
- Improved reliability: Reduce errors and ensure consistent configurations across your network.
- Simplified deployments: Automate updates and rollbacks with confidence.

# Enterprise Usecases
![Enterprise Usecases](https://raw.githubusercontent.com/cisco-en-programmability/catalyst-center-ansible-iac/main/images/enterpriseUsecases.png)

# Table of Contents
- [Enterprise Usecases](#enterprise-usecases)
- [Cisco Validated Playbooks](#cisco-validated-playbooks)
- [Configuration Generation Workflows](#configuration-generation-workflows)
- [Compatibility Matrix](#compatibility-matrix)
- [Released Versions](#released-versions)
- [Quick Start Guide](#quick-start-guide)
  - [Prerequisites](#prerequisites)
  - [Step 1: Clone the Repository](#step-1-clone-the-repository)
  - [Step 2: Create Python Virtual Environment](#step-2-create-python-virtual-environment)
  - [Step 3: Install Dependencies](#step-3-install-dependencies)
  - [Step 4: Configure Ansible](#step-4-configure-ansible)
  - [Step 5: Create Inventory with Ansible Vault](#step-5-create-inventory-with-ansible-vault-recommended)
  - [Step 6: Run a Workflow Playbook](#step-6-run-a-workflow-playbook)
  - [Step 7: Run Any Workflow](#step-7-run-any-workflow)
  - [Common Commands Reference](#common-commands-reference)
  - [Workflow Structure](#workflow-structure)
  - [Best Practices](#best-practices)
- [Attention macOS users](#attention-macos-users)
- [Update](#update)
- [Support](#support)
- [Raising an issue or enhancement request](#raising-an-issue-or-enhancement-request)
- [Contributing](#contributing)
- [Release Notes](#release-notes)

# Cisco Validated Playbooks

## Day 0 Configurations (Access and Integrations)
- [Catalyst Center Role Based Access Control and Users Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/users_and_roles/README.md)
- [Catalyst Center ISE and AAA Servers Integration](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/ise_radius_integration/README.md)

## Day 1 Configurations (Design and Discovery)
- [Catalyst Center Site Hierarchy and Floor Maps design](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/site_hierarchy/README.md)
- [Catalyst Center Device Credentials configurations and assignment](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/device_credentials/README.md)
- [Catalyst Center Network Settings (Servers, Banners, TZ, SNMP, Logging, Telemetry Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/network_settings/README.md)
- [Catalyst Center Network Settings Global IP Address Pools and Site IP Address Pools reservation Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/network_settings/README.md)
- [Catalyst Center Network Settings Wireless Design Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/wireless_design/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [Catalyst Center Wireless Network Profile Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/network_profile_wireless/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [Catalyst Center Network Profile Switching Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/network_profile_switching/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [Catalyst Center Devices Discovery](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/device_discovery/README.md)
- [Catalyst Center Device Inventory and device management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/inventory/README.md)
- [Catalyst Center Plug and Play Device Onboarding](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/plug_and_play/README.md)
- [Catalyst Center Device Provisioning and Re-Provisioning Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/provision/README.md)
- [Catalyst Center Design and Deploy Device Templates](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/device_templates/README.md)
- [Catalyst Center Tags Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/tags_manager/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>

## Day 2 Configurations (Underlay automation and SD Access fabric)
- [Catalyst Center Underlay Automation (LAN Automation) Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/lan_automation/README.md)
- [Catalyst Center SDA Fabric Site and Fabric Zones](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_fabric_sites_zones/README.md)
- [Catalyst Center SDA Fabric Transits (IP transit and SDA Transit) Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_fabric_transits/README.md)
- [Catalyst Center Virtual Networks and L3 Anycast Gateways and L2 VLANs Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_virtual_networks_l2l3_gateways/README.md)
- [Catalyst Center SDA Fabric Device assignment to fabric sites and zones](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_fabric_device_roles/README.md)
- [Catalyst Center SDA Fabric Devices and Host Onboarding](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_hostonboarding/README.md)
- [Catalyst Center SDA Extranet Policies Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_fabric_extranet_policy/README.md)
- [Catalyst Center SDA Fabric Multicast Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_fabric_multicast/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [Catalyst Center Application Policy Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/application_policy/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.6**</span></mark>

## Day N Operation (Software Upgrade, Compliance, Events, Provisioning, backups and Assurance)
- [Catalyst Center Devices Software image management (SWIM)](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/swim/README.md)
- [Catalyst Center Device compliance and remediation management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/network_compliance/README.md)
- [Catalyst Center Notification Destination and Events Subscription](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/events_and_notifications/README.md)
- [Catalyst Center Devices Replacement Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/device_replacement_rma/README.md)
- [Catalyst Center Access Point Provisioning and Access Point Configuration Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/accesspoints_configuration_provisioning/README.md)
- [Device Configuration Customization using Catalyst Center Templates](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/device_templates/README.md)
- [Catalyst Center managed network devices configurations backup management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/device_config_backup/README.md)
- [Catalyst Center Assurance Health Score KPIs settings and thresholds management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/assurance_health_score_settings/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [Catalyst Center Assurance Path Trace Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/assurance_pathtrace/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [Catalyst Center Assurance issues and events management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/assurance_issues_management/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [Catalyst Center Assurance ICAP Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/assurance_intelligent_capture/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [Catalyst Center SDA Fabric Devices Information and Inventory Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/fabric_devices_info/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [Catalyst Center Network Devices Information and Inventory Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/network_devices_info/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [Catalyst Center Configuration Backup and Restore Management](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/backup_and_restore/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=3.1.6**</span></mark>
- [Catalyst Center Reports Management and Scheduling](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/reports/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>

## Migration Usecases
- [SDA Fabric Edge Device Refresh](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/switch_refresh_sda_fabric_edge/README.md)  <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [Non-Fabric Switch Refresh with PnP Identity Handoff](workflows/switch_refresh_non_fabric/README.md)
- [SDA Fabric Device Onboarding](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_fabric_discover_and_onboard_fabric_devices/README.md)  <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [SDA Port Assignment Migration](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_port_assignment_migration/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.9**</span></mark>
- [SDA Device Removal and Unprovision](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_device_removal_and_unprovision/README.md) <mark><span style="background-color: lightblue; color: white; padding: 0.2em 0.5em; border-radius: 3px;">**New, Supported>=2.3.7.6**</span></mark>



## Configuration Generation Workflows

- [Access Point Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/accesspoint_config_generator/README.md)
- [Access Point Location Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/accesspoint_location_config_generator/README.md)
- [Application Policy Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/application_policy_config_generator/README.md)
- [Assurance Device Health Score Settings Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/assurance_device_health_score_settings_config_generator/README.md)
- [Assurance Issue Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/assurance_issue_config_generator/README.md)
- [Backup and Restore Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/backup_and_restore_config_generator/README.md)
- [Device Credential Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/device_credential_config_generator/README.md)
- [Discovery Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/discovery_config_generator/README.md)
- [Events and Notifications Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/events_and_notifications_config_generator/README.md)
- [Inventory Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/inventory_config_generator/README.md)
- [ISE Radius Integration Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/ise_radius_integration_config_generator/README.md)
- [Network Profile Switching Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/network_profile_switching_config_generator/README.md)
- [Network Profile Wireless Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/network_profile_wireless_config_generator/README.md)
- [Network Settings Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/network_settings_config_generator/README.md)
- [PnP Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/pnp_config_generator/README.md)
- [Provision Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/provision_config_generator/README.md)
- [SDA Extranet Policies Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_extranet_policies_config_generator/README.md)
- [SDA Fabric Devices Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_fabric_devices_config_generator/README.md)
- [SDA Fabric Multicast Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_fabric_multicast_config_generator/README.md)
- [SDA Fabric Sites Zones Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_fabric_sites_zones_config_generator/README.md)
- [SDA Fabric Transits Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_fabric_transits_config_generator/README.md)
- [SDA Fabric Virtual Networks Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_fabric_virtual_networks_config_generator/README.md)
- [SDA Host Port Onboarding Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/sda_host_port_onboarding_config_generator/README.md)
- [Site Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/site_config_generator/README.md)
- [Tags Playbook Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/tags_playbook_config_generator/README.md)
- [Template Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/template_config_generator/README.md)
- [User Role Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/user_role_config_generator/README.md)
- [Wireless Design Config Generator](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/workflows/wireless_design_config_generator/README.md)



# Compatibility Matrix
| Deployed Catalyst Center Version   | Catalyst Center Version in Input   | Ansible Galaxy collection (cisco.catalystcenter)Version    | Python SDK (catalystcentersdk) Version    |
| :--------------------------------: | :--------------------------------: | :-----------------------: | :-------------------: |
| 2.3.7.6 | 2.3.7.6   | latest   | latest |
| 2.3.7.7 | 2.3.7.6   | latest   | latest |
| 2.3.7.9 | 2.3.7.9   | latest   | latest |
| 2.3.7.10 | 2.3.7.9   | latest   | latest |
| 2.3.7.11 | 2.3.7.9   | latest   | latest |
| 2.3.7.12 | 2.3.7.9   | latest   | latest |
| 3.1.6.0 | 3.1.6.0   | latest   | latest |
| 3.2.3.0 | 3.1.6.0   | latest   | latest |
# Prerequisites
Before using these Ansible workflows, ensure that you have the following prerequisites:

- ansible-core 2.16 or later installed on your machine, or a compatible
  Execution Environment
- Access to a Cisco Catalyst Center instance
- Proper network connectivity to interact with the Catalyst Center APIs

# Installation
Follow these steps to install the Cisco Validated Playbooks, Schema, and Sample Input Variables:

- Install Python 3.12 or later
- Install  cisco.catalystcenter collection including Python requirements.
- Modify ansible.cfg file to support additional jinja2 extensions

## Python
    Python 3.12+ is required to install iac-validate. Don't have Python 3.12 or later?
    See Python 3 Installation & Setup Guide https://realpython.com/installing-python/
    Create your python virtual environment using command below:
```bash
python3 -m venv python3env --prompt "AnsiblePython3 VENV"
source python3env/bin/activate
```

## Ansible Requirements
1. Clone this repository to your local machine:

```bash
git clone https://github.com/cisco-en-programmability/catalyst-center-ansible-iac.git
```

## Navigate to the project directory:    
```bash
cd catalyst-center-ansible-iac
```

## Install the required dependencies:

> **Red Hat Ansible Automation Platform users:** Red Hat recommends using
> [Execution Environments (EEs)](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.5/html/using_execution_environments_in_automation_controller/index)
> rather than pip-installing ansible directly. Build an EE that includes
> `cisco.catalystcenter` and the required Python dependencies, then run
> your playbooks via `ansible-navigator` or Automation Controller.
>
> **Development / local use only:**
```bash
pip install -r requirements.txt
```
## Install the collection (Galaxy link):
For installing or upgrading the cisco.catalystcenter Ansible collection, follow these steps: Install Collection from Ansible Galaxy These instructions are for regular users to install via Ansible Galaxy. The instructions also include installation of all Python requirements for a given version. The cisco.catalystcenter collection is available on the Ansible Galaxy server and can be automatically installed on your system using the following command:

### Latest version
Clone the catalystcenter-ansible repository.
```bash
ansible-galaxy collection install cisco.catalystcenter --force
```
### Specific version
```bash
ansible-galaxy collection install cisco.catalystcenter --force
```

### Install latest devel version from  GitHub and build
```bash
git clone https://github.com/cisco-en-programmability/catalystcenter-ansible.git
```
Go to the catalystcenter-ansible directory
```bash
cd catalystcenter-ansible
```
Pull the latest master from the repo
```bash
git pull origin master
```
Build and install a collection from source
```bash
ansible-galaxy collection build --force
ansible-galaxy collection install cisco-catalystcenter-* --force
```

## Install or Update the catalystcentersdk:
For installing or upgrading the catalystcentersdk follow steps:

### Install via pip or pip3
To get the Python Catalyst Center SDK latest in a fresh development environment:

```bash
pip install catalystcentersdk
```

### Upgrading to the latest Version
Use --upgrade option to upgrade to latest version available.
```bash
pip install catalystcentersdk --upgrade
```
### Install a specific version
To install a specific version like 2.8.3
```bash
pip install catalystcentersdk==2.9.1
```

## Ansible configuration file
Enable Jinja2 extensions: loopcontrols and do Jinja2 Extensions Documentation

By default, Ansible will issue a warning when a duplicate dict key is encountered in YAML. We recommend changing to error instead and stopping playbook execution when a duplicate key is detected.

```bash
jinja2_extensions=jinja2.ext.loopcontrols,jinja2.ext.do
duplicate_dict_key=error
```

# Create your Catalyst Center cluster inventory
## Inventory:
This folder contains inventory files for your dev, lab, sandbox, or production environments which will be utilized by SWIM playbooks.

Create your inventory file in the template format below to utilize the SWIM playbooks.

The template for the inventory file is:
```bash
cat inventory/demo_lab/hosts.yml
```

Follow the Ansible documentation to set up your Python interpreter:: https://docs.ansible.com/ansible/latest/reference_appendices/interpreter_discovery.html


    
### Playbooks location and Vars  (variables) file

The playbooks are located in the playbooks folder of each workflowand the variables are located in the vars folder. 

```bash
workflows/swim
playbooks/
    swim_workflow_playbook.yml
vars/
    vars_swim.yml
```
### Var files:
    Update var file with your  details and parameter to control playbook

### Playbook: 
    The playbooks can be directly used without any change when inventory and var files created in the above templates.

### Reference Vars file:
    The vars file contains the variables that are used in the playbook. The vars file can be modified to suit your environment.
    Refer the example vars file in the vars folder. you can create your vars file in the same format.

### Protect workflow credentials
Committed workflow input files leave password, shared-secret, and community fields empty. Supply
real values through Ansible Vault or a private local vars file; do not commit plaintext credentials.
The repository ignores `/local_secrets/` and files ending in `.secret.yml`, `.secrets.yml`, or
`.private.yml` for local overrides. Existing exposed credentials should be rotated because removing
them from the current checkout does not remove them from earlier Git history.

### Create a data older and organize your input var files:
    Create a data folder in your project directory and organize your input var files in the data folder.
    A sample Project is provided here: https://github.com/DNACENSolutions/Network-as-Code

# Executing playbook (Sample):

## Create a basic inventory file with Cisco Catalyst Center Inputs in inventory folder. for example demo_inv.yml
```yaml
---
#Inventory file for demo_lab
catalyst_center_hosts:
    hosts:
         <Your catalyst center hostname >:
            catalyst_center_host: xx.xx.xx.xx.
            catalyst_center_password: XXXXXXXX
            catalyst_center_port: 443
            catalyst_center_timeout: 60
            catalyst_center_username: admin
            catalyst_center_verify: false
            catalyst_center_version: 2.3.7.6
            catalyst_center_debug: true
            catalyst_center_log_level: INFO
            catalyst_center_log: true

```
Here are a few examples of Cisco Validated Playbooks in the repo. For details documentation of the playbook usage refer the guide inside the corresponding module.

## Example 1: 
SWIM upgrade: This includes uploading the images, golden tagging the image filtered location and device family and distributed and activating images on the network devices.
```bash
ansible-playbook -i ./inventory_dnaccluster ./workflows/swim/playbook/swim_workflow_playbook.yml --extra-vars VARS_FILE_PATH=< Vars File PATH (Full Path or relative path from playbook)> -vvvv
```
    
## Example 2: 
Create sites, buildings floors using playbook: workflows/site_hierarchy/playbook/site_hierarchy_playbook.yml
    
```bash
ansible-playbook -i ./inventory_dnaccluster ./workflows/site_hierarchy/playbook/site_hierarchy_playbook.yml --extra-vars VARS_FILE_PATH=./workflows/site_hierarchy/vars/site_hierarchy_design_vars.yml
```
    
Explore the playbooks/ directory for additional examples and use cases.

# Attention macOS users:

If you're using macOS you may receive this error when running your playbook:
```bash
objc[34120]: +[__NSCFConstantString initialize] may have been in progress in another thread when fork() was called.
objc[34120]: +[__NSCFConstantString initialize] may have been in progress in another thread when fork() was called. We can't safely call it or ignore it in the fork() child process. Crashing instead. Set a breakpoint on objc_initializeAfterForkError to debug.
ERROR! A worker was found in a dead state
```

If that's the case try setting this environment variable:
```bash
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
```

# Update
Getting the latest/nightly collection build

Clone the Catalyst Center ansible IaC repository if not already cloned.
```bash
git clone https://github.com/cisco-en-programmability/catalyst-center-ansible-iac.git
```
    
Go to the catalyst-center-ansible-iac directory
```bash
cd catalyst-center-ansible-iac
```
    
Pull the latest master from the repo
```bash
git pull origin master
```

# Support

This collection is a Red Hat Certified Content (RHCC) partner collection supported
by Cisco. Customers with an active Red Hat Ansible Automation Platform subscription
can open a support case through
[Red Hat Automation Hub](https://console.redhat.com/ansible/automation-hub) by
clicking the **"Create issue"** link on the collection page.

Community users and contributors may raise bugs or enhancement requests in the
[GitHub issue tracker](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/issues).

# Raising an issue or enhancement request
- Visit the Catalyst Center Ansible repository: https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/issues
- Click the "New Issue" button.
- Carefully follow the provided issue template, ensuring you include:
  - A clear and concise description of the problem
  - Steps to reproduce the issue.
  - Relevant code snippets or configurations, playbook, variable files.
  - Expected behavior vs. actual behavior.
  - Catalyst Center and Ansible versions you're using.

# Contributing
Contributions are welcome! To contribute to this project, follow these steps:
    Fork the repository.
    Create a new branch for your feature or bug fix.
    Make your changes and commit them with descriptive commit messages.
    Push your changes to your fork.
    Submit a pull request to the main branch of this repository.

# Code of Conduct
This collection follows the Ansible project's Code of Conduct. Please read and familiarize yourself with this document.

# Release Notes

See [CHANGELOG.rst](https://github.com/cisco-en-programmability/catalyst-center-ansible-iac/blob/main/CHANGELOG.rst) for a full history of changes between versions.

# Releasing, Versioning and Deprecation

This collection follows [Semantic Versioning](https://semver.org/). Breaking changes
will increment the major version, new backwards-compatible features will increment
the minor version, and bug fixes will increment the patch version.
