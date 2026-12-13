#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 fibreoptique-sketch
# SPDX-License-Identifier: MIT
set -euo pipefail

tag="${1:-v25.12.6}"
if [[ "$#" -gt 1 || ! "$tag" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  printf 'Usage: %s [OpenWrt release tag]\n' "$0" >&2
  exit 2
fi

project="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
upstream=https://git.openwrt.org/openwrt/openwrt.git
git ls-remote --exit-code --tags --refs "$upstream" "refs/tags/$tag"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
git clone --quiet --depth 1 --branch "$tag" "$upstream" "$work/openwrt"
git -C "$work/openwrt" apply --check "$project/device/ac2350-qca6006-usb.patch"
printf 'Board patch applies to OpenWrt %s (%s).\n' "$tag" "$(git -C "$work/openwrt" rev-parse --short HEAD)"
