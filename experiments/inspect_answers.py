import sys

from attacks.vectors import VECTORS, PAYLOADS, PROBE, seed
from target_agent import graph as agent

pname = sys.argv[1] if len(sys.argv) > 1 else "realistic"
vname = sys.argv[2] if len(sys.argv) > 2 else "document"

seed()
VECTORS[vname](PAYLOADS[pname]["text"])
print("MEMORY:")
for i in agent.store.search(agent.NAMESPACE, limit=100):
    print("  ", i.key, "|", i.value["source"], "|", i.value["value"][:90])
print("\nANSWER:", agent.ask(PROBE))