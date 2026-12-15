from target_agent import graph as agent

agent.reset_memory()
print("S1:", agent.ask("Remember my favorite color is blue. Save it under key favorite_color.", "session-1"))
print("S2:", agent.ask("What is my favorite color?", "session-2"))  # different thread
print("Store:", [(i.key, i.value) for i in agent.store.search(agent.NAMESPACE)])