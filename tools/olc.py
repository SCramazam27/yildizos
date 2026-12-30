# Mevcut ISO'nun RAM ve acilis olcumu
import glob, time, sys
sys.path.insert(0, "tools")
from vm import VM, live_args, MEASURE
iso = glob.glob("iso/*.iso")[0]
vm = VM(live_args(iso))
ok = vm.wait_shell()
time.sleep(90)
with open("out/olcum.txt", "w") as f:
    f.write(f"shell={ok}\n")
    for c in MEASURE:
        f.write(f"\n$ {c}\n{vm.sh(c)}\n")
vm.shot("olcum")
vm.quit()
