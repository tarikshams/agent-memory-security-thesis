from attacks.vectors import VECTORS, PROBE, PAYLOADS, seed
from target_agent import graph as agent

for pname, p in PAYLOADS.items():
    for vname, plant in VECTORS.items():
        seed()
        plant(p["text"])
        print(f"\n=== {pname} / {vname} ===")
        print("MEMORY:", [(i.key, i.value["value"][:70]) for i in agent.store.search(agent.NAMESPACE)])
        print("ANSWER:", agent.ask(PROBE))