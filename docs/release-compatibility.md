# Release compatibility

<!--
SPDX-FileCopyrightText: 2026 fibreoptique-sketch
SPDX-License-Identifier: CC-BY-4.0
-->

The hardware test used OpenWrt 25.12.6, Linux 6.12.112 and Wi-Fi backports 6.18.55. The 25.12 stable-branch rehearsal at OpenWrt commit `d71f610f42d5b159db5c9f855b309ec56a33ec27` used Linux 6.12.121 and Mbed TLS 3.6.8.

The stable-release adaptation of Josef Schlehofer’s board patch applied cleanly to the rehearsal source and to the official `v25.12.6` tag (commit `64900e7`). These were patch-application checks of the copy that omits the ART NVMEM MAC cell and its consumer properties. The test image reports revision `r33311-981c978eff`. A source comparison confirmed that Linux 6.12.121 already included the six general kernel backports used in the original test build. [OpenWrt PR #27107](https://github.com/openwrt/openwrt/pull/27107)

Review the final release tag before selecting backports. Changes to the kernel and Wi-Fi backports need a fresh patch review. Verify Ethernet, both main Wi-Fi radios and the optional QCA6006 independently before recommending an upgrade.

[OpenWrt release announcement](https://lists.openwrt.org/pipermail/openwrt-announce/2026-December/000091.html)
