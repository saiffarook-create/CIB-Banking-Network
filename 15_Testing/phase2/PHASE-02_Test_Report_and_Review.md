# PHASE 2: Software Verification and Initial Lab Test: Report and Independent Review

| Field | Value |
|---|---|
| Document ID | CIB-NET-TST-P02-001 |
| Date | 2026-11-27 |
| Platform | Windows 11 Pro 26H2 (VBS + HVCI on) · Hyper-V · WSL 3.0.5 (.wslconfig 14 GB / 10 vCPU) · containerlab 0.83.0 · Docker 27.5.1 · FRR 10.7.1 · GNS3 2.2.61 · Wireshark 4.6.10 · draw.io 32.7.4 · Ansible 15.0.0 |
| Evidence | `18_Screenshots_and_Evidence/Phase01/HCL-010_*` (V-01/V-02) and `18_Screenshots_and_Evidence/Phase02/` (V-03 to V-09) |
| **Verdict** | **8 of 9 tests PASS · 1 NOT EXECUTED (V-08, deferred to Phase 7) · Phase 2 APPROVED WITH CONDITIONS** (section 4) |

Rule applied throughout: **no test is reported as passed without saved execution evidence**. Where a test harness failed, the failure is recorded and kept, not overwritten.

## 1. Test matrix

