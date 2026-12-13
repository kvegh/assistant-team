"""Exercise native Assistant-team receipt orchestration with local effects.

The shipped create play, preflight/capture/complete tasks and AutoDeploy's shared
read-only VM guard run unchanged. Only libvirt provisioning/API and guest app
execution are private fixtures. No live guest, credentials or model calls occur.
Prerequisite: AUTODEPLOY_SOURCE_DIR points to the matching existing public
AutoDeploy checkout; no dependency is installed by these tests.
"""

from copy import deepcopy
import json
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
PROVIDER_UUID = "99999999-1111-4222-8333-444444444444"
VM_NAME = "assistant-fixture"
VM_IP = "192.0.2.42"
VM_MAC = "52:54:00:12:34:56"
VM_UUID = "11111111-2222-4333-8444-555555555555"
CANARY = "synthetic-assistant-receipt-secret-canary"
LIBVIRT_MODULE = r'''from ansible.module_utils.basic import AnsibleModule
import json
import os

def main():
    module = AnsibleModule(argument_spec={
        'command': {'type': 'str', 'required': True},
        'name': {'type': 'str'},
    }, supports_check_mode=True)
    with open(os.environ['FIXTURE_LIBVIRT_STATE']) as stream:
        fixture = json.load(stream)
    command, name = module.params['command'], module.params.get('name')
    if __NETWORK__:
        if command == 'list_nets':
            module.exit_json(changed=False, list_nets=['fixture-network'])
        if name != 'fixture-network':
            module.fail_json(msg='Unexpected fixture network read')
        if command == 'get_xml':
            module.exit_json(changed=False, get_xml=fixture['network_xml'])
        if command == 'facts':
            module.exit_json(changed=False, ansible_facts={'ansible_libvirt_networks': {
                'fixture-network': {'dhcp_leases': fixture.get('leases', [])}}})
    else:
        if command == 'list_vms':
            module.exit_json(changed=False, list_vms=['assistant-fixture'] if fixture['domain_xml'] else [])
        if command == 'get_xml' and name == 'assistant-fixture' and fixture['domain_xml']:
            module.exit_json(changed=False, get_xml=fixture['domain_xml'])
    module.fail_json(msg='Unexpected or missing fixture resource read')

if __name__ == '__main__':
    main()
'''


def domain_xml(disk, uuid=VM_UUID):
    return ("<domain><name>assistant-fixture</name><uuid>" + uuid + "</uuid><devices>"
            "<disk type='file' device='disk'><source file='" + str(disk) + "'/></disk>"
            "<interface type='network'><mac address='" + VM_MAC + "'/><source network='fixture-network'/></interface>"
            "</devices></domain>")


def network_xml(reservation=False):
    host = "<host mac='" + VM_MAC + "' name='assistant-fixture' ip='" + VM_IP + "'/>" if reservation else ""
    return "<network><name>fixture-network</name><ip><dhcp>" + host + "</dhcp></ip></network>"


def prior_receipt(disk):
    return {"schema_version": 1, "instance_key": "fixture-aap", "project_label": "assistant_team", "provider_uuid": PROVIDER_UUID,
            "complete": True, "effects_complete": True,
            "baseline": {"domain_absent": True, "disk_absent": True, "reservation_absent": True,
                         "network_preexisting": "fixture-network", "fixture_earliest_marker": "original"},
            "created_vms": [{"created_by_deploy_usecase": True, "provider_uuid": PROVIDER_UUID, "name": VM_NAME, "os": "rhel", "ip": VM_IP,
                             "uuid": VM_UUID, "disks": [str(disk)],
                             "nics": [{"network": "fixture-network", "mac": VM_MAC, "ip": VM_IP}],
                             "inventory_hosts": [{"inventory_id": 8, "host_id": 19, "name": VM_NAME}]}]}


