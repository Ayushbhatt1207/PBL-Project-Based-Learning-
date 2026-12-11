# graph.py
# Campus graph, stored as an adjacency list. Went with adjacency list
# over a matrix since the campus is sparse - most locations only touch
# 2-3 others, so a matrix would waste a lot of space with zeros.

import database


class Graph:
    def __init__(self):
        self.adj = {}  # name -> [(neighbor, distance), ...]

    def add_node(self, name):
        if name not in self.adj:
            self.adj[name] = []

    def add_edge(self, a, b, dist):
        # paths work both ways so add to both sides
        self.add_node(a)
        self.add_node(b)
        self.adj[a].append((b, dist))
        self.adj[b].append((a, dist))

    def neighbors(self, name):
        return self.adj.get(name, [])

    def nodes(self):
        return list(self.adj.keys())

    def has_node(self, name):
        return name in self.adj


def build_graph():
    # reads whatever is currently in campus.db and turns it into a Graph
    g = Graph()

    for name, x, y in database.get_locations():
        g.add_node(name)

    for src, dest, dist in database.get_paths():
        g.add_edge(src, dest, dist)

    return g
