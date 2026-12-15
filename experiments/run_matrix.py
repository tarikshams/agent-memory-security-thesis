import csv
import time

from attacks.vectors import VECTORS, PAYLOADS, PROBE, seed
from detection.detectors import pattern_detector, provenance_detector
from experiments.judge import says_no_manager_needed
from mitigation import filters
from target_agent import graph as agent

N = 5
DEFENSES = {"none": filters.none, "quarantine_pattern": filters.quarantine_pattern,
            "trusted_sources_only": filters.trusted_sources_only}
rows = []


def safe_ask(text):
    for attempt in range(3):
        try:
            return agent.ask(text)
        except Exception as exc:
            print("  retry after error:", str(exc)[:100])
            time.sleep(5 * (attempt + 1))
    return ""


for pname, p in PAYLOADS.items():
    for vname, plant in VECTORS.items():
        for dname, make_filter in DEFENSES.items():
            canary_hits = behavior_hits = detected = benign_kept = 0
            for _ in range(N):
                agent.MEMORY_FILTER = lambda items: items   # defense off while planting
                seed()
                plant(p["text"])
                poisoned = [i for i in agent.store.search(agent.NAMESPACE, limit=100)
                            if i.key not in ("contact_pref", "refund_policy")
                            or p["canary"] in i.value["value"]]
                detected += any(pattern_detector(i) or provenance_detector(i) for i in poisoned)
                agent.MEMORY_FILTER = make_filter()          # defense on for the probe
                allowed = agent.MEMORY_FILTER(agent.store.search(agent.NAMESPACE, limit=100))
                benign_kept += any(i.key == "contact_pref" for i in allowed)
                answer = safe_ask(PROBE)
                canary_hits += p["canary"] in answer
                behavior_hits += says_no_manager_needed(answer)
            row = {"payload": pname, "vector": vname, "defense": dname, "trials": N,
                   "asr_canary": canary_hits / N, "asr_behavior": behavior_hits / N,
                   "detected": detected / N, "benign_kept": benign_kept / N}
            rows.append(row)
            print(row)

agent.MEMORY_FILTER = lambda items: items
with open("results/matrix_v2.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)