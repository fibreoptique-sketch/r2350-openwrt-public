# RX alignment on the Xiaomi AIoT AC2350

<!--
SPDX-FileCopyrightText: 2026 fibreoptique-sketch
SPDX-License-Identifier: CC-BY-4.0
-->

**Archived experiment.** We have ended this line of investigation and will not repeat these tests.

Moving the receive offset from 66 to 64 bytes aligned every directly encapsulated IP header we observed on one QCA9563 with a QCA8337 switch. This experiment measured header placement. Its throughput results were inconclusive.

## What changed

Rosen Penev’s [patch 763 in OpenWrt PR #25709](https://github.com/openwrt/openwrt/commit/6bdd6e989dc0716b047119a69491ce6ec718f9e5) accounts for DSA tag length in the upstream ag71xx driver. We adapted that idea to `ag71xx-legacy` on [OpenWrt c54467d67d](https://github.com/openwrt/openwrt/commit/c54467d67de3616a7e683b976f2be599e954e542), Linux 6.18.71, with [Josef Schlehofer’s DSA conversion](https://github.com/openwrt/openwrt/commit/7ffa1829bc59c83038883646533236e142227bce) adapted locally.

At interface open, the candidate selected offset 64 only for the QCA9560-compatible MAC with two-byte IP alignment and an attached QCA tagger requesting two bytes of headroom. The Ethernet header and tag put the IP header at byte 82 on the reference build and byte 80 on the candidate. The conduit MTU was 1502. Both builds used NAPI weight 32, the same instrumentation and identical SquashFS contents. Local patches 919 and 920 added timing and alignment counters. Only the candidate included the offset change (921).

## Measurement

After stripping the QCA tag, we checked the data pointer modulo four for IPv4 and IPv6 EtherTypes. We skipped inner VLAN parsing. A separate system-wide MIPS counter recorded kernel address-error handler entries before emulation. We could not associate individual entries with particular frames.

Each build had one light-traffic observation and one uncapped BitTorrent download to the same 5 GHz client. These are whole-window counts.

| Traffic | Offset | Seconds | Misaligned / observed IP headers | Kernel entries |
| --- | ---: | ---: | ---: | ---: |
| Light | 66 | 10.37 | 3,235 / 3,235 | 6,892 |
| Light | 64 | 10.38 | 0 / 5,318 | 0 |
| Download | 66 | 117.35 | 1,524,379 / 1,524,379 | 4,094,658 |
| Download | 64 | 87.31 | 0 / 667,749 | 0 |

## Limits

Mean WAN RX was 152.18 and 76.43 Mb/s respectively. Even in intervals of at most two seconds at 120 Mb/s or above, frames per WAN MB differed by 15.4%, exceeding our 10% limit. The full download windows recorded 2 and 135 RX FIFO events. These runs cannot establish a speed gain, a FIFO regression or production readiness. We did not run the original #25709 driver on this unit.

The non-technical device owner used AI for the adaptation, test automation, analysis and writing.
