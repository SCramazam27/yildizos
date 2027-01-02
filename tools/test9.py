"""Daha once denenmeyenler: UEFI, Secure Boot, Limbo benzeri zayif makine, panel dugmeleri,
AppImage, Windows programi, tarayici, sifreli kurulum.  Kullanim: test9.py <senaryo>"""
import glob, shutil, subprocess, sys, time, traceback
sys.path.insert(0, "tools")
from vm import VM, live_args

iso = glob.glob("iso/*.iso")[0]
ad = sys.argv[1]
log = open(f"out/{ad}.txt", "w")
def say(*a):
    print(*a, flush=True); print(*a, file=log, flush=True)
def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True).stdout.strip()

def shot(vm, n):
    vm.shot(f"{ad}-{n}")

def yazilar(vm):
    return " ".join(w[0] for w in vm.words())

def masaustu_bekle(vm, sinir, aralik=10):
    """Gercek acilis menusunden masaustune kadar gecen sure (ekrani okuyarak)."""
    t0, n = time.time(), 0
    while time.time() - t0 < sinir:
        time.sleep(aralik); n += 1
        if n % 3 == 1:
            shot(vm, "acilis-%04d" % (time.time() - t0))
        y = yazilar(vm)
        if "Çöp" in y or "Cop" in y:
            say("masaustu goruldu, sn:", int(time.time() - t0)); shot(vm, "masaustu"); return True
    say("masaustu GORULMEDI, sn:", sinir); shot(vm, "son"); say("ekrandaki yazi:", yazilar(vm)[:400]); return False

def efi(guvenli=False):
    k = "/usr/share/OVMF/"
    code = k + ("OVMF_CODE_4M.secboot.fd" if guvenli else "OVMF_CODE_4M.fd")
    shutil.copy(k + ("OVMF_VARS_4M.ms.fd" if guvenli else "OVMF_VARS_4M.fd"), "/tmp/vars.fd")
    a = ["-machine", "q35" + (",smm=on" if guvenli else ""),
         "-drive", f"if=pflash,format=raw,unit=0,readonly=on,file={code}",
         "-drive", "if=pflash,format=raw,unit=1,file=/tmp/vars.fd"]
    return a + (["-global", "driver=cfi.pflash01,property=secure,value=on"] if guvenli else [])

def kullanici(vm, c, sure=60):
    return vm.sh("su - ramos -c 'export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/1000 "
                 "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus; %s'" % c, sure)

def kur(vm, sifreli=False):
    kullanici(vm, "setsid -f ramos-kur >/dev/null 2>&1"); time.sleep(10)
    vm.type("live"); vm.key("ret"); vm.idle(25)
    ileri = r"^(İleri|Ileri|leri|Sonraki|İler1|Heri)$"
    for i in range(3):
        say("ileri", i + 1, vm.press(ileri)); time.sleep(9)
    say("diski sil", vm.press(r"^(sil|Sil)$", lowest=False)); time.sleep(5)
    if sifreli:
        say("sifrele kutusu", vm.press(r"(şifrele|Şifrele|sifrele)", lowest=False)); time.sleep(2)
        vm.key("tab"); vm.type("gizli12345"); vm.key("tab"); vm.type("gizli12345"); time.sleep(2)
        shot(vm, "sifre-ekrani")
    say("ileri 4", vm.press(ileri)); time.sleep(7)
    vm.type("test"); vm.key("tab"); vm.key("tab"); vm.key("tab"); vm.type("deneme123"); vm.key("tab"); vm.type("deneme123"); time.sleep(2)
    say("ileri 5", vm.press(ileri)); time.sleep(6); shot(vm, "ozet")
    say("kur", vm.press(r"^(Kur|Yükle)$")); time.sleep(5)
    say("onay", vm.press(r"^(Kur|Yükle)$", timeout=10)) if "onay" in yazilar(vm).lower() else None
    t0, bitti = time.time(), False
    while time.time() - t0 < 1500 and not bitti:
        vm.idle(40)
        t = yazilar(vm); bitti = any(x in t for x in ("eniden", "Bitir", "amamlandı", "aşarısız"))
    say("kurulum bitti:", bitti, "sn:", int(time.time() - t0)); shot(vm, "kurulum-sonu")
    say(vm.sh("grep -iE 'error|failed' /root/.cache/calamares/session.log | tail -15 | cut -c1-200"))
    say(vm.sh("lsblk -f /dev/vda; sync")); vm.quit()

