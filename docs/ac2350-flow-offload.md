# Software flow offload and RX FIFO events on the AC2350

<!--
SPDX-FileCopyrightText: 2026 fibreoptique-sketch
SPDX-License-Identifier: CC-BY-4.0
-->

**Archived experiment.** We have ended this line of investigation and will not repeat these tests.

On one Xiaomi AIoT AC2350, CPU use and RX FIFO events rose when we disabled software flow offload and fell when we restored it. Reverse traffic also increased substantially, leaving the cause unresolved.

## Method

We used the [25.12.7 local DSA build](ac2350-dsa-hardware.md#31-december-2026-follow-up-on-openwrt-25127) with Linux 6.12.122, `ag71xx-legacy`, IPv4 DHCP and a 5 GHz client. Hardware offload stayed off. SQM was absent. We kept DSA enabled and did not toggle GRO.

Each phase used three concurrent HTTP/1.1 connections to one fixed IPv4 address for `speed.cloudflare.com` over TLS on 31 December 2026. Each downloaded 48,000,000 bytes from `/__down?bytes=48000000` at a client-side limit of 3,413,333 bytes/s. We matched the original TCP tuples to the conntrack offload flags. All nine requests completed. Client pacing can still produce bursts.

We used complete sampling intervals inside seconds 3–12 after launch. We took deltas from `/proc/net/dev` and `/proc/stat`. CPU busy excludes idle and iowait. Softirq is a percentage of total CPU time. The last column also includes startup and drain.

| Software offload | Sampled seconds | WAN RX Mb/s | WAN RX / TX packets/s | Busy / softirq % | Interior FIFO | Full run FIFO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| On | 8.11 | 84.59 | 7,628 / 1,027 | 65.10 / 56.97 | 0 | 0 |
| Off | 7.04 | 84.07 | 7,591 / 2,703 | 97.87 / 93.32 | 95 | 276 |
| Restored | 6.99 | 88.59 | 7,936 / 1,130 | 68.38 / 61.37 | 24 | 34 |

We excluded an initial control because our parser missed the shorter offloaded conntrack records. We corrected the parser. Competing traffic affected a second attempt and prevented the final control. The table covers one complete sequence after isolating that traffic.

## Interpretation

The WAN RX spread (maximum divided by minimum, minus one) was 5.38% against a 5% limit. WAN TX rates were 0.449, 1.357 and 0.530 Mb/s, well outside our 10% tolerance. We did not classify the return packets. The three full observations each received about 150 MB on WAN.

The [MAC driver](https://github.com/openwrt/openwrt/blob/be3d18fc70e57c6bda02945756935599bf4bb56b/target/linux/ath79/files/drivers/net/ethernet/atheros/ag71xx/ag71xx_main.c#L1389-L1392) increments `eth0` RX FIFO once per observed overflow flag. It cannot count lost frames from that flag. Sampled WAN error and drop counters stayed flat. We cannot isolate the effect of offload or compare DSA with swconfig from this run.

The non-technical device owner used AI for test automation, analysis and writing.
