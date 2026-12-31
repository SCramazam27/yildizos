export DEBIAN_FRONTEND=noninteractive
sed -i 's/^Components: main$/Components: main non-free-firmware/' /etc/apt/sources.list.d/debian.sources
apt-get update -qq
apt-get install -y -qq linux-image-amd64 initramfs-tools firmware-amd-graphics firmware-nvidia-graphics plymouth zstd >/dev/null 2>&1
v=$(ls /usr/lib/modules | head -1)
say() { echo "== $1: $(lsinitramfs /tmp/i.img | grep -c 'firmware/amdgpu/') amdgpu, $(lsinitramfs /tmp/i.img | grep -c 'firmware/nvidia/.*bin') nvidia, $(ls -l /tmp/i.img | awk '{print $5}') bayt" >> /out/i.txt; }
mkinitramfs -o /tmp/i.img $v; say "hook yok"
install -m755 /w/kucult.sh /etc/initramfs-tools/hooks/zz-ramos-kucult
mkinitramfs -o /tmp/i.img $v >> /out/i.txt 2>&1; echo "kod $?" >> /out/i.txt; say "yeni hook"
lsinitramfs /tmp/i.img | grep -E 'drm/.*\.ko' >> /out/i.txt
