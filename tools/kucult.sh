#!/bin/sh
PREREQ="plymouth"
prereqs() { echo "$PREREQ"; }
case "$1" in prereqs) prereqs; exit 0 ;; esac
for d in amdgpu radeon nvidia i915 xe netronome liquidio qed bnx2x cxgb4 qlogic; do
  rm -rf "$DESTDIR/usr/lib/firmware/$d" "$DESTDIR/lib/firmware/$d"
done
find "$DESTDIR" \( -path '*/drivers/gpu/drm/amd' -o -path '*/drivers/gpu/drm/nouveau' -o -path '*/drivers/gpu/drm/radeon' -o -path '*/drivers/gpu/drm/i915' -o -path '*/drivers/gpu/drm/xe' \) -prune -exec rm -rf {} +
depmod -b "$DESTDIR" "$version"
