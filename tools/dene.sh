set -e
export DEBIAN_FRONTEND=noninteractive
sed -i 's/^Components: main$/Components: main non-free-firmware/' /etc/apt/sources.list.d/debian.sources
apt-get update -qq
apt-get install -y -qq linux-image-amd64 initramfs-tools firmware-amd-graphics firmware-nvidia-graphics plymouth zstd >/dev/null 2>&1
v=$(ls /usr/lib/modules | head -1)
say() { echo "== $1: $(lsinitramfs /tmp/i.img | grep -c 'firmware/amdgpu/') amdgpu, $(lsinitramfs /tmp/i.img | grep -c 'firmware/nvidia/.*bin') nvidia, $(ls -l /tmp/i.img | awk '{print $5}') bayt" >> /out/i.txt; }
mkinitramfs -o /tmp/i.img $v; say "hook yok"
install -m755 /w/kucult.sh /etc/initramfs-tools/hooks/zz-ramos-kucult
mkinitramfs -v -o /tmp/i.img $v > /tmp/v.log 2>&1; say "eski hook"
grep -n -i "ramos\|hooks/plymouth" /tmp/v.log | head >> /out/i.txt || true
sed -i 's/^PREREQ=.*/PREREQ=""/' /etc/initramfs-tools/hooks/zz-ramos-kucult
mkinitramfs -v -o /tmp/i.img $v > /tmp/v.log 2>&1; say "PREREQ bos"
grep -n -i "ramos" /tmp/v.log | head >> /out/i.txt || true
set +e
echo "== mkinitramfs" >> /out/i.txt
grep -n -A45 'run_scripts /etc/initramfs-tools/hooks\|run_scripts "\${CONFDIR}/hooks"' /usr/sbin/mkinitramfs >> /out/i.txt
grep -n 'run_scripts\|firmware' /usr/sbin/mkinitramfs >> /out/i.txt
echo "== modul" >> /out/i.txt
lsinitramfs /tmp/i.img | grep -c 'amdgpu.ko' >> /out/i.txt || true
dpkg-query -W initramfs-tools >> /out/i.txt
sed -n 441,520p /usr/sbin/mkinitramfs >> /out/i.txt; echo "== fn" >> /out/i.txt; grep -n -A14 "^manual_add_modules\|^apply_add_modules\|^dep_add_modules()" /usr/share/initramfs-tools/hook-functions >> /out/i.txt
