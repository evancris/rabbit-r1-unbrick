#!/bin/bash
# Flash stock rabbitOS v0.8.293 to slot A of one specific Rabbit R1.
# ERASES userdata. Leaves the preloader, slot B, IMEI/calibration partitions
# and the bootloader lock state alone. Stops at the first failure. No reboot.
set -euo pipefail

SERIAL="${1:?usage: $0 <fastboot serial> <firmware folder>}"
DIR="${2:?usage: $0 <fastboot serial> <firmware folder>}"
fb() { fastboot -s "$SERIAL" "$@"; }
var() { fb getvar "$1" 2>&1 | sed -n "s/^$1: *//p"; }

cd "$DIR"
[ "$(var product)" = "k65v1_64_bsp" ] || { echo "ABORT: wrong product"; exit 2; }
[ "$(var unlocked)" = "yes" ]         || { echo "ABORT: bootloader locked"; exit 2; }
[ "$(var current-slot)" = "a" ]       || { echo "ABORT: slot A not active"; exit 2; }
[ "$(var battery-soc-ok)" = "yes" ]   || { echo "ABORT: battery too low"; exit 2; }

PARTS="vbmeta_a:vbmeta.img vbmeta_system_a:vbmeta_system.img vbmeta_vendor_a:vbmeta_vendor.img
dtbo_a:dtbo.img boot_a:boot.img md1img_a:md1img.img spmfw_a:spmfw.img scp_a:scp.img
sspm_a:sspm.img gz_a:gz.img tee_a:tee.img logo:logo.bin super:super.img"

for p in $PARTS userdata:userdata.img lk_a:lk.img; do
  [ -s "${p#*:}" ] || { echo "ABORT: missing ${p#*:}"; exit 2; }
done

step() { echo "=== $(date +%T) $*"; }
for p in $PARTS; do
  step "flash ${p%%:*}"
  fb flash "${p%%:*}" "${p#*:}"
done
step "erase userdata"
fb erase userdata
step "flash userdata"
fb flash userdata userdata.img
step "flash lk_a"
fb flash lk_a lk.img
step "ALL PARTS FLASHED"
fb devices
