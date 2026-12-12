# Xiaomi AC2350 QCA6006 boot and AP startup test report

## Initial boot and AP startup

The internal QCA6006 USB radio on one Xiaomi AIoT AC2350 enumerated during the reboot after sysupgrade. Hostapd reported `AP-ENABLED` on 2.4 GHz channel 1 at 20 MHz without HT. The test image used OpenWrt 25.12.6 for `ath79/generic`, Linux 6.12.112 and Wi-Fi backports 6.18.55 with Josef Schlehofer’s AR6006 series and local board-level changes. Both main radios and Ethernet came back after the upgrade. WPA2 client association, DHCP, two-way client traffic, sustained operation and a full power cycle were outside this test’s scope.

Selected startup messages without timestamps or device-specific identifiers:

```text
ehci-platform 1b000000.usb: new USB bus registered, assigned bus number 1
ath6kl: ar6006 hw 1.1 usb fw 5.1.0.9999 api 1
hostapd: phy2-ap0: AP-ENABLED
```

## Board-level observations

| Condition | Observed result |
|---|---|
| USB host enabled while its `usb_phy0` provider remained disabled | The EHCI probe deferred and the radio did not enumerate. |
| USB host and PHY enabled, GPIO 19 low | The USB root hub appeared. The internal radio was absent. |
| GPIO 19 driven high with the host and PHY enabled | USB device `0cf3:9372` appeared and ath6kl booted firmware 5.1.0.9999 API 1. |
| Separate `wifi@1` alongside the existing `port@1` with the same port number | The enumerated device bound to `port@1`. Its PHY showed the firmware’s fallback MAC. |
| Properties moved to `port@1` and GPIO driven high at startup | The module enumerated after boot. OpenWrt matched the radio by USB path and hostapd started the AP in NOHT mode. |

With the earlier DT description, Linux also reported an NVMEM supplier dependency. After removing that reference, the EHCI probe still deferred until the USB PHY was enabled. This observation applies to the tested DT. The author of the driver series reported a working NVMEM case in a separate test.

The tested `HT20` setup failed to start the AP with this firmware and build. The driver logged `Firmware lacks RSN-CAP-OVERRIDE, so HT (802.11n) is disabled.` `NOHT` started the AP in this test. The published driver series reports separate WPA2 station and AP data tests on AC2350.

## AP-specific WMI country command

On OpenWrt 25.12.6 (`r33311-981c978eff`), Linux 6.12.112 and Wi-Fi backports 6.18.55, the [experimental patch](../patches/experimental/0520-ath6kl-set-AR6006-AP-country-command.patch) sends `WMI_AP_SET_COUNTRY_CMDID` (`0xf014`) before AP profile commit for the AR6006 target. Its three-byte payload is the country string from the hostapd Country IE, including the environment byte. Build with the driver patches `0500`–`0513`, the local board and hostapd patches, and this one additional experiment. [Historical command layout](https://github.com/torvalds/linux/blob/v2.6.38/drivers/staging/ath6kl/include/common/wmi.h)

The local driver diffs matched the normalized patch IDs at OpenWrt PR head `344eb22b2135d89eb9bac319e24866a43fc692e6`. Local `0500`–`0511` match PR patch prefixes `101`–`112`, local `0512` matches `010`, and local `0513` matches `113`. The test also used the [board patch](../device/ac2350-qca6006-usb.patch) with per-unit data supplied locally and the [hostapd patch](../patches/hostapd/951-nl80211-avoid-setting-identical-interface-mac.patch). Its scope is the listed driver patches and the separate country patch on this hardware and release build. [OpenWrt PR #27107](https://github.com/openwrt/openwrt/pull/27107)

After sysupgrade and boot, a separate receiver captured a fresh AP frame after each of two successive AP starts on 2.4 GHz channel 1, 20 MHz NOHT. Each frame contained exactly one Country IE, with `PL`. Hostapd reported `AP-ENABLED` and the host domain remained `PL: DFS-ETSI`. Earlier trials using a forced scan or a volatile BMI country override had yielded no country event or continued advertising `US`, respectively. An extra hostapd IE produced both `US` and `PL` in the same frame and was removed. [Author's initial observations](https://github.com/fibreoptique-sketch/r2350-openwrt-public/issues/1#issuecomment-7652137717)

A Huawei Windows laptop connected at 802.11g, completed WPA2 authentication and received a DHCP lease. Two 48 MiB downloads and two 24 MB uploads to a temporary HTTP server on the router completed. Application-layer rates were 16.33 and 19.69 Mb/s down and 18.80 and 18.26 Mb/s up. During the test, all 60 LAN echo requests returned (29 ms average, 111 ms maximum), and 59 of 60 Internet echo requests returned (40 ms average). These short measurements cover one router and one client on channel 1. Sustained operation, other clients and faster Wi-Fi modes remain unverified. WAN, wired LAN and both main APs were up afterward. Radio 2 was disabled at the end of testing.

## Suggested upstream scope

A board patch for review can enable `usb_phy0` together with `usb0`, document the measured GPIO behavior and augment the existing USB port node. Any common board patch needs a correct per-unit MAC source.

The two firmware files were obtained from the owner’s AC2350. This report contains only hardware observations and software version identifiers. Distribution of the blobs, board data or complete images requires licensing terms that cover the exact files.

AI was used throughout the local project work, including research, implementation, test tooling and this report. The project owner is not a technical specialist. The observations come from a physical router. Upstream patches are credited to their original authors.

- [Original OpenWrt support for the AC2350](https://lists.infradead.org/pipermail/lede-commits/2021-July/011117.html)
- [AR6006 support series and author’s hardware tests](https://lkml.rescloud.iu.edu/2611.3/16389.html)
- [Firmware redistribution discussion](https://lore-kernel.gnuweeb.org/linux-wireless/20261129142154.53536-1-pepe.schlehofer%40gmail.com/)
