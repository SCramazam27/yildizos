"""QEMU'yu monitor + QMP + seri kabuk ile surer."""
import json, os, re, socket, subprocess, time

class VM:
    def __init__(self, args, ram=4096, kvm=True, smp=2):
        for p in ("/tmp/mon", "/tmp/ser", "/tmp/qmp"):
            if os.path.exists(p):
                os.unlink(p)
        self.q = subprocess.Popen(["qemu-system-x86_64", *(["-enable-kvm", "-cpu", "host"] if kvm else ["-accel", "tcg", "-cpu", "qemu64"]), "-m", str(ram), "-smp", str(smp),
            "-vga", "std", "-display", "none", "-usb", "-device", "usb-tablet",
            "-monitor", "unix:/tmp/mon,server,nowait", "-serial", "unix:/tmp/ser,server,nowait",
            "-qmp", "unix:/tmp/qmp,server,nowait", *args])
        time.sleep(1)
        self.mon, self.ser, self.qmp = (self._conn(p) for p in ("/tmp/mon", "/tmp/ser", "/tmp/qmp"))
        self.qmpf = self.qmp.makefile("rw")
        self.qmpf.readline()
        self._qmp("qmp_capabilities")

    def _conn(self, path):
        for _ in range(100):
            if self.q.poll() is not None:
                raise SystemExit("QEMU kapandi: %s" % self.q.returncode)
            try:
                s = socket.socket(socket.AF_UNIX)
                s.connect(path)
                return s
            except OSError:
                time.sleep(0.2)
        raise SystemExit("QEMU soketi yok: " + path)

    def _qmp(self, cmd, **a):
        self.qmpf.write(json.dumps({"execute": cmd, "arguments": a}) + "\n")
        self.qmpf.flush()
        while True:
            r = json.loads(self.qmpf.readline())
            if "return" in r or "error" in r:
                return r

    def drain(self):
        for s in (self.mon, self.ser):
            s.setblocking(False)
            try:
                while s.recv(65536):
                    pass
            except BlockingIOError:
                pass
            s.setblocking(True)

    def hmp(self, c):
        self.drain()
        self.mon.sendall((c + "\n").encode())
        time.sleep(0.15)

    def shot(self, name):
        self.hmp(f"screendump out/{name}.ppm")
        time.sleep(1.5)

    def type(self, text):
        keys = {"-": "equal", ".": "slash", " ": "spc", "i": "apostrophe"}  # Turkce Q
        for c in text:
            self.hmp("sendkey " + ("shift-" + c.lower() if c.isupper() else keys.get(c, c)))

    def key(self, k):
        self.hmp("sendkey " + k)

    def move(self, x, y, w=1280, h=800):
        ev = [{"type": "abs", "data": {"axis": "x", "value": int(x * 32767 / w)}},
              {"type": "abs", "data": {"axis": "y", "value": int(y * 32767 / h)}}]
        self._qmp("input-send-event", events=ev)

    def idle(self, sec):
        """Bekler; ekran kilitlenmesin diye fareyi oynatir."""
        end, i = time.time() + sec, 0
        while time.time() < end:
            i += 1
            self.move(1200 + (i % 2) * 20, 300)
            time.sleep(min(20, max(0, end - time.time())))

    def words(self):
        """Ekrandaki yazilari konumlariyla okur (OCR)."""
        self.shot("_ocr")
        subprocess.run("convert out/_ocr.ppm -resize 200% -colorspace Gray /tmp/ocr.png", shell=True, check=True)
        tsv = subprocess.run(["tesseract", "/tmp/ocr.png", "stdout", "-l", "tur", "--psm", "11", "tsv"],
                             capture_output=True, text=True).stdout
        out = []
        for line in tsv.splitlines()[1:]:
            f = line.split("\t")
            if len(f) == 12 and f[11].strip():
                out.append((f[11].strip(), (int(f[6]) + int(f[8]) // 2) // 2, (int(f[7]) + int(f[9]) // 2) // 2))
        return out

    def press(self, pattern, timeout=60, lowest=True):
        """Yazisi desene uyan dugmeye tiklar; en alttakini secer."""
        end = time.time() + timeout
        while time.time() < end:
            hits = [w for w in self.words() if re.search(pattern, w[0])]
            if hits:
                w = max(hits, key=lambda w: w[2]) if lowest else hits[0]
                self.click(w[1], w[2])
                time.sleep(0.5)
                self.move(1240, 300)  # imlec dugmenin yazisini kapatmasin
                return True
            time.sleep(4)
        return False

    def click(self, x, y):
        self.move(x, y)
        time.sleep(0.3)
        for down in (True, False):
            self._qmp("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": "left"}}])
            time.sleep(0.15)

    def sh(self, cmd, timeout=120):
        """Seri porttaki root kabugunda komut calistirir."""
        self.drain()
        self.ser.sendall((cmd + "; echo __S''ON__\n").encode())
        buf, end = b"", time.time() + timeout
        self.ser.settimeout(2)
        while b"__SON__" not in buf and time.time() < end:
            try:
                buf += self.ser.recv(65536)
            except socket.timeout:
                pass
        self.ser.settimeout(None)
        out = buf.decode(errors="replace").split("__SON__")[0].replace("\r", "")
        return out

    def wait_shell(self, timeout=240):
        end = time.time() + timeout
        while time.time() < end:
            if "__SON__" not in self.sh("true", 1) and "hazir" in self.sh("echo haz''ir", 5):
                self.sh("stty -echo; export PAGER=cat SYSTEMD_PAGER=cat SYSTEMD_COLORS=0; dmesg -n 1", 10)
                return True
            time.sleep(3)
        return False

    def quit(self):
        try:
            self.hmp("quit")
            self.q.wait(timeout=60)
        except Exception:
            self.q.kill()

def live_args(iso, extra=""):
    """ISO'daki cekirdegi dogrudan acar; boylece seri root kabugu eklenebilir."""
    subprocess.run("rm -rf /tmp/live && mkdir -p /tmp/live && xorriso -osirrox on -indev '%s' -extract /live /tmp/live "
                   "-extract /isolinux /tmp/live/isolinux && chmod -R u+w /tmp/live" % iso, shell=True, check=True)
    cfg = open("/tmp/live/isolinux/live.cfg").read()
    append = next(l.split("append", 1)[1].strip() for l in cfg.splitlines() if l.strip().startswith("append"))
    kern = sorted(f for f in os.listdir("/tmp/live") if f.startswith("vmlinuz"))[0]
    rd = sorted(f for f in os.listdir("/tmp/live") if f.startswith("initrd"))[0]
    append = " ".join(a for a in append.split() if not a.startswith("initrd="))
    return ["-kernel", "/tmp/live/" + kern, "-initrd", "/tmp/live/" + rd,
            "-append", append + " systemd.debug_shell=ttyS0 " + extra, "-cdrom", iso]

MEASURE = [
    "uname -r", "systemd-analyze", "systemd-analyze blame | head -20", "systemd-analyze critical-chain",
    "free -m", "ps -eo rss,comm,args --sort=-rss | head -30 | cut -c1-150",
    "systemctl list-units --type=service --state=running --no-legend | cut -c1-90",
    "systemctl --failed --no-legend",
]
