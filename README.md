# OpenWrt on the Xiaomi AIoT AC2350

This project records board bring-up and compatibility tests for the Xiaomi AIoT AC2350 (R2350), with particular attention to the internal QCA6006 USB radio. It publishes the board changes, upstream-derived Wi-Fi patches, and a hardware test report.

**AI disclosure.** AI was used throughout the project, including research, implementation, test tooling and documentation. The project owner is not a technical specialist. Hardware observations came from a physical router. Upstream software and patches retain their original attribution.

## Hardware result

On OpenWrt 25.12.6 for `ath79/generic` with Linux 6.12.112 and Wi-Fi backports 6.18.55, the radio enumerated during the reboot after sysupgrade. The driver loaded firmware 5.1.0.9999 API 1 and hostapd reported `AP-ENABLED` on 2.4 GHz channel 1 in NOHT mode. Ethernet and both main radios returned after the upgrade. [Hardware test report](docs/qca6006-upstream-notes.md) · [Public report](https://gist.github.com/fibreoptique-sketch/6f696565a32e45ab58f9f8294348e740)

## Source files

- `device/ac2350-qca6006-usb.patch` enables the USB PHY and host, sets the startup GPIO level observed to enable enumeration, and describes the existing downstream USB port. A model-wide integration still needs a verified per-unit MAC source.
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

The QCA6006 tests used firmware and board data obtained from the owner’s AC2350. Distribution of those files and any image containing them requires terms covering those particular files. This repository contains source patches and documentation. Original license notices and upstream attribution continue to apply. [OpenWrt COPYING](https://github.com/openwrt/openwrt/blob/main/COPYING) · [AR6006 firmware discussion](https://lore-kernel.gnuweeb.org/linux-wireless/20261129142154.53536-1-pepe.schlehofer%40gmail.com/)
