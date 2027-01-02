"""RamOS 7.0: acilis suresi, RAM, Wi-Fi, diske kurulum ve kurulu sistemin acilisi."""
import glob, os, subprocess, sys, time, traceback
sys.path.insert(0, "tools")
from vm import VM, live_args, MEASURE

iso = glob.glob("iso/*.iso")[0]
log = open("out/rapor.txt", "w")
def say(*a):
    print(*a, flush=True); print(*a, file=log, flush=True)

def measure(vm, title):
    say(f"\n######## {title}")
    for c in MEASURE:
        say(f"\n$ {c}\n{vm.sh(c)}")

def run(vm, text):
    vm.key("alt-f2"); time.sleep(4); vm.type(text); time.sleep(1); vm.key("ret")

def soguk_acilis():
    vm = VM(["-cdrom", iso, "-boot", "d"])
    start = time.time()
    for t in range(2, 51, 2):
        time.sleep(max(0, start + t - time.time()))
        vm.hmp(f"screendump out/bios-{t:03}.ppm")
    time.sleep(2); vm.quit()

def canli():
    subprocess.run("qemu-img create -f qcow2 /tmp/disk.qcow2 40G", shell=True, check=True)
    vm = VM(live_args(iso) + ["-drive", "file=/tmp/disk.qcow2,if=virtio"])
    say("seri kabuk:", vm.wait_shell())
    vm.idle(90)
    measure(vm, "CANLI")
    vm.shot("a-masaustu")
    run(vm, "ramos-baslat"); time.sleep(6); vm.shot("b-baslat"); vm.key("esc"); time.sleep(2)
    vm.key("meta_l"); time.sleep(3); vm.shot("c-wintusu"); vm.key("esc"); time.sleep(2)
    vm.key("meta_l-a"); time.sleep(6); vm.shot("c2-hizli"); vm.key("esc"); time.sleep(2)
    vm.key("meta_l"); time.sleep(0.7); vm.shot("c6-baslat-hiz"); time.sleep(2); vm.key("esc"); time.sleep(2)
    vm.key("meta_l-w"); time.sleep(4); vm.shot("c7-widget"); vm.key("esc"); time.sleep(2)
    run(vm, "thunar"); time.sleep(6); run(vm, "mousepad"); time.sleep(6)
    vm.key("meta_l-tab"); time.sleep(6); vm.shot("c8-gorev"); vm.key("esc"); time.sleep(3)
    say(vm.sh("pkill -x mousepad; thunar -q; true"))
    say("kabuk:", vm.sh("ps -C ramos-kabuk -o rss,args; pgrep -af ramos-kabuk", 30))
    run(vm, "ramos-magaza"); time.sleep(45); vm.shot("c3-magaza")
    say("arama kutusu", vm.press(r"^ara$", lowest=False)); time.sleep(1); vm.type("Hesap"); time.sleep(3)
    say("hesap makinesi kur", vm.press(r"^Kur$", lowest=True)); vm.idle(20); vm.shot("c4-kuruluyor")
    vm.idle(220); vm.shot("c5-kuruldu")
    say(vm.sh("df -h / ; tail -3 /home/ramos/.xsession-errors", 60))
    # dil degistirme: Almanca, Arapca, Japonca, sonra yine Turkce
    for d in ("de", "ar", "ja", "tr"):
        say(d, vm.sh("su - ramos -c 'DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000 ramos-dil --uygula %s'" % d, 60))
        time.sleep(8); vm.shot("l-%s-masaustu" % d)
        vm.key("meta_l"); time.sleep(6); vm.shot("l-%s-baslat" % d); vm.key("esc"); time.sleep(2)
        vm.key("meta_l-a"); time.sleep(6); vm.shot("l-%s-hizli" % d); vm.key("esc"); time.sleep(2)
        run(vm, "ramos-magaza"); time.sleep(8); vm.shot("l-%s-magaza" % d); say(vm.sh("pkill -f bin/ramos-magaza; true"))
    say("locale:", vm.sh("locale -a", 30))
    say("magazadan kurulanlar:", vm.sh("su - ramos -c 'flatpak list --app --columns=application'", 60))
    say(vm.sh("pkill -f bin/ramos-magaza; true"))

    if not os.environ.get("YALNIZ"):
        wifi(vm)
    say("\n######## KURULUM")
    kur(vm)