class DeploymentReceiptTests(unittest.TestCase):
    def run_deployment(self, scenario="new"):
        runner = shutil.which("ansible-playbook")
        if not runner:
            self.skipTest("Existing native ansible-playbook is required")
        if scenario != "untracked" and importlib.util.find_spec("lxml") is None:
            self.skipTest("The matching shared XML guard requires the existing EE's lxml runtime")
        source = os.environ.get("AUTODEPLOY_SOURCE_DIR")
        guard = Path(source or "/not-selected") / "playbooks/roles/libvirt_vm/tasks/retire-preflight.yml"
        if not guard.is_file():
            self.skipTest("Select the matching existing AutoDeploy checkout with AUTODEPLOY_SOURCE_DIR")
        with tempfile.TemporaryDirectory(prefix="assistant-receipt-fixture-") as temporary:
            directory = Path(temporary)
            tasks = directory / "tasks"
            shutil.copytree(ROOT / "playbooks/tasks", tasks)
            disk = directory / (VM_NAME + ".qcow2")
            existing = scenario in ("owned", "uuid_drift", "unknown_existing", "untracked", "foreign_receipt", "provider_mismatch")
            fixture = {"provider_uuid": PROVIDER_UUID, "domain_xml": domain_xml(disk) if existing else "",
                       "network_xml": network_xml(existing), "leases": []}
            previous = prior_receipt(disk) if scenario in ("owned", "uuid_drift", "missing_owned", "foreign_receipt", "provider_mismatch") else {}
            if existing or scenario == "orphan_disk":
                disk.write_text("fixture-disk")
            if scenario == "zero_provider":
                fixture["provider_uuid"] = "00000000-0000-0000-0000-000000000000"
            if scenario == "provider_mismatch":
                fixture["provider_uuid"] = "88888888-1111-4222-8333-444444444444"
            if scenario == "uuid_drift":
                fixture["domain_xml"] = domain_xml(disk, "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee")
            if scenario == "foreign_receipt":
                previous["instance_key"] = "other-instance"
            if scenario == "dhcp_collision":
                fixture["network_xml"] = network_xml(True)
            if scenario == "lease_collision":
                fixture["leases"] = [{"mac": "52:54:00:ff:ff:ff", "ipaddr": VM_IP}]
            if scenario == "extra_disk":
                fixture_after = {"domain_xml": domain_xml(disk).replace("</devices>", "<disk device='disk'><source file='/unselected-disk'/></disk></devices>"),
                                 "network_xml": network_xml(True), "leases": [], "provider_uuid": PROVIDER_UUID}
            else:
                fixture_after = {"provider_uuid": PROVIDER_UUID, "domain_xml": domain_xml(disk), "network_xml": network_xml(True), "leases": []}
            if scenario == "persistent_drift":
                fixture_after["persistent_xml"] = domain_xml(disk, "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee")
            if scenario == "unexpected_nvram":
                fixture_after["domain_xml"] = domain_xml(disk).replace("<devices>", "<os><nvram>/unproven-firmware</nvram></os><devices>")
            state_file, receipt_file, previous_file = directory / "libvirt.json", directory / "receipt.json", directory / "previous.json"
            state_file.write_text(json.dumps(fixture)); receipt_file.write_text("{}"); previous_file.write_text(json.dumps(previous))
            for path in (state_file, receipt_file, previous_file):
                path.chmod(0o600)
            app_marker, provision_marker = directory / "app-entered", directory / "provision-entered"
            binary = directory / "bin"
            binary.mkdir()
            virsh = binary / "virsh"
            virsh.write_text("#!/usr/bin/env python3\nimport json,os,sys\n"
                             "with open(os.environ['FIXTURE_LIBVIRT_STATE']) as stream: data=json.load(stream)\n"
                             "if sys.argv[1:] == ['--connect','qemu:///system','capabilities']:\n"
                             " print('<capabilities><host><uuid>'+data['provider_uuid']+'</uuid></host></capabilities>')\n"
                             "elif sys.argv[1:] == ['--connect','qemu:///system','snapshot-list','--name','assistant-fixture']:\n"
                             " print('')\n"
                             "else:\n"
                             " assert sys.argv[1:] == ['--connect','qemu:///system','dumpxml','--inactive','assistant-fixture']\n"
                             " print(data.get('persistent_xml',data['domain_xml']))\n")
            virsh.chmod(0o700)
            module_path = directory / "collections/ansible_collections/community/libvirt/plugins/modules"
            module_path.mkdir(parents=True)
            for name, flag in (("virt.py", "False"), ("virt_net.py", "True")):
                (module_path / name).write_text(LIBVIRT_MODULE.replace("__NETWORK__", flag))
            role = directory / "roles/rhel_vm/tasks"
            role.mkdir(parents=True)
            provision_tasks = [
                {"name": "Fixture record provisioning entry", "ansible.builtin.copy": {"content": "entered", "dest": str(provision_marker), "mode": "0600"}},
                {"name": "Fixture selected shared-role creation", "when": "not hostvars['localhost'].fixture_existed", "block": [
                    {"ansible.builtin.copy": {"content": json.dumps(fixture_after), "dest": str(state_file), "mode": "0600"}},
                    {"ansible.builtin.file": {"path": str(disk), "state": "touch", "mode": "0600"}},
                ]},
                {"name": "Fixture preserve uncertain partial creation", "ansible.builtin.fail": {"msg": "Fixture interrupted before creation fact"}, "when": "hostvars['localhost'].fixture_partial"},
                {"ansible.builtin.set_fact": {"rhel_vm_created": [] if existing else [VM_NAME]}},
            ]
            (role / "main.yml").write_text(yaml.safe_dump(provision_tasks, sort_keys=False))
            shared = directory / "roles/libvirt_vm/tasks"
            shared.mkdir(parents=True)
            for shared_task in guard.parent.glob("retire-*.yml"):
                shutil.copyfile(shared_task, shared / shared_task.name)
            variables = {
                "assistant_team_infra_vm": {"name": VM_NAME, "mac": VM_MAC, "ip": VM_IP},
                "assistant_team_infra_vm_dir": str(directory), "assistant_team_infra_network": "fixture-network",
                "assistant_team_automation_user": "fixture", "assistant_team_automation_keys": [CANARY],
                "assistant_team_net": {"domain": "example.invalid"}, "usecase_target_aap": "fixture-aap",
                "fixture_existed": existing, "fixture_partial": scenario == "partial_creation",
                "fixture_functional_pass": scenario != "functional_failure",
                "ansible_become": False, "ansible_connection": "local",
            }
            if scenario != "untracked":
                variables.update({"usecase_infra_receipt_file": str(receipt_file), "usecase_infra_previous_receipt_file": str(previous_file)})
            init_play = {"name": "Fixture selected protected inputs", "hosts": "localhost", "connection": "local", "gather_facts": False,
                         "vars": variables, "tasks": [
                             {"ansible.builtin.set_fact": variables, "no_log": True},
                             {"ansible.builtin.include_tasks": "tasks/assistant-team-lifecycle-init.yml"}]}
            actual = yaml.safe_load((ROOT / "playbooks/aap-infra.yml").read_text())
            init_play["any_errors_fatal"] = actual[0]["any_errors_fatal"]
            create_play = deepcopy(next(play for play in actual if play.get("name") == "Create the VM on the hypervisor"))
            recheck_play = deepcopy(next(play for play in actual if play.get("name") == "Recheck the exact deployment guest after the functional test"))
            guest_play = {"name": "Fixture application and functional boundary", "hosts": VM_NAME, "gather_facts": False,
                          "tasks": [
                              {"ansible.builtin.copy": {"content": "entered", "dest": str(app_marker), "mode": "0600"}},
                              {"ansible.builtin.assert": {"that": "hostvars['localhost'].fixture_functional_pass"}},
                              {"ansible.builtin.set_fact": {"assistant_team_lifecycle_functional_ok": True}},
                          ]}
            complete_play = {"name": "Complete the selected receipt", "hosts": "localhost", "connection": "local", "gather_facts": False,
                             "tasks": [{"ansible.builtin.include_tasks": "tasks/assistant-team-lifecycle-complete.yml",
                                        "when": "assistant_team_lifecycle_tracked | bool"}]}
            play_path = directory / "deploy.yml"
            play_path.write_text(yaml.safe_dump([init_play, create_play, guest_play, recheck_play, complete_play], sort_keys=False))
            inventory = directory / "inventory"
            inventory.write_text("localhost ansible_connection=local\nhypervisor ansible_connection=local\n" + VM_NAME + " ansible_connection=local\n")
            environment = dict(os.environ, ANSIBLE_NOCOLOR="1", FIXTURE_LIBVIRT_STATE=str(state_file),
                PATH=str(binary) + os.pathsep + os.environ.get("PATH", ""),
                ANSIBLE_LOCAL_TEMP=str(directory / "local"), ANSIBLE_REMOTE_TEMP=str(directory / "remote"),
                ANSIBLE_COLLECTIONS_PATH=str(directory / "collections") + os.pathsep + os.environ.get(
                    "ANSIBLE_COLLECTIONS_PATH", str(Path.home() / ".ansible/collections")),
                ANSIBLE_ROLES_PATH=str(directory / "roles"))
            environment.pop("ANSIBLE_COLLECTIONS_PATHS", None)
            result = subprocess.run([runner, "-i", str(inventory), "--extra-vars",
                                     '{"ansible_become":false,"ansible_connection":"local"}', str(play_path)],
                                    env=environment, capture_output=True, text=True, timeout=90)
            output = result.stdout + result.stderr
            self.assertNotIn(CANARY, output)
            return result.returncode, json.loads(receipt_file.read_text()), provision_marker.exists(), app_marker.exists(), output

    def test_new_guest_receipt_is_complete_only_after_functional_success(self):
        code, receipt, provisioned, installed, output = self.run_deployment()
        self.assertEqual(code, 0, output[-6000:])
        self.assertTrue(provisioned and installed)
        self.assertTrue(receipt["complete"] and receipt["effects_complete"])
        self.assertEqual(receipt["provider_uuid"], PROVIDER_UUID)
        self.assertEqual(receipt["created_vms"][0]["provider_uuid"], PROVIDER_UUID)
        self.assertEqual(receipt["referenced_vms"][0]["provider_uuid"], PROVIDER_UUID)
        self.assertEqual(receipt["referenced_vms"][0]["uuid"], VM_UUID)
        self.assertEqual(receipt["created_vms"][0]["uuid"], VM_UUID)
        self.assertEqual(receipt["created_vms"][0]["nics"], [{"network": "fixture-network", "mac": VM_MAC, "ip": VM_IP}])
        self.assertEqual(receipt["external_effects"], [])
        self.assertTrue(receipt["baseline"]["domain_absent"])

    def test_owned_rerun_keeps_original_baseline_and_inventory_receipts(self):
        code, receipt, provisioned, installed, output = self.run_deployment("owned")
        self.assertEqual(code, 0, output[-6000:])
        self.assertTrue(provisioned and installed)
        self.assertEqual(receipt["baseline"]["fixture_earliest_marker"], "original")
        self.assertEqual(receipt["created_vms"][0]["inventory_hosts"][0]["host_id"], 19)
        self.assertEqual(len(receipt["created_vms"]), 1)

    def test_unknown_existing_guest_stops_before_provisioning_and_later_app_play(self):
        code, receipt, provisioned, installed, output = self.run_deployment("unknown_existing")
        self.assertNotEqual(code, 0, output[-6000:])
        self.assertFalse(provisioned or installed)
        self.assertFalse(receipt["complete"])

    def test_nil_provider_is_rejected_before_creation(self):
        code, receipt, provisioned, installed, output = self.run_deployment("zero_provider")
        self.assertNotEqual(code, 0, output[-6000:])
        self.assertFalse(provisioned or installed)
        self.assertFalse(receipt["complete"])

    def test_provider_mismatch_cannot_rebind_an_owned_guest_by_alias(self):
        code, receipt, provisioned, installed, output = self.run_deployment("provider_mismatch")
        self.assertNotEqual(code, 0, output[-6000:])
        self.assertFalse(provisioned or installed)
        self.assertFalse(receipt["complete"])

    def test_uuid_drift_stops_before_any_guest_changes(self):
        code, receipt, provisioned, installed, output = self.run_deployment("uuid_drift")
        self.assertNotEqual(code, 0, output[-6000:])
        self.assertFalse(provisioned or installed)
        self.assertFalse(receipt["complete"])

    def test_disk_dhcp_lease_and_missing_prior_conflicts_stop_before_provisioning(self):
        for scenario in ("orphan_disk", "dhcp_collision", "lease_collision", "missing_owned", "foreign_receipt"):
            with self.subTest(scenario=scenario):
                code, receipt, provisioned, installed, output = self.run_deployment(scenario)
                self.assertNotEqual(code, 0, output[-6000:])
                self.assertFalse(provisioned or installed)
                self.assertFalse(receipt.get("complete", False))

    def test_failed_functional_test_retains_exact_incomplete_creation_evidence(self):
        code, receipt, provisioned, installed, output = self.run_deployment("functional_failure")
        self.assertNotEqual(code, 0, output[-6000:])
        self.assertTrue(provisioned and installed)
        self.assertFalse(receipt["complete"] or receipt["effects_complete"])
        self.assertEqual(receipt["created_vms"][0]["uuid"], VM_UUID)

    def test_partial_creation_without_success_fact_is_never_claimed_complete(self):
        code, receipt, provisioned, installed, output = self.run_deployment("partial_creation")
        self.assertNotEqual(code, 0, output[-6000:])
        self.assertTrue(provisioned)
        self.assertFalse(installed)
        self.assertFalse(receipt["complete"])
        self.assertEqual(receipt["created_vms"], [])

    def test_unexpected_extra_disk_blocks_install_and_receipt_completion(self):
        code, receipt, provisioned, installed, output = self.run_deployment("extra_disk")
        self.assertNotEqual(code, 0, output[-6000:])
        self.assertTrue(provisioned)
        self.assertFalse(installed)
        self.assertFalse(receipt["complete"])

    def test_later_persistent_identity_drift_keeps_receipt_incomplete(self):
        code, receipt, provisioned, installed, output = self.run_deployment("persistent_drift")
        self.assertNotEqual(code, 0, output[-6000:])
        self.assertTrue(provisioned and installed)
        self.assertFalse(receipt["complete"])
        self.assertEqual(receipt["created_vms"][0]["uuid"], VM_UUID)

    def test_unproven_firmware_file_stops_before_application_changes(self):
        code, receipt, provisioned, installed, output = self.run_deployment("unexpected_nvram")
        self.assertNotEqual(code, 0, output[-6000:])
        self.assertTrue(provisioned)
        self.assertFalse(installed)
        self.assertFalse(receipt["complete"])

    def test_untracked_existing_deployment_keeps_previous_behavior(self):
        code, receipt, provisioned, installed, output = self.run_deployment("untracked")
        self.assertEqual(code, 0, output[-6000:])
        self.assertTrue(provisioned and installed)
        self.assertEqual(receipt, {})

    def test_real_functional_marker_follows_all_actual_functional_checks(self):
        play = yaml.safe_load((ROOT / "playbooks/functional-test.yml").read_text())[0]
        self.assertEqual(play["tasks"][-1]["ansible.builtin.set_fact"], {"assistant_team_lifecycle_functional_ok": True})
        self.assertIn("assistant_team_lifecycle_tracked", play["tasks"][-1]["when"])
        self.assertIn("validate_projects.py", json.dumps(play["tasks"][-2]))


if __name__ == "__main__":
    unittest.main()
