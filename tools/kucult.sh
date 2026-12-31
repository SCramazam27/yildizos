#!/bin/sh
PREREQ=""
prereqs() { echo "$PREREQ"; }
case "$1" in prereqs) prereqs; exit 0 ;; esac
. /usr/share/initramfs-tools/hook-functions
# Moduller ve yazilimlari kancalardan SONRA kopyalanir: once kopyalat, sonra ayikla
apply_add_modules
K="$DESTDIR/usr/lib/modules/$version/kernel/drivers"
for d in gpu/drm/amd gpu/drm/nouveau gpu/drm/radeon gpu/drm/i915 gpu/drm/xe net/ethernet/netronome net/ethernet/cavium net/ethernet/qlogic net/ethernet/chelsio net/ethernet/broadcom/bnx2x scsi/qla2xxx; do
  rm -rf "$K/$d"
done
for d in amdgpu radeon nvidia i915 xe netronome liquidio qed bnx2x cxgb4 qlogic; do
  rm -rf "$DESTDIR/usr/lib/firmware/$d"
done
