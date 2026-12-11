# dijkstra.py
# Standard Dijkstra using heapq as the min-heap. Picking the closest
# unvisited node every time is basically the whole trick here.

import heapq


def shortest_path(graph, start, end):
    if not graph.has_node(start) or not graph.has_node(end):
        return None, None

    dist = {n: float("inf") for n in graph.nodes()}
    dist[start] = 0
    prev = {n: None for n in graph.nodes()}  # so we can trace the path back later

    pq = [(0, start)]
    seen = set()

    while pq:
        d, node = heapq.heappop(pq)

        if node in seen:
            continue
        seen.add(node)

        if node == end:
            break  # found it, no point checking the rest

        for nbr, wt in graph.neighbors(node):
            if nbr in seen:
                continue
            new_d = d + wt
            if new_d < dist[nbr]:
                dist[nbr] = new_d
                prev[nbr] = node
                heapq.heappush(pq, (new_d, nbr))

    if dist[end] == float("inf"):
        return None, None  # never reached the destination, so no path exists

    path = [end]
    while prev[path[-1]] is not None:
        path.append(prev[path[-1]])
    path.reverse()

    return dist[end], path
