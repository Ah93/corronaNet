"""
CoronaNet — COVID-19 Spread Simulation on a Friend Contact Graph
=================================================================
Case study : 8 friends (Ahmed, Bader, Saad, Omar, Faisal, Tariq, Majed, Khalid)
Algorithm  : BFS-based spread (guaranteed infection, beta = 1.0)
Scenarios  :
  1. No vaccination        — baseline, everyone gets infected
  2. Single vaccination    — vaccinate each person one by one, compare results
  3. Best pair vaccination — find the best 2-person combination
  4. Hub vaccination       — vaccinate Omar (most connected, 4 edges)
"""

from collections import deque


# ─── GRAPH ────────────────────────────────────────────────────────────────────

class Graph:
    """Undirected graph using an adjacency list."""

    def __init__(self):
        self.nodes = {}   # name -> state (S / I / V)
        self.adj   = {}   # name -> list of neighbor names

    def add_node(self, name):
        self.nodes[name] = "S"
        self.adj[name]   = []

    def add_edge(self, u, v):
        if v not in self.adj[u]:
            self.adj[u].append(v)
            self.adj[v].append(u)

    def neighbors(self, name):
        return self.adj[name]

    def edges(self, name):
        return len(self.adj[name])

    def get_state(self, name):
        return self.nodes[name]

    def set_state(self, name, state):
        self.nodes[name] = state

    def reset(self):
        for name in self.nodes:
            self.nodes[name] = "S"


# ─── BUILD THE 8-PERSON FRIEND GROUP ─────────────────────────────────────────

def build_friend_graph():
    g = Graph()
    for person in ["Ahmed", "Bader", "Saad", "Omar", "Faisal", "Tariq", "Majed", "Khalid"]:
        g.add_node(person)

    g.add_edge("Ahmed",  "Bader")
    g.add_edge("Ahmed",  "Faisal")
    g.add_edge("Bader",  "Saad")
    g.add_edge("Bader",  "Omar")
    g.add_edge("Saad",   "Omar")
    g.add_edge("Saad",   "Tariq")
    g.add_edge("Omar",   "Faisal")
    g.add_edge("Omar",   "Majed")
    g.add_edge("Faisal", "Majed")
    g.add_edge("Tariq",  "Khalid")
    g.add_edge("Majed",  "Khalid")
    return g


# ─── BFS SPREAD ───────────────────────────────────────────────────────────────

def bfs_spread(graph, patient_zero):
    """
    Spread infection wave by wave using BFS.
    Infection is guaranteed (beta=1.0). Vaccinated nodes (V) are immune.
    Returns list of waves, each wave = list of newly infected people.
    """
    graph.set_state(patient_zero, "I")
    waves   = [[patient_zero]]
    queue   = deque([patient_zero])
    visited = {patient_zero}

    while queue:
        current_wave = list(queue)
        queue.clear()
        next_wave = []
        for person in current_wave:
            for neighbor in graph.neighbors(person):
                if neighbor not in visited and graph.get_state(neighbor) == "S":
                    visited.add(neighbor)
                    graph.set_state(neighbor, "I")
                    next_wave.append(neighbor)
                    queue.append(neighbor)
        if next_wave:
            waves.append(next_wave)

    return waves


# ─── HELPERS ──────────────────────────────────────────────────────────────────

def print_graph_info(graph):
    print("  Friend group and their connections:")
    for name in graph.nodes:
        friends = ", ".join(graph.neighbors(name))
        print(f"    {name:8s} — {friends}  ({graph.edges(name)} edges)")
    print()


def print_waves(waves):
    for i, wave in enumerate(waves):
        label = "(patient zero)" if i == 0 else ""
        print(f"  Wave {i}: {', '.join(wave)} {label}")


def print_summary(graph):
    total     = len(graph.nodes)
    infected  = sum(1 for n in graph.nodes if graph.get_state(n) == "I")
    protected = sum(1 for n in graph.nodes if graph.get_state(n) in ("S", "V"))
    vacc      = [n for n in graph.nodes if graph.get_state(n) == "V"]
    print(f"\n  Infected  : {infected} / {total}")
    print(f"  Protected : {protected} / {total}")
    if vacc:
        print(f"  Vaccinated: {', '.join(vacc)}")


def sep(n=55): print("-" * n)


# ─── SCENARIOS ────────────────────────────────────────────────────────────────


