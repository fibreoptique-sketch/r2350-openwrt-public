# OpenWrt on the Xiaomi AIoT AC2350

<!--
SPDX-FileCopyrightText: 2026 fibreoptique-sketch
SPDX-License-Identifier: CC-BY-4.0
-->

This project records compatibility tests for the Xiaomi AIoT AC2350 (R2350), with particular attention to the internal QCA6006 USB radio. It shares hardware observations, a stable-release adaptation of upstream patches and a separate AP country experiment.

## Downstream test reports

- [0539 — WMI submission failures and AP telemetry](docs/0539-wmi.md) includes fault injection results and controls.
- [0542 — PHY defaults at startup](docs/0542-netifd.md) compares three warm upgrades and five simulated configurations.

**AI disclosure.** The issues described here surfaced during day-to-day work with the router. AI assisted with source analysis, local fixes, testing and documentation. The project owner is not a technical specialist. Hardware observations came from a physical router. Upstream software and patches retain their original attribution.

## Project attribution and contact

Project owner and maintainer [fibreoptique-sketch](https://github.com/fibreoptique-sketch) can be contacted through the [project issue tracker](https://github.com/fibreoptique-sketch/r2350-openwrt-public/issues). [Josef Schlehofer (BKPepe)](https://github.com/BKPepe) authored the upstream DTS and driver series tested here. Refer to the individual patch headers for other upstream authors. [OpenWrt PR #27107](https://github.com/openwrt/openwrt/pull/27107)

[Credits and source provenance](docs/credits.md) · [Contribution guidelines](docs/CONTRIBUTING.md)

## Hardware result

On OpenWrt 25.12.6 for `ath79/generic` with Linux 6.12.112 and Wi-Fi backports 6.18.55, the radio enumerated during the reboot after sysupgrade. The driver loaded firmware 5.1.0.9999 API 1 and hostapd reported `AP-ENABLED` on 2.4 GHz channel 1 in NOHT mode. Ethernet and both main radios returned after the upgrade. [Hardware test report](docs/qca6006-upstream-notes.md) · [Public report](https://gist.github.com/fibreoptique-sketch/6f696565a32e45ab58f9f8294348e740)

The later hardware test of the exact PR #27107 revision verified the ART MAC cell in Josef Schlehofer’s DTS. The AP advertised `US` on three starts. A single client completed the 30-minute trial with zero inactivity disassociations. [Exact PR test results](docs/qca6006-upstream-notes.md#exact-openwrt-pr-27107-hardware-test) · [Upstream discussion](https://github.com/openwrt/openwrt/pull/27107#issuecomment-7659173110)

If you have another AC2350 with a QCA6006-enabled test build, use the [hardware test worksheet](docs/qca6006-test-worksheet.md) to submit a comparable result. A report that stops at the first failing step is useful too.

## QCA8337 switch and DSA

The [hardware report](docs/ac2350-dsa-hardware.md) covers the original 25.12.6 trials and a 25.12.7 cold start on one AC2350 using a local adaptation of [Josef Schlehofer’s DSA conversion](https://github.com/openwrt/openwrt/pull/27108). Separate reports examine [RX alignment](docs/ac2350-rx-alignment.md) and [software flow offload](docs/ac2350-flow-offload.md). These are archived observations. We have ended this series of experiments and will not repeat the tests.

## Source files

- [`device/ac2350-qca6006-usb.patch`](device/ac2350-qca6006-usb.patch) is a test adaptation of **Josef Schlehofer (BKPepe)**’s board patch, “ath79: enable the QCA6006 radio on Xiaomi AIoT AC2350.” The public test copy omits the ART NVMEM MAC cell and its consumer properties. The complete board change and DTS review are in the upstream PR. [OpenWrt PR #27107](https://github.com/openwrt/openwrt/pull/27107) · [Original commit](https://github.com/openwrt/openwrt/commit/9d54f1187f6235b1e66972edaefddde09e10e8bd)
- `patches/mac80211/ath/` and `patches/hostapd/` hold the driver and hostapd patches used as the basis for the radio experiments. Consult their headers for upstream authorship.
- `patches/experimental/` contains the opt-in AP country patch. The follow-up verified a single `PL` Country IE on two AP starts and WPA2, DHCP and two-way traffic with a Huawei Windows laptop. [Follow-up hardware report](docs/qca6006-upstream-notes.md#ap-specific-wmi-country-command)
- `scripts/check-board-patch.sh` checks the board patch against an official OpenWrt release tag.
- `docs/release-compatibility.md` records the stable-branch rehearsal and verification limits.

## Check the board patch

From the repository root, run:

```sh
bash scripts/check-board-patch.sh v25.12.6
```

This checks whether the board patch applies to the selected official OpenWrt tag. It does not build or flash an image.

## Firmware and licensing

| Material | License and scope |
|---|---|
| Standalone tools in `scripts/` | [MIT](LICENSES/MIT.txt). Preserve the copyright and license notice when redistributing the tools. |
| Original project documentation in this README and `docs/` | [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Credit `fibreoptique-sketch`, cite the source and license, and indicate changes. Quoted and imported material keeps its original terms and attribution. |
| Imported patches and adaptations of upstream source | The applicable upstream terms and original notices continue to apply. [OpenWrt notice](COPYING.openwrt) · [Referenced GPL text](LICENSES/GPL-2.0) · [Credits and source provenance](docs/credits.md) |

The QCA6006 tests used firmware and board data obtained from the owner’s AC2350. Those files and images containing them remain local. Redistribution requires terms covering those particular files. [AR6006 firmware discussion](https://lore-kernel.gnuweeb.org/linux-wireless/20261129142154.53536-1-pepe.schlehofer%40gmail.com/)

## Router Advertisement regression test

The [odhcpd reproduction guide](docs/odhcpd-ra-zero-test.md) compares two daemon builds in an isolated Linux namespace. It checks whether an intentional zero router lifetime produces a warning and verifies the lifetimes sent to clients.
