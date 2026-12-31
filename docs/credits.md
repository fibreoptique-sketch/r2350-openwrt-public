# Credits and source provenance

<!--
SPDX-FileCopyrightText: 2026 fibreoptique-sketch
SPDX-License-Identifier: CC-BY-4.0
-->

[fibreoptique-sketch](https://github.com/fibreoptique-sketch) maintains this hardware-testing project. AI assisted the local analysis, integration, testing and documentation. The observations were made on a physical router. [Project contact](https://github.com/fibreoptique-sketch/r2350-openwrt-public/issues)

| Work | Original contributor and source | Work in this repository |
|---|---|---|
| AC2350 QCA8337 DSA conversion | [Josef Schlehofer (BKPepe)](https://github.com/BKPepe), [OpenWrt PR #27108](https://github.com/openwrt/openwrt/pull/27108) and [commit 7ffa1829](https://github.com/openwrt/openwrt/commit/7ffa1829bc59c83038883646533236e142227bce) | [Hardware observations](ac2350-dsa-hardware.md) cover staged driver loading on 25.12.6 and normal startup on 25.12.7. |
| RX alignment behind the QCA tag | Rosen Penev (neheb), [patch 763 in OpenWrt PR #25709](https://github.com/openwrt/openwrt/commit/6bdd6e989dc0716b047119a69491ce6ec718f9e5) | [Local adaptation and measurements](ac2350-rx-alignment.md) on the legacy driver. |
| Initial OpenWrt AC2350 board support | [Evgeniy Isaev](https://github.com/eisaev), OpenWrt commit `6c148116f778bfd2db88476cee4753b32538eafe`. [DTS in the original source tree](https://github.com/openwrt/openwrt/blob/6c148116f778bfd2db88476cee4753b32538eafe/target/linux/ath79/dts/qca9563_xiaomi_aiot-ac2350.dts) | The tests use OpenWrt's existing board support. |
| QCA6006 board DTS, driver series, wiphy MAC address and RSN capability changes | [Josef Schlehofer (BKPepe)](https://github.com/BKPepe). [OpenWrt PR #27107](https://github.com/openwrt/openwrt/pull/27107) · [DTS commit](https://github.com/openwrt/openwrt/commit/9d54f1187f6235b1e66972edaefddde09e10e8bd) · [Wiphy MAC patch](https://lore-kernel.gnuweeb.org/linux-wireless/20261130121620.27137-1-pepe.schlehofer%40gmail.com/) · [RSN patch](https://lore-kernel.gnuweeb.org/linux-wireless/20261201223322.9011-1-pepe.schlehofer%40gmail.com/) | The stable-release DTS adaptation omits the ART NVMEM MAC cell and its references. The later exact-head hardware run used the complete upstream DTS. |
| ath6kl RTNL deadlock fix, local patch `0512` | Johannes Berg authored the fix. Jeff Johnson's sign-off is preserved in the patch. [Upstream Linux commit](https://github.com/torvalds/linux/commit/97aab70a03df478ffefcf890ed4be258c0240bcb) | Imported into the stable-release test series. |
| hostapd interface MAC fix, local patch `951` | Josef Schlehofer authored the patch. [OpenWrt PR series](https://github.com/openwrt/openwrt/pull/27107) | Imported for the stable-release test series. |
| Experiment `0520` | The AP country command and three-byte payload come from the historical Atheros WMI implementation. Josef Schlehofer's AR6006 work provides the driver base. [Historical source](https://android.googlesource.com/kernel/msm/+/bd22f5cfcfe8f68bf43b72daf4530cd7eedc9b7a/drivers/staging/ath6kl/wmi/wmi.c) | Local integration calls the existing command at AP start, with separate radio tests and documented limits. |
| odhcpd warning for an explicit zero lifetime | [rpigott](https://github.com/rpigott) proposed suppressing the warning. [Álvaro Fernández Rojas (Noltari)](https://github.com/Noltari) invited fresh evidence if it still applied. [David Härdeman (Alphix)](https://github.com/Alphix) authored the related lifetime fixes. [Earlier proposal](https://github.com/openwrt/odhcpd/pull/210) · [Maintainer reply](https://github.com/openwrt/odhcpd/pull/210#issuecomment-3396313149) · [Lifetime fixes](https://github.com/openwrt/odhcpd/pull/441) | Local hardware observation, independent regression results and a reproducible fixture. |

Josef reported the missing attribution in the initial public DTS adaptation. The patch header, README and hardware report were corrected, and the complete board review continues in PR #27107. [Attribution correction](https://github.com/fibreoptique-sketch/r2350-openwrt-public/issues/2) · [Independent test of the exact PR head](https://github.com/openwrt/openwrt/pull/27107#issuecomment-7659173110)

In the AP country discussion, Josef explained how the fullmac firmware constructs the beacon, pointed out an untested regulatory path through board data, and asked for tests with the exact OpenWrt base and patch set. The local experiments and reports responded to that discussion. [Josef's technical feedback](https://github.com/fibreoptique-sketch/r2350-openwrt-public/issues/1#issuecomment-7652137717)

Imported patches retain their author information and existing contribution trailers. The [upstream OpenWrt notice](../COPYING.openwrt) points to the accompanying [GPL text](../LICENSES/GPL-2.0) from OpenWrt 25.12.6. Source-specific notices apply to their respective files.
