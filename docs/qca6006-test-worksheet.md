# Report a QCA6006 test on the Xiaomi AIoT AC2350

<!--
SPDX-FileCopyrightText: 2026 fibreoptique-sketch
SPDX-License-Identifier: CC-BY-4.0
-->

Use this worksheet with a test build that includes QCA6006 support. Start with the short test and record the first failure if a later step becomes impossible. Test within your local wireless regulations. Preserve wired access during testing and restore your normal configuration afterward. [Example hardware report](qca6006-upstream-notes.md#exact-openwrt-pr-27107-hardware-test)

## Short test

1. Record the exact OpenWrt base and build commit, kernel, Wi-Fi backports and hostapd versions. List any patches applied on top, including whether the separate `0520` experiment is present. Record the QCA6006 firmware version and API from the driver log if available.
2. Record whether the internal USB radio enumerates, whether the firmware loads and whether the test AP reaches `AP-ENABLED`. If you can verify the ART MAC source, record only whether it matched.
3. Use a separate test AP. Record the configured country, channel, width and mode. The reported reference profile used 2.4 GHz, 20 MHz NOHT and WPA2-CCMP. If you have an independent receiver, record the advertised Country IE from a fresh beacon after each AP start and the host regulatory domain separately. Record the number of starts and any frames with zero or multiple Country IEs.
4. With one client, record whether association and DHCP succeed, then verify data transfer in each direction using a local endpoint. Record wired LAN and both main radios before and after the test. Mark any skipped checks.

## Optional 30-minute comparison

Use the same client, channel, profile and traffic method for each build. The reference run scheduled one 4 MiB download and one 4 MiB upload per minute over the LAN, plus roughly one ping per second. Count a transfer as complete only when the full payload arrives. Report completed transfers, successful probes, disconnects, their reported reasons and any reconnect. If you changed the hostapd inactivity timer, include the value. Association or reauthentication can be reported from hostapd even if the driver station query returns an empty list. [Reference test and limits](qca6006-upstream-notes.md#repeatability-and-extended-client-test)

## Copy this into your report

```text
Device / hardware revision:
OpenWrt base / build commit:
Kernel / Wi-Fi backports / hostapd:
Additional patches, including 0520:
Firmware version / API:
USB enumeration / firmware load / AP startup:
ART MAC source match, if checked:
AP country / channel / width / mode / security:
Host regulatory domain / beacon Country IE across AP starts:
Client OS / adapter model:
Association / DHCP / local download and upload:
Optional 30-minute transfer and ping totals:
Disconnect counts, reasons and reconnect behavior:
Wired LAN / main 2.4 GHz and 5 GHz radios before and after:
First failing step or checks skipped:
```

Post results for the exact upstream series in the existing OpenWrt PR. Use the project issue tracker for reports specific to the public test adaptation or the `0520` experiment. Redact serial numbers, MAC and IP addresses, SSIDs, credentials and local paths from excerpts. Share summarized observations and relevant sanitized log lines. Keep unit-derived firmware, board data, complete images and raw captures local. [OpenWrt PR #27107](https://github.com/openwrt/openwrt/pull/27107) · [Project issues](https://github.com/fibreoptique-sketch/r2350-openwrt-public/issues) · [Firmware and licensing](../README.md#firmware-and-licensing)