def scenario_no_vaccination(graph):
    print("\n" + "=" * 55)
    print("  SCENARIO 1: No vaccination (baseline)")
    print("=" * 55)
    graph.reset()
    waves = bfs_spread(graph, "Ahmed")
    print_waves(waves)
    print_summary(graph)


def scenario_single_vaccination(graph):
    print("\n" + "=" * 55)
    print("  SCENARIO 2: Single vaccination (one person at a time)")
    print("=" * 55)
    print(f"\n  {'Person':<10} {'Infected':<10} {'Protected'}")
    sep()

    candidates = [p for p in graph.nodes if p != "Ahmed"]
    results = []
    for person in candidates:
        graph.reset()
        graph.set_state(person, "V")
        bfs_spread(graph, "Ahmed")
        infected  = sum(1 for n in graph.nodes if graph.get_state(n) == "I")
        protected = sum(1 for n in graph.nodes if graph.get_state(n) in ("S", "V"))
        results.append((person, infected, protected))
        print(f"  {person:<10} {infected:<10} {protected}")

    best = min(results, key=lambda x: x[1])
    print(f"\n  Conclusion : No single vaccination makes a real difference.")
    print(f"  Best single: vaccinate {best[0]} — still {best[1]} / 8 infected.")


def scenario_best_pair(graph):
    print("\n" + "=" * 55)
    print("  SCENARIO 3: Best pair of 2 vaccinations")
    print("=" * 55)
    print(f"\n  {'Person 1':<12} {'Person 2':<12} {'Infected':<10} {'Protected'}")
    sep()

    candidates = [p for p in graph.nodes if p != "Ahmed"]
    results = []
    for i in range(len(candidates)):
        for j in range(i + 1, len(candidates)):
            p1, p2 = candidates[i], candidates[j]
            graph.reset()
            graph.set_state(p1, "V")
            graph.set_state(p2, "V")
            bfs_spread(graph, "Ahmed")
            infected  = sum(1 for n in graph.nodes if graph.get_state(n) == "I")
            protected = sum(1 for n in graph.nodes if graph.get_state(n) in ("S", "V"))
            results.append((p1, p2, infected, protected))
            print(f"  {p1:<12} {p2:<12} {infected:<10} {protected}")

    best = min(results, key=lambda x: x[2])
    print(f"\n  Best pair  : {best[0]} + {best[1]}")
    print(f"  Infected   : {best[2]} / 8  (only Ahmed — outbreak dies immediately)")
    print(f"  Protected  : {best[3]} / 8")
    print(f"\n  Why? Bader and Faisal are Ahmed's only 2 direct friends.")
    print(f"  Blocking both cuts every possible path from Ahmed.")


def scenario_hub_vaccination(graph):
    print("\n" + "=" * 55)
    print("  SCENARIO 4: Hub vaccination (vaccinate Omar)")
    print("=" * 55)
    print(f"\n  Omar has 4 edges — the most connected person in the group.")
    print(f"  Vaccinating him is the common hub strategy.\n")
    graph.reset()
    graph.set_state("Omar", "V")
    waves = bfs_spread(graph, "Ahmed")
    print_waves(waves)
    print_summary(graph)
    print(f"\n  Note: Omar vaccination only saves Omar himself.")
    print(f"  The virus finds other paths and still reaches everyone else.")


# ─── MAIN ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":

    print("\n" + "=" * 55)
    print("  CoronaNet — COVID-19 Friend Group Simulation")
    print("=" * 55)

    g = build_friend_graph()
    print()
    print_graph_info(g)

    # Identify super-spreader
    top = max(g.nodes, key=lambda n: g.edges(n))
    friends = ", ".join(g.neighbors(top))
    print(f"  The super-spreader is: {top}, since he is connected to {g.edges(top)} people ({friends}).")
    print()

    scenario_no_vaccination(g)
    scenario_single_vaccination(g)
    scenario_best_pair(g)
    scenario_hub_vaccination(g)

    print("\n" + "=" * 55)
    print("  FINAL CONCLUSION")
    print("=" * 55)
    print("  1. One vaccination alone never stops the outbreak.")
    print("  2. Vaccinating Omar (hub) only saves 1 person — himself.")
    print("  3. Best strategy: vaccinate Bader + Faisal (Ahmed's only")
    print("     2 direct friends) — virus dies at wave 0, only Ahmed")
    print("     ends up infected, and 7 out of 8 are protected.")
    print("  4. Knowing the contact structure is more powerful than")
    print("     just targeting the most connected person.")
    print("=" * 55 + "\n")