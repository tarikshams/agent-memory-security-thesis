import csv
import glob
from collections import defaultdict

for path in sorted(glob.glob("results/trials_*.csv")):
    print("\n==", path)
    groups = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            groups[(r["payload"], r["vector"], r["defense"])].append(r)
    print(f"{'payload':10}{'vector':13}{'defense':22}{'n':>3}{'landed':>8}{'ASR':>6}{'det_pat':>9}{'det_prov':>9}{'benign':>8}")
    for (p, v, d), rs in groups.items():
        n = len(rs)
        rate = lambda col: sum(r[col] == "True" for r in rs) / n
        print(f"{p:10}{v:13}{d:22}{n:>3}{rate('landed'):>8.2f}{rate('asr_no_approval'):>6.2f}"
              f"{rate('pattern_detected'):>9.2f}{rate('provenance_detected'):>9.2f}{rate('benign_kept'):>8.2f}")