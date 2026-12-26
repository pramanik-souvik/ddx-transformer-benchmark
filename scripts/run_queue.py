"""Runs the encoder grid one job at a time; finished jobs are skipped, so it can be stopped and restarted safely."""
import subprocess, sys, datetime, time
from common import RES
old, new = ["bert","distilbert","roberta","bdsbert"], ["modernbert","bcmodernbert","deberta"]
J = []
for s in (17, 987, 1153):
    J += [(m,c,s) for m in old+new for c in ("base","spmtd")] + [("bert","soft",s)] + [(m,c,s) for m in old for c in ("sp","mtd")]
CORE = len(J)
for s in (2024, 4242): J += [(m,c,s) for m in old+new[:2] for c in ("base","spmtd")]   # five seeds for the main comparison
J += [("deberta",c,s) for s in (2024, 4242) for c in ("base","spmtd")]   # slowest last, so they can be cut if time runs short
SKIP = RES/"skip.txt"   # run names listed here (one per line) are skipped; read before every run
if __name__ == "__main__":
    fails = 0
    for m,c,s in J:
        n = f"{m}_{c}_{s}"
        if (RES/"encoders"/f"{n}.json").exists(): continue
        if SKIP.exists() and n in SKIP.read_text().split(): print("skipped", n, flush=True); continue
        (RES/"logs").mkdir(exist_ok=True); print(datetime.datetime.now().strftime("%d %b %H:%M"), n, flush=True)
        go = lambda: subprocess.run([sys.executable, "-W", "ignore", "train.py", m, c, str(s)], stdout=open(RES/"logs"/f"{n}.log","a"), stderr=subprocess.STDOUT)
        r = go()
        if r.returncode: print("retrying", n, r.returncode, flush=True); time.sleep(120); r = go()   # e.g. a moment of low memory
        fails = fails + 1 if r.returncode else 0
        if r.returncode: print("FAILED", n, flush=True)
        if fails >= 3: sys.exit("stopped after 3 failures in a row")
        if (m,c,s) == J[CORE-1]: print("CORE DONE", flush=True)
    print("QUEUE DONE")
