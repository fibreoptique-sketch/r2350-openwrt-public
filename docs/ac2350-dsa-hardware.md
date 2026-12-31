# QCA8337 DSA on the Xiaomi AIoT AC2350

<!--
SPDX-FileCopyrightText: 2026 fibreoptique-sketch
SPDX-License-Identifier: CC-BY-4.0
-->

## 31 December 2026 follow-up on OpenWrt 25.12.7

On one cold start with both the router and modem power-cycled, the LAN bridge came up and WAN negotiated 1 Gbit/s full duplex. The router obtained two 20-second DHCP leases before the regular eight-hour lease. Upstream DNS socket errors were confined to a 31-second window during that transition. LAN DNS, external HTTPS and both main Wi-Fi networks worked afterwards. This sequence alone cannot identify the cause of the temporary leases.

This build used [OpenWrt 25.12.7](https://github.com/openwrt/openwrt/tree/be3d18fc70e57c6bda02945756935599bf4bb56b), Linux 6.12.122 and the release `ag71xx-legacy` driver. We adapted [BKPepe’s DSA conversion](https://github.com/openwrt/openwrt/commit/7ffa1829bc59c83038883646533236e142227bce) to the stable board files and used the normal boot sequence. The image included a separate QCA83xx PHY module, [the active-low reset button fix](https://github.com/openwrt/openwrt/commit/d1eac604626aa0d4baf30634a41e8031e74d74fa), six LuCI updates to `26.363.61380~1d5ca2b` and two local service changes. One lets dnsmasq start if the temporary AdBlock Fast servers file is absent. The other handles a configured zero router lifetime in odhcpd.

The USB radio stayed disabled. We used patches 101–125 from [BKPepe’s radio series](https://github.com/openwrt/openwrt/commit/c3b249b1b3f93852cb610510d55776334c198492), adjusting only 116 and 124 for the stable APIs. We numbered the hostapd patch 971 locally.

The [flow offload comparison](ac2350-flow-offload.md) used this build. The [RX alignment experiment](ac2350-rx-alignment.md) used a separate Linux 6.18.71 build. Both kept DSA enabled.

## 19 December 2026 trials on OpenWrt 25.12.6

All four Ethernet interfaces came up automatically after a clean upgrade on a modified OpenWrt 25.12.6 build. The WAN socket worked as `wan`. All three LAN interfaces forwarded traffic. The order of the physical LAN sockets remains unverified.

[Josef Schlehofer (BKPepe)](https://github.com/BKPepe) authored the DSA conversion in [OpenWrt PR #27108](https://github.com/openwrt/openwrt/pull/27108). This report describes a local adaptation. We have no hardware result for the unmodified DSA series in #27108.

## What was tested

| Environment | Scope |
| --- | --- |
| [Upstream base](https://github.com/openwrt/openwrt/commit/93296dc4e8365bb0526fb2308109826a7c03a9f9) and [PR head](https://github.com/openwrt/openwrt/commit/7ffa1829bc59c83038883646533236e142227bce) | Compiled and decoded both board DTBs. Checked board defaults, package selection and the QCA8K binding. The schema check was targeted. |
| OpenWrt 25.12.6 `r33311-981c978eff`, ath79/generic, Linux 6.12.112 | Two successful DSA installations, one with manual driver loading and one with automatic loading. Both used the same embedded board DTB. |
| OpenWrt x86/64 `r39419-5e5b4b3dbe`, Linux 6.18.67, QEMU and `mac80211_hwsim` | Wi-Fi management, virtual forwarding and DHCP recovery after virtual WAN loss. A separate WSL2 fixture checked VLAN isolation. Neither simulation exercises QCA8337 hardware. |

The local QCA8337 node, including the internal MDIO bus, matched [the PR's board DTS](https://github.com/openwrt/openwrt/blob/7ffa1829bc59c83038883646533236e142227bce/target/linux/ath79/dts/qca9563_xiaomi_aiot-ac2350.dts). Other board DTS changes concerned USB. The stable build disabled `CONFIG_AR8216_PHY`, retained `CONFIG_SWCONFIG` in the kernel and omitted the swconfig userspace package. The legacy AG71xx MAC and MDIO, QCA8K, QCA83xx PHY and QCA tag driver were modules. This leaves coexistence with the upstream built-in AR8216 driver untested.

Both installations used `sysupgrade -n` with preconfigured Wi-Fi management and translated settings in the image. The PR raises the compatibility version to 1.1. Our local translation does not demonstrate automatic migration by sysupgrade.

Two earlier local trials lost management access and required TFTP recovery. A local image packaging error left the root and configuration directories at mode 0700. This blocked ubusd in an offline MIPS reproduction. Both directories were corrected to 0755 before the successful trials. Boot logs from the failed trials were unavailable, so their precise cause on hardware is unknown.

## Hardware observations

1. **Manual startup.** After Wi-Fi management worked, we loaded `ag71xx_legacy`, `ag71xx_legacy_mdio` and `qca8k` in sequence. The CPU link reported 1 Gbit/s full-duplex SGMII.
2. **Ports.** With the modem disconnected, all three LAN interfaces had carrier. We observed traffic in both directions on each member of `br-lan`. The WAN interface stayed outside the bridge. After reconnecting the modem to the WAN socket, `ifup wan` obtained an IPv4 DHCP lease and a default route. DNS and HTTPS from a client worked.
3. **Indicators.** The owner saw steady blue at the front and flashing green at the rear WAN jack. The front LED followed the `wan` netdev link with RX/TX triggers disabled. Link-down and the PR's default activity triggers remain untested.
4. **Automatic startup.** The next build waited for Wi-Fi management and firewall readiness, then repeated the driver sequence and requested WAN automatically. Wi-Fi was ready at 87.46 s, the switch at 93.22 s and WAN carrier at 98.43 s. The same boot ran for over three hours with zero recorded WAN carrier losses. We did not cold-boot this 25.12.6 build.

## Routing measurements

Software flow offload was enabled and hardware flow offload was disabled throughout the 25.12.6 tests. The automatic build carried an ordinary wired download on a 150 Mb/s downstream service. We previously listed a 20 Mb/s upstream tier without independent confirmation. The figures include background traffic and link overhead. We sampled interface byte counters and CPU ticks from `/proc/stat` 13 times per interval. Rates use the byte delta multiplied by eight, divided by elapsed seconds and one million. CPU busy excludes idle and iowait.

| Observation | Duration | WAN RX | LAN3 TX | Mean CPU busy |
| --- | ---: | ---: | ---: | ---: |
| Concurrent filesystem checks | 62.35 s | 152.91 Mb/s | 150.37 Mb/s | 79.60% |
| Sampler alone | 74.02 s | 153.38 Mb/s | 152.56 Mb/s | 73.92% |

WAN errors and drops did not increase in either interval. LAN3 RX drops were unchanged during both intervals and reached 19 later on the same boot. Their cause is unknown. That counter measures traffic entering the router from the LAN client.

### Earlier swconfig comparison over Wi-Fi

The same 5 GHz client used IPv4 HTTPS to Cloudflare on different days. We alternated three 40 MB downloads and three 12 MB uploads per build. All twelve requests returned HTTP 200. An earlier failed 80 MB calibration was excluded. The table shows medians and observed ranges.

| Build | Download, Mb/s | Upload, Mb/s |
| --- | ---: | ---: |
| swconfig | 25.51 (25.25–25.79) | 9.87 (9.76–10.05) |
| DSA with manual startup | 32.25 (24.51–36.36) | 10.05 (10.05–10.16) |

Wi-Fi rates, background traffic and Internet conditions differed. The results cannot establish a routing speedup or quantify a regression. The [wired comparison discussed in #17249](https://github.com/openwrt/openwrt/pull/17249#issuecomment-5756232321) would require the same isolated wired peers, settings and traffic in both directions on each build.

## Limits of the archived trials

We did not map each numbered LAN socket to its interface, check the front WAN LED with the PR’s default triggers or compare wired forwarding under identical conditions. The experimental work has ended. We will not revisit these variants or repeat the tests.

The device owner is a non-technical user. AI assisted with the builds, test automation, analysis and writing. [Project contact](https://github.com/fibreoptique-sketch/r2350-openwrt-public/issues)