def disk():
    sh("qemu-img create -f qcow2 /tmp/disk.qcow2 40G")
    return ["-drive", "file=/tmp/disk.qcow2,if=virtio"]

def uefi(guvenli=False):
    say("== canli, gercek acilis menusunden", "Secure Boot" if guvenli else "UEFI")
    vm = VM(efi(guvenli) + ["-cdrom", iso, "-boot", "d"]); tamam = masaustu_bekle(vm, 240, 8); vm.quit()
    if not tamam:
        return
    say("== kurulum")
    d = disk()
    vm = VM(efi(guvenli) + live_args(iso) + d)
    say("kabuk:", vm.wait_shell()); vm.idle(40)
    say(vm.sh("[ -d /sys/firmware/efi ] && echo EFI acilisi; mokutil --sb-state 2>&1; dmesg | grep -i 'secure boot' | head -3"))
    vars_ = "/tmp/vars.fd"; kur(vm)
    say("== kurulu sistem (diskten, ayni UEFI ayarlari)")
    shutil.copy(vars_, "/tmp/vars.kurulu")
    a = efi(guvenli); shutil.copy("/tmp/vars.kurulu", vars_)
    vm = VM(a + d)
    time.sleep(45); shot(vm, "kurulu-giris"); vm.type("deneme123"); vm.key("ret"); masaustu_bekle(vm, 90, 8); vm.quit()

def secureboot():
    uefi(True)

def limbo():
    for ram in (2048, 1024):
        say(f"== Limbo benzeri: KVM yok (yazilim emulasyonu), qemu64, 1 cekirdek, {ram} MB, std VGA, BIOS, CD")
        vm = VM(["-cdrom", iso, "-boot", "d"], ram=ram, kvm=False, smp=1)
        t0 = time.time(); masaustu_bekle(vm, 1200, 30)
        if ram == 2048:
            vm.key("meta_l"); t = time.time(); time.sleep(20); shot(vm, "baslat-20sn"); time.sleep(40); shot(vm, "baslat-60sn")
        vm.quit()
        for f in glob.glob(f"out/{ad}-*.ppm"):
            shutil.move(f, f.replace(f"{ad}-", f"{ad}-{ram}-"))

def sifreli():
    d = disk()
    vm = VM(live_args(iso) + d); say("kabuk:", vm.wait_shell()); vm.idle(40); kur(vm, True)
    vm = VM(d); time.sleep(25); shot(vm, "parola-sorusu"); vm.type("gizli12345"); vm.key("ret")
    time.sleep(45); shot(vm, "giris"); vm.type("deneme123"); vm.key("ret"); masaustu_bekle(vm, 90, 8); vm.quit()

