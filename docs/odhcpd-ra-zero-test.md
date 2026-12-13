# Reproduce the odhcpd warning for an intentional zero router lifetime

<!--
SPDX-FileCopyrightText: 2026 fibreoptique-sketch
SPDX-License-Identifier: CC-BY-4.0
-->

An IPv6 LAN can advertise a local prefix and DNS while setting the Router Advertisement header lifetime to zero. This fixture checks the warning and the lifetimes in packets received on the peer of an isolated veth pair. It grew out of routine work on an AC2350 with AI assistance. `rpigott` proposed the earlier warning change and David Härdeman (Alphix) authored the related lifetime corrections. [Prior proposal](https://github.com/openwrt/odhcpd/pull/210) · [Related lifetime changes](https://github.com/openwrt/odhcpd/pull/441) · [Local runtime results](https://github.com/openwrt/odhcpd/pull/210#issuecomment-7668086938)

## Run the test

Use Linux with IPv6, Python 3, `ip` and `unshare`, and permission to create user and network namespaces. Provide two native odhcpd executables with their shared libraries available. Build both from the same commit, with identical options except for the warning change in the candidate. The verified pair used x86-64, IPv6-only builds with ubus disabled, at source revision `2ff11d6b41d2bd53e6d5a2336694438e9b0e33a0`. In the candidate, the two fallback warning calls run only when the configured `iface->ra_lifetime` is nonzero. The RA header and option calculations stay as they are.

Run from the root of this repository, replacing the two example executable paths:

```sh
unshare --user --map-root-user --net python3 scripts/check-odhcpd-ra-zero.py \
  ./baseline/odhcpd ./candidate/odhcpd
```

The fixture starts each daemon with a temporary UCI configuration, creates a synthetic ULA prefix on the veth pair, and leaves the namespace without an IPv6 default route. A fresh namespace and the temporary configuration disappear when the run finishes. The test checks the RA header lifetime and the lifetimes of the Prefix Information and Recursive DNS Server options.

## Reference results

| Configured lifetime | Baseline warning | Candidate warning | Advertised router lifetime | Prefix valid/preferred | DNS lifetime |
|---|---|---|---|---|---|
| 0 s | Present | Absent | 0 s | 5400/2700 s | 12 s |
| 2700 s | Present | Present | 0 s | 5400/2700 s | 2700 s |

This fixture covers the no-default-route case. A separate runtime fixture would be needed for the warning path with a default route and no public prefix. Share the tested commits, build options and summarized output in the existing upstream thread. [odhcpd PR #210](https://github.com/openwrt/odhcpd/pull/210)
