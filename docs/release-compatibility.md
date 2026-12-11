# Release compatibility

The hardware test used OpenWrt 25.12.6, Linux 6.12.112 and Wi-Fi backports 6.18.55. The 25.12 stable-branch rehearsal at OpenWrt commit `d71f610f42d5b159db5c9f855b309ec56a33ec27` used Linux 6.12.121 and Mbed TLS 3.6.8.

The board patch applied cleanly to the rehearsal source. A source comparison confirmed that Linux 6.12.121 already included the six general kernel backports used in the original test build.

Review the final release tag before selecting backports. Changes to the kernel and Wi-Fi backports need a fresh patch review. Verify Ethernet, both main Wi-Fi radios and the optional QCA6006 independently before recommending an upgrade.

[OpenWrt release announcement](https://lists.openwrt.org/pipermail/openwrt-announce/2026-December/000091.html)