def ozellik():
    # konuk sisteme dosyalar host'tan (10.0.2.2) verilir
    sunucu = subprocess.Popen([sys.executable, "-m", "http.server", "8000", "-d", "web"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    vm = VM(live_args(iso) + ["-audiodev", "none,id=s", "-device", "intel-hda", "-device", "hda-duplex,audiodev=s"])
    say("kabuk:", vm.wait_shell()); vm.idle(60)

    say("\n== Hizli Ayarlar dugmeleri (fareyle)")
    vm.sh("modprobe mac80211_hwsim radios=1; sleep 5")
    durum = {"Koyu": "su - ramos -c \"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus xfconf-query -c xsettings -p /Net/ThemeName\"",
             "Gece": "ls /home/ramos/.cache/ramos-gece-isigi 2>&1; xrandr --version >/dev/null 2>&1; echo",
             "Sessiz": "su - ramos -c 'XDG_RUNTIME_DIR=/run/user/1000 pactl get-sink-mute @DEFAULT_SINK@'",
             "Rahatsız": "su - ramos -c \"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus xfconf-query -c xfce4-notifyd -p /do-not-disturb\"",
             "Wi-Fi": "nmcli radio wifi"}
    for etiket, komut in durum.items():
        for kez in (1, 2):   # ac ve geri kapat
            once = vm.sh(komut).strip()
            kullanici(vm, "ramos-ac hizli"); time.sleep(5)
            tik = vm.press(r"^(%s|%s)" % (etiket, etiket.replace("ı", "i")), timeout=25, lowest=False)
            time.sleep(6); shot(vm, f"dugme-{etiket}-{kez}")
            say(etiket, kez, "tiklandi:", tik, "| once:", once.replace("\n", " "), "| sonra:", vm.sh(komut).strip().replace("\n", " "))
            vm.key("esc"); time.sleep(2)

    say("\n== Windows programlari (Wine)")
    vm.sh("cd /home/ramos && for f in deneme64.exe deneme32.exe Deneme.AppImage; do wget -q http://10.0.2.2:8000/$f; done; chown ramos: *.exe *.AppImage")
    for bit in ("64", "32"):
        kullanici(vm, f"setsid -f wine /home/ramos/deneme{bit}.exe >/home/ramos/wine{bit}.log 2>&1")
        t0 = time.time()
        while time.time() - t0 < 180:
            vm.idle(10)
            if "calisti" in yazilar(vm): break
        say(bit, "bit .exe penceresi goruldu:", "calisti" in yazilar(vm), "sn:", int(time.time() - t0)); shot(vm, f"wine{bit}")
        vm.sh("pkill -f deneme; wineserver -k; su - ramos -c 'wineserver -k'; sleep 3")

    say("\n== AppImage (dosyaya cift tiklama esdegeri: xdg-open)")
    kullanici(vm, "setsid -f xdg-open /home/ramos/Deneme.AppImage >/home/ramos/ai.log 2>&1"); time.sleep(10); shot(vm, "appimage-onay")
    say("onay dugmesi:", vm.press(r"^(Çalıştır|Evet|Tamam)", timeout=30)); time.sleep(10); shot(vm, "appimage-sonra")
    say(vm.sh("ls -l /home/ramos/appimage-calisti; cat /home/ramos/appimage-calisti /home/ramos/ai.log 2>&1 | head"))

    say("\n== Tarayici")
    kullanici(vm, "setsid -f firefox-esr https://tr.wikipedia.org >/dev/null 2>&1"); vm.idle(60); shot(vm, "firefox")
    say("sayfa yazisi goruldu:", any(x in yazilar(vm) for x in ("Vikipedi", "ansiklopedi", "Wikipedia")))
    vm.sh("pkill -f firefox")

    say("\n== Magaza: kur, Ac, Kaldir")
    kullanici(vm, "setsid -f ramos-magaza >/dev/null 2>&1"); time.sleep(40)
    vm.press(r"^ara$", lowest=False); time.sleep(1); vm.type("Hesap"); time.sleep(3)
    say("Kur:", vm.press(r"^Kur$")); vm.idle(200); shot(vm, "magaza-kuruldu")
    say("Ac:", vm.press(r"^(Aç|Ac)$", timeout=30)); vm.idle(25); shot(vm, "magaza-acildi")
    say("calisan:", vm.sh("pgrep -af gnome-calculator | head -3"))
    vm.sh("pkill -f gnome-calculator"); time.sleep(2)
    say("Kaldir:", vm.press(r"^(Kaldır|Kaldir)$", timeout=30)); vm.idle(30); shot(vm, "magaza-kaldirildi")
    say("kalanlar:", kullanici(vm, "flatpak list --app --columns=application"))

    say("\n== Bluetooth / parlaklik (donanim yoksa yalnizca servis)")
    say(vm.sh("systemctl is-active bluetooth; bluetoothctl list; ls /sys/class/backlight | wc -l"))
    say(vm.sh("systemctl --failed --no-legend; free -m"))
    vm.quit(); sunucu.kill()

say("QEMU:", sh("qemu-system-x86_64 --version | head -1"))
say("Host:", sh("lscpu | grep -E 'Model name|^CPU\\(s\\)'; free -g | head -2; grep PRETTY /etc/os-release"))
try:
    globals()[ad]()
except BaseException:
    say("HATA\n" + traceback.format_exc())
finally:
    subprocess.run("pkill -9 qemu-system", shell=True)