def wifi(vm):
    say("\n######## WIFI (sanal radyo: mac80211_hwsim)")
    say(vm.sh("modprobe mac80211_hwsim radios=2; sleep 6; nmcli -t -f DEVICE,TYPE,STATE dev"))
    say(vm.sh("ufw allow in on wlan1; nmcli dev wifi hotspot ifname wlan1 ssid ramtest password ramos12345; sleep 8", 90))
    say(vm.sh("nmcli dev wifi rescan ifname wlan0; sleep 6; nmcli -f SSID,SECURITY,SIGNAL dev wifi list ifname wlan0", 60))
    run(vm, "xfce4-terminal"); time.sleep(8)
    vm.type("nmcli dev wifi connect ramtest password ramos12345 ifname wlan0"); vm.key("ret"); vm.idle(30)
    vm.shot("d-wifi")
    say(vm.sh("nmcli -t -f DEVICE,STATE,CONNECTION dev; iw dev wlan0 link; ip -4 -br addr show wlan0"))
    say(vm.sh("nmcli -t -f NAME con show --active"))
    vm.sh("nmcli dev disconnect wlan0; nmcli dev disconnect wlan1; rmmod mac80211_hwsim", 60)
    vm.type("exit"); vm.key("ret"); time.sleep(3)


def kur(vm):
    run(vm, "ramos-kur"); time.sleep(10); vm.shot("e-parola")
    vm.type("live"); vm.key("ret"); vm.idle(25); vm.shot("f-hosgeldin")
    ileri = r"^(İleri|Ileri|leri|Sonraki|İler1|Heri)$"
    say("ileri1", vm.press(ileri)); time.sleep(10); vm.shot("g-konum")
    say("ileri2", vm.press(ileri)); time.sleep(6); vm.shot("h-klavye")
    say("ileri3", vm.press(ileri)); time.sleep(10); vm.shot("i-bolum")
    say("diski sil", vm.press(r"^(sil|Sil)$", lowest=False)); time.sleep(5); vm.shot("j-bolum-secili")
    say("ileri4", vm.press(ileri)); time.sleep(6); vm.shot("k-kullanici")
    vm.type("test"); vm.key("tab"); vm.key("tab"); vm.key("tab"); vm.type("deneme123"); vm.key("tab"); vm.type("deneme123")
    time.sleep(2); vm.shot("l-kullanici-dolu")
    say("ileri5", vm.press(ileri)); time.sleep(6); vm.shot("m-ozet")
    say("kur", vm.press(r"^(Kur|Yükle)$")); time.sleep(5); vm.shot("n-onay")
    start = time.time()
    vm.idle(60); vm.shot("o-kuruluyor")
    done = False
    while time.time() - start < 1200 and not done:
        vm.idle(40)
        t = " ".join(w[0] for w in vm.words())
        done = any(x in t for x in ("eniden", "Bitir", "amamlandı", "aşarısız"))
    say("kurulum suresi (sn):", int(time.time() - start), done)
    vm.shot("p-bitti")
    say(vm.sh("tail -40 /root/.cache/calamares/session.log | cut -c1-200"))
    vm.sh("sync")
    vm.quit()

def kurulu():
    vm = VM(["-drive", "file=/tmp/disk.qcow2,if=virtio"])
    start = time.time()
    for t in range(2, 41, 2):
        time.sleep(max(0, start + t - time.time()))
        vm.hmp(f"screendump out/disk-{t:03}.ppm")
    vm.shot("r-giris")
    vm.type("deneme123"); vm.key("ret"); vm.idle(30); vm.shot("s-kurulu-masaustu")
    vm.quit()

import os
for f in ((canli, kurulu) if os.environ.get("YALNIZ") else (soguk_acilis, canli, kurulu)):
    try:
        f()
    except BaseException:
        say(f.__name__, "HATA\n" + traceback.format_exc())
        subprocess.run("pkill -9 qemu-system", shell=True)