| ID | Objective | Starting state | Commands / method | Expected | Actual | Evidence | Result |
|---|---|---|---|---|---|---|---|
| **V-01** | GNS3 GUI controls the GNS3 VM | GNS3 2.2.61 installed; Hyper-V "GNS3 VM" created and Off | Preferences → GNS3 VM: Hyper-V, "GNS3 VM", 4 vCPU, 8192 MB | VM starts; GUI shows it green; versions match | Started 14:25:37; Servers Summary "GNS3 VM" green; VM API version 2.2.61 = GUI 2.2.61 | `Phase01/HCL-010_gns3_gui_to_vm.txt`, `HCL-010_servers_summary.jpg` | **PASS** |
| **V-02** | KVM inside the GNS3 VM (nested virtualization on Hyper-V with VBS on) | V-01 passed | `GET http://172.26.33.100/v2/compute/qemu/capabilities` (twice) | `kvm` list non-empty | `{"kvm":["x86_64","i386"]}` | same as V-01 | **PASS** |
| **V-03** | KVM inside WSL2 | WSL2 kernel 6.18.58.1; CIB-Automation running | `15_Testing/phase2/v03_kvm_wsl.sh` (root): modprobe, `KVM_GET_API_VERSION`, `KVM_CREATE_VM` ioctls | /dev/kvm present, API = 12, VM fd created | kvm_intel already auto-loaded; nested=Y, ept=Y; API 12; `KVM_CREATE_VM` fd 4; "Using Hyper-V Enlightened VMCS" | `Phase02/V-03_kvm_wsl.txt` | **PASS** |
| **V-04** | Containerlab lab with real routing protocols on a non-default management subnet | Containerlab distro (mora lab auto-running); image not yet pulled | `15_Testing/phase2/v04_clab_smoke.sh` + `13_Containerlab/p2-smoke/` | OSPF Full ×2; eBGP Established 1/1 ×2; 198.51.100.2/32 via BGP (AD 20); only own loopback advertised; loopback ping; mgmt on 172.31.255.0/24 | Run 1: network correct, **4 harness FAILs** (no python3). Verify-only: **lab down**, because the WSL distro idle-stopped and the veth link was not recreated. Run 2 (keep-alive): **8/8 PASS**. Persistence (separate call after 25 s idle): **8/8 PASS** | `Phase02/V-04_clab_smoke.txt` (run 1), `_verify.txt`, `_run2.txt`, `_persistence.txt` | **PASS** (run 2 + persistence) |
| **V-05** | Capture lab traffic and decode it in Wireshark | V-04 lab up | `15_Testing/phase2/v05_capture.sh`: tcpdump in netns of r1 eth1, 35 s, hard BGP reset; decode with Windows tshark 4.6.10 | OSPF Hellos and BGP session setup decoded | 43 pkts: 8 OSPF Hello (10 s interval, area 0, /30, dead 40, Auth Null); BGP OPEN (AS 64497, hold 180, 4-octet AS cap.), UPDATE, KEEPALIVE; NOTIFICATIONs Cease/Hard Reset (9) and **Cease/Connection Collision Resolution (7)**, consistent with RFC 4271 §6.8 (higher BGP ID's connection kept) | `16_Wireshark_Captures/V-05_p2-smoke_r1-eth1_ospf_bgp.pcap`, `Phase02/V-05_capture_decode.txt` | **PASS** |
| **V-06** | draw.io: editable diagram + headless export | draw.io 32.7.4 installed | `draw.io.exe --export --format png ... p2-smoke.drawio` | exit 0, PNG produced, diagram consistent with configs | exit 0 (~9 s), 1292×587 PNG; layout revised twice to remove label overlap; cross-checked against configs | `08_Logical_Topology/p2-smoke.drawio/.png`, `Phase02/V-06_drawio_export.txt` | **PASS** |
| **V-07** | Ansible control node (CIB-Automation) reaches the lab management plane in another distro | V-04 lab up | `ansible-playbook -i inventory.yml v07_reachability.yml` (`14_Automation/ansible/p2-smoke/`) | ICMP + TCP 179 OK to both routers | `ok=3 failed=0` for r1 and r2; RTT under 3 ms. Confirms the shared WSL network namespace (DEC-005) | `Phase02/V-07_ansible_reachability.txt` | **PASS** (scope: reachability; SSH/NETCONF config push is Phase 13) |
| **V-08** | Packet Tracer launches; 2-switch VLAN/trunk test | PT 9.0.0.810 installed | — | — | **Not executed** | — | **NOT EXECUTED**, deferred to Phase 7 (LAB 1 builds this exact test) |
| **V-09** | Capacity baseline | mora (27) + p2-smoke (2) containers running; GNS3 VM off | `15_Testing/phase2/v09_scale.sh "10 20 30"` + Windows sampler every 10 s | Deploy and converge at each N; per-node cost measured | N=10/20/30: deploy 3.8/5.1/7.5 s; converge 15.7/15.8/15.4 s; **18.9–19.4 MiB per router** (~21 MiB incl. kernel); idle CPU ~0.01–0.07 % per router; LSAs = N. Host: CPU avg 30 % / max 79 %, free RAM min 16.5 GB, WSL VM max 2.72 GB | `Phase02/V-09_scale_wsl.txt`, `V-09_scale_host_samples.csv` | **PASS** (not measured: CPU temperature, which needs admin WMI; and the P5 profile with the GNS3 VM loaded) |

## 2. Troubleshooting log (what failed, and why)

| # | Symptom | Root cause | Fix | Lesson |
|---|---|---|---|---|
| T-1 | V-04 run 1: 4 checks FAIL although the outputs showed the correct state | `python3` is absent in the WSL-Containerlab distro | Checks rewritten to parse FRR text with awk/grep (harness v1.1) | Check the harness's own dependencies before running (also caught `bc` absence in V-09 before running) |
| T-2 | V-04 verify-only: OSPF no neighbours, BGP `Idle/never` | WSL stops an idle distro after `instanceIdleTimeout` (default 15 000 ms). Docker restarts the containers (`restart=always`), but containerlab veth links are **not** recreated | Keep-alive session (`wsl -d Containerlab -- sleep infinity`) for the duration of the lab | Applies to **every** containerlab lab on this host, including the owner's mora lab (see P2-01) |
| T-3 | Closing GNS3 left the GNS3 VM running and gns3server orphaned | GUI exit did not trigger the "stop VM" action | `Stop-VM 'GNS3 VM'` (graceful, 5 s) + end the server | After closing GNS3, verify that the VM is Off |
| T-4 | tshark detail decodes came out empty | `-c 1` counts packets *read*, not *matched* | Select by `frame.number` | Know your tool's semantics before trusting an empty result |

## 3. Findings (independent review)

| ID | Sev. | Finding | Disposition |
|---|---|---|---|
| P2-01 | **Major** | Containerlab labs break silently when WSL idle-stops the distro (T-2). The same applies to the owner's mora lab. | **DEC-008 (proposed)**: choose a persistence strategy: (a) keep-alive session per lab run (current, no config change); (b) `.wslconfig [general] instanceIdleTimeout=-1` (labs persist, but every distro holds RAM until `wsl --shutdown`); (c) always `containerlab deploy --reconfigure` on start. **Decided 2026-11-27: option (a)**, keep-alive helper written in Phase 7. |
| P2-02 | Minor | The WSL-Containerlab distro lacks python3, bc and jq. | Test harnesses use POSIX tools only, or run parsing in CIB-Automation. Closed. |
| P2-03 | Obs | Measured FRR cost of about 21 MiB/router invalidates the Phase 0 estimate (50–150 MB). Heavier NOS images (SR Linux, cEOS) and QEMU appliances remain unmeasured. | Capacity model updated (FRR). Measure SR Linux/cEOS footprint before committing the DC design (Phase 4/10). EX-06 partly closed. |
| P2-04 | Obs | The smoke lab ran OSPF with **Auth Null** and eBGP without session protection. | Acceptable for a platform test. **Design requirement for CIB**: OSPF cryptographic authentication (RFC 5709 HMAC-SHA via key-chain) and BGP session protection (TCP-AO / MD5, GTSM). Carried to Phases 8 and 11. |
| P2-05 | Obs | Ansible interpreter-discovery warning. | Pin `ansible_python_interpreter` in inventories (Phase 13). |
| P2-06 | Obs | Docker Engine 27.5.1 in the Containerlab distro handled all tests. | EX-08 closed: no upgrade needed now; re-evaluate if a NOS image requires a newer engine. |
| P2-07 | Minor | V-08 not executed; P1-06 (GNS3 crash-report/telemetry setting) still unreviewed. | Both explicitly carried to Phase 7 and Phase 3 respectively. |
| — | — | EX-01 (nested KVM unproven) | **Fully retired**: V-02 + V-03 PASS. DEC-001 confirmed. |

## 4. Gate decision

Phase 2 is **approved with conditions**:

1. ~~**DEC-008** (lab persistence) to be decided by the owner before Phase 7 builds the first long-running lab.~~ **Met 2026-11-27**: option (a), keep-alive helper.
2. V-08 to be executed as the first LAB 1 test in Phase 7.

The platform is proven fit for Phase 3 (research and business requirements) onwards.
