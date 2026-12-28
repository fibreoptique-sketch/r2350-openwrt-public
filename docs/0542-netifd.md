# 0542 — Avoiding unsupported PHY defaults during AC2350 startup

<!-- SPDX-FileCopyrightText: 2026 fibreoptique-sketch
SPDX-License-Identifier: CC-BY-4.0 -->

**Downstream test report · 28 December 2026 · Xiaomi AIoT AC2350 (R2350)**

Three successive local builds produced six, three and zero netifd command failures on one router. The final comparison changed only the packaged mac80211 setup script among 1,422 extracted filesystem entries checked for content, mode and link target. The two package manifests matched.

## Environment and change

OpenWrt 25.12.7, Linux 6.12.122, wifi-scripts 1.0-r3, ucode 2026.07.09~b885dd0f-r5. The main 5 GHz radio uses ath10k-ct on PCI, device 0x0046. The auxiliary USB AR6006 uses ath6kl_usb with firmware 5.1.0.9999 API 1. The main 2.4 GHz radio uses ath9k. All builds retained a local 190-second delay before releasing the USB AP.

0541 guarded implicit antenna requests and some early USB defaults. A registered interface can exist while administratively down. 0542 checks interface flags and skips implicit distance and transmit-power requests on an inactive matching USB device. It also avoids implicit distance on the matching PCI device. Explicit settings still reach the command path. The script does not redirect command errors. Board and USB topology checks limit portability.

## Hardware evidence

| Local build | Initial PCI −122 | Initial USB −122 | Initial USB −5 | USB release −5 | Total |
|---|---:|---:|---:|---:|---:|
| 0540 | 1 | 1 | 2 | 2 | 6 |
| 0541 | 1 | 0 | 2 | 0 | 3 |
| 0542 | 0 | 0 | 0 | 0 | 0 |

The anonymized counts cover one warm upgrade per row. The first transition also changed ath10k-ct diagnostics. Only the last comparison isolates the script at the filesystem level. A separate PCI distance-zero request returned −122. Earlier USB tests returned −5 for distance zero and automatic power before readiness and succeeded after activation. Boot logs alone cannot identify each command or prove the precise firmware state.

On 0542 the firmware reported the BSS at 243.665 seconds uptime. Both external receivers found RSN at 2412 MHz in active scans, associated and each completed 60 of 60 adapter-bound local HTTPS requests. Both later reported 54 Mbit/s TX and RX link rates. Interface TX errors and drops were zero. Link rates do not measure application throughput. No cold boot or long-term stability claim is made.

## Reproduction

For an independent replay, extract setup_phy and the default selection logic from each local variant and replace system calls with a command recorder. The original code is pending independent review. The fixture uses the real wireless schema and substitutes simulated devices, command execution and netifd callbacks. Five scenarios passed for each version, including active USB, inactive USB, PCI, ath9k and explicit settings.

For hardware replication use an isolated AC2350 with a verified recovery path. Keep firmware, board data, settings and AP delay constant. Capture one complete startup log per variant through the firmware BSS event. Check association and traffic independently. Split each log at the USB AP release marker. Count netifd command failures by radio and errno before and after that marker. Verify the PCI and USB mapping independently and keep raw logs private. The table below gives the expected command sequence for each fixture.

## Attribution and review

Josef Schlehofer (BKPepe) authored the [OpenWrt radio support series](https://github.com/openwrt/openwrt/pull/27107). The conditional startup policy, 0541 and 0542 are local AC2350 experiments. They do not represent a test of the unmodified PR. The non-technical device owner used AI for coding, testing, analysis and writing. Independent developer review remains necessary, particularly for missing sysfs attributes, multiple interfaces, removing a previously explicit setting and alternate USB paths.

## Anonymized data

~~~csv
stage,pci_initial_122,usb_initial_122,usb_initial_5,usb_release_5,other_command_errors,total
0540,1,1,2,2,0,6
0541,1,0,2,0,0,3
0542,0,0,0,0,0,0
~~~

## Command replay expectations

| Scenario | 0541 | 0542 |
|---|---|---|
| PCI ath10k defaults | distance 0, power auto | power auto |
| USB ath6kl down | distance 0, power auto | Neither command |
| USB ath6kl up | distance 0, power auto | Both unchanged |
| ath9k defaults | All antenna chains, distance 0, power auto | All unchanged |
| Explicit USB settings while down | Antenna masks 1/1, distance 100, fixed power 1200 mBm | All unchanged |
