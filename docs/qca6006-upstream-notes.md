# Xiaomi AC2350 QCA6006 boot and AP startup test report

<!--
SPDX-FileCopyrightText: 2026 fibreoptique-sketch
SPDX-License-Identifier: CC-BY-4.0
-->

## Initial boot and AP startup

The internal QCA6006 USB radio on one Xiaomi AIoT AC2350 enumerated during the reboot after sysupgrade. Hostapd reported `AP-ENABLED` on 2.4 GHz channel 1 at 20 MHz without HT. The test image used OpenWrt 25.12.6 for `ath79/generic`, Linux 6.12.112 and Wi-Fi backports 6.18.55 with Josef Schlehofer’s AR6006 series and an adaptation of his board patch. Both main radios and Ethernet came back after the upgrade. WPA2 client association, DHCP, two-way client traffic, sustained operation and a full power cycle were outside this test’s scope. [Upstream board change](https://github.com/openwrt/openwrt/pull/27107)

Selected startup messages without timestamps or device-specific identifiers:

```text
ehci-platform 1b000000.usb: new USB bus registered, assigned bus number 1
ath6kl: ar6006 hw 1.1 usb fw 5.1.0.9999 api 1
hostapd: phy2-ap0: AP-ENABLED
```

## Board-level observations

Josef Schlehofer (BKPepe) authored the DTS changes for GPIO 19, the USB controller and PHY, and the QCA6006 port in “ath79: enable the QCA6006 radio on Xiaomi AIoT AC2350.” The stable-release test copy in this repository omits the upstream ART MAC cell and the corresponding port properties. The table records measurements on our test variants. [OpenWrt PR #27107](https://github.com/openwrt/openwrt/pull/27107) · [Original commit](https://github.com/openwrt/openwrt/commit/9d54f1187f6235b1e66972edaefddde09e10e8bd)

| Condition | Observed result |
|---|---|
| USB host enabled while its `usb_phy0` provider remained disabled | The EHCI probe deferred and the radio did not enumerate. |
| USB host and PHY enabled, GPIO 19 low | The USB root hub appeared. The internal radio was absent. |
| GPIO 19 driven high with the host and PHY enabled | USB device `0cf3:9372` appeared and ath6kl booted firmware 5.1.0.9999 API 1. |
| Separate `wifi@1` alongside the existing `port@1` with the same port number | The enumerated device bound to `port@1`. Its PHY showed the firmware’s fallback MAC. |
| Properties moved to `port@1` and GPIO driven high at startup | The module enumerated after boot. OpenWrt matched the radio by USB path and hostapd started the AP in NOHT mode. |

Linux reported an NVMEM supplier dependency on an earlier local DTS variant with a separate `wifi@1` node and a disabled USB PHY. After removing the local reference, EHCI still deferred until `usb_phy0` was enabled. These observations apply to those earlier variants. Josef reported working NVMEM in his test. The later exact-PR test below covers the complete upstream DTS and its ART MAC cell.

The tested `HT20` setup failed to start the AP with this firmware and build. The driver logged `Firmware lacks RSN-CAP-OVERRIDE, so HT (802.11n) is disabled.` `NOHT` started the AP in this test. The published driver series reports separate WPA2 station and AP data tests on AC2350.

## AP-specific WMI country command

Josef Schlehofer explained that the firmware generates the beacon and that the hostapd Country IE does not reach it through the existing driver path. He also pointed out a separate, untested path through board data. The following observations came from the project's hardware tests. [Josef's technical feedback](https://github.com/fibreoptique-sketch/r2350-openwrt-public/issues/1#issuecomment-7652137717)

On OpenWrt 25.12.6 (`r33311-981c978eff`), Linux 6.12.112 and Wi-Fi backports 6.18.55, the [experimental patch](../patches/experimental/0520-ath6kl-set-AR6006-AP-country-command.patch) sends `WMI_AP_SET_COUNTRY_CMDID` (`0xf014`) before AP profile commit for the AR6006 target. Its three-byte payload is the country string from the hostapd Country IE, including the environment byte. Build with the driver patches `0500`–`0513`, the local board and hostapd patches, and this one additional experiment. [Historical command layout](https://github.com/torvalds/linux/blob/v2.6.38/drivers/staging/ath6kl/include/common/wmi.h)

The local driver diffs matched the normalized patch IDs at OpenWrt PR head `344eb22b2135d89eb9bac319e24866a43fc692e6`. Local `0500`–`0511` match PR patch prefixes `101`–`112`, local `0512` matches `010`, and local `0513` matches `113`. The test also used the [board patch](../device/ac2350-qca6006-usb.patch) with per-unit data supplied locally and the [hostapd patch](../patches/hostapd/951-nl80211-avoid-setting-identical-interface-mac.patch). Its scope is the listed driver patches and the separate country patch on this hardware and release build. [OpenWrt PR #27107](https://github.com/openwrt/openwrt/pull/27107)

After sysupgrade and boot, a separate receiver captured a fresh AP frame after each of two successive AP starts on 2.4 GHz channel 1, 20 MHz NOHT. Each frame contained exactly one Country IE, with `PL`. Hostapd reported `AP-ENABLED` and the host domain remained `PL: DFS-ETSI`. Earlier trials using a forced scan or a volatile BMI country override had yielded no country event or continued advertising `US`, respectively. An extra hostapd IE produced both `US` and `PL` in the same frame and was removed. [Author's initial observations](https://github.com/fibreoptique-sketch/r2350-openwrt-public/issues/1#issuecomment-7652137717)

A Huawei Windows laptop connected at 802.11g, completed WPA2 authentication and received a DHCP lease. Two 48 MiB downloads and two 24 MB uploads to a temporary HTTP server on the router completed. Application-layer rates were 16.33 and 19.69 Mb/s down and 18.80 and 18.26 Mb/s up. During the test, all 60 LAN echo requests returned (29 ms average, 111 ms maximum), and 59 of 60 Internet echo requests returned (40 ms average). These short measurements cover one router and one client on channel 1. WAN, wired LAN and both main APs were up afterward. Radio 2 was disabled at the end of testing.

### Repeatability and extended client test

The follow-up used the same image and patch set. For each of five AP starts, a separate PHY checked a received frame whose scan-cache age was at most 2.3 seconds and counted the Country IEs. The previous AP interface was removed before starting the next trial.

The client used the same WPA2-CCMP, channel 1, 20 MHz NOHT profile. The 30-minute session scheduled one HTTP download and one upload of 4 MiB each per minute to the router. A download counted only if HTTP returned 200 and all bytes arrived. The upload handler also returned the byte count it received. The client probed the router about once per second, alongside five-second router samples of CPU counters, available memory and station count. The reconnect check followed a restart of the internal AP only.

All five AP starts produced `AP-ENABLED` and exactly one `PL` Country IE. The global regulatory domain remained `PL: DFS-ETSI`.

| 30-minute measurement | Result |
|---|---|
| Download | 29 of 30 complete, median 16.47 Mb/s, range 3.28–21.11 Mb/s among completions. One partial response timed out after 18 seconds. |
| Upload | 30 of 30 complete, median 18.96 Mb/s, range 13.22–21.14 Mb/s. |
| Router echo replies | 1,739 of 1,770 (98.25%). RTT averaged 6.14 ms, with a 25 ms 95th percentile and a 459 ms maximum. |
| Router CPU and memory | 8.4% average CPU, 46.8% peak in a five-second sample and 8.5 MiB minimum available RAM. These samples cover both traffic bursts and idle intervals. |
| Client after AP restart | The client reconnected when the Wi-Fi profile was selected again. |

During the 30-minute run, hostapd logged five inactivity disassociations. Each occurred 300 seconds after the preceding WPA handshake, matching the default timer in the tested hostapd source. It then completed a fresh handshake within about one second in each case.

The hostapd control interface counted one associated and authorized station while `iw station dump` returned an empty list. A targeted `iw station get` for that same station returned `-ENOENT`. The built ath6kl source has a `get_station` callback that rejects addresses different from its stored BSSID, and it has no `dump_station` callback. In hostapd `ca266cc2`, the nl80211 inactivity query passes `-ENOENT` to the AP timer, which interprets it as loss of the driver-side station entry. This accounts for a regular inactivity disconnect even while hostapd still shows the station as authorized.

A four-minute control changed only `ap_max_inactivity` on the test AP to 90 seconds and verified the generated hostapd setting. Both disassociations occurred exactly 90 seconds after the preceding WPA handshake. Every HTTP transfer completed, and each disassociation was followed by reauthentication in the same logged second. The timer override was removed and the test AP disabled afterward. The tests covered one AC2350 and one Windows client.

## Exact OpenWrt PR #27107 hardware test

The test image used the unmodified OpenWrt source tree at PR head `344eb22b2135d89eb9bac319e24866a43fc692e6`, based on `4fa2eaec7fd5f105f0c3ea0f16cdc1a955407e92`. It reported SNAPSHOT `r0-344eb22` for `ath79/generic` with Linux 6.18.67, Wi-Fi backports 7.2 and hostapd `96e58eab7e597c0e4ba5cc5a931df9b4b20057e6`. The two firmware files were supplied locally for this unit. The build used normal package selection and the DTS from the PR, including Josef Schlehofer's ART MAC cell. The `0520` AP country experiment was absent. [OpenWrt PR #27107](https://github.com/openwrt/openwrt/pull/27107)

The USB radio enumerated after sysupgrade and booted firmware 5.1.0.9999 API 1. The boot FDT showed the QCA6006 port's NVMEM reference and supplied no literal MAC property on that port. The live node then had `mac-address`, consistent with the kernel's successful NVMEM lookup adding the property. The PHY's permanent address matched the six bytes at ART offset 6. The default MAC in the firmware board-data file differed. Wired LAN, WAN and both main APs were up.

On three successive starts on channel 1, 20 MHz NOHT with WPA2-CCMP, hostapd reported `AP-ENABLED` and an independent receiving PHY saw exactly one `US` Country IE in each fresh frame. The host domain stayed `PL: DFS-ETSI`. This is the behaviour of the exact PR head with the tested firmware.

The same Huawei Windows client associated at 802.11g, completed WPA2 and DHCP, and finished all 30 downloads and all 30 uploads of 4 MiB during the 30-minute test. Median rates were 15.07 Mb/s down and 17.53 Mb/s up. The router replied to 1,763 of 1,775 probes (6.69 ms average, 31 ms 95th percentile, 386 ms maximum). Five-second samples showed 16.0% average CPU, 66.5% peak CPU and 3.9 MiB minimum available RAM under the concurrent test and household workload.

The fixed 300-second inactivity disassociation observed on the earlier 25.12.6 build did not reproduce during this test. Hostapd still showed the station as associated and authorized while `iw station dump` returned no entries and `iw station get` returned `-ENOENT` for the station. The results describe one router, one client and one 30-minute run. The client reconnected when its profile was selected after a deliberate AP restart. The test AP and temporary server were disabled afterward.

## Country IE startup checks

An isolated WSL2 test used Linux `6.18.58.1`, `mac80211_hwsim`, and Ubuntu hostapd `2.11`. Each run used two virtual PHYs in a fresh network namespace, with one running an 802.11g WPA2-CCMP AP on channel 1 and the other scanning 2412 MHz. Both runs logged `AP-ENABLED`. The peer's scan recorded one `PL` Country Information Element (IE) in the probe response with `country_code=PL` and `ieee80211d=1`, and zero Country IEs when both settings were omitted. The virtual test covers hostapd's Country IE and AP startup behavior. Josef Schlehofer's separate `hwsim` tests covered the OpenWrt `hostapd.uc` and Wi-Fi script changes. [Linux Wireless hwsim documentation](https://wireless.docs.kernel.org/en/latest/en/users/drivers/mac80211_hwsim.html) · [OpenWrt PR #27107](https://github.com/openwrt/openwrt/pull/27107)

The opt-in `0520` patch applied to the prepared ath6kl backports at the tested PR head `344eb22b2135d89eb9bac319e24866a43fc692e6`. The changed `cfg80211.o` and `wmi.o` objects compiled with that build's MIPS Kbuild flags. A C harness extracted the decision path and checked the three-byte WMI payload, error propagation, and the AR6006 target guard. The patched AR6006 path returned `-EINVAL` for an absent Country IE, an absent beacon tail, and malformed or lowercase country data. The combined build was checked through object compilation and the harness. A full image build and boot with that combination remain unverified. [Experimental patch](../patches/experimental/0520-ath6kl-set-AR6006-AP-country-command.patch)

These results identify an AP startup case to review before considering the experiment for upstream. The expected behavior for missing country information is still open. A paired AC2350 test with and without `0520`, using the same OpenWrt revision and firmware, should cover AP startup, the Country IE received over the air, and client traffic with a valid local country configuration. The virtual PHY covers only the hostapd and mac80211 path. AR6006 firmware and WMI behavior require hardware testing, and observing a Country IE alone cannot establish regulatory compliance. [Country mismatch discussion](https://github.com/fibreoptique-sketch/r2350-openwrt-public/issues/1)

## Suggested upstream scope

Josef’s upstream PR is the review venue for the board DTS and its NVMEM MAC source. The hardware observations above document what happened on the tested variants and can inform that discussion. [OpenWrt PR #27107](https://github.com/openwrt/openwrt/pull/27107)

The two firmware files came from the owner’s AC2350 and remain local. Distribution of the blobs, board data or complete images requires licensing terms that cover the exact files.

AI was used throughout the local project work, including research, implementation, test tooling and this report. The project owner is not a technical specialist. The hardware observations come from a physical router. Upstream patches are credited to their original authors.

- [Original OpenWrt support for the AC2350](https://lists.infradead.org/pipermail/lede-commits/2021-July/011117.html)
- [AR6006 support series and author’s hardware tests](https://lkml.rescloud.iu.edu/2611.3/16389.html)
- [Firmware redistribution discussion](https://lore-kernel.gnuweeb.org/linux-wireless/20261129142154.53536-1-pepe.schlehofer%40gmail.com/)
