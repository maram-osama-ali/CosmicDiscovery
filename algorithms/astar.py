"""
A* Search: f(n) = g(n) + h(n).

With a consistent heuristic the first time the goal is removed from the
priority queue, its path is the cheapest one.
"""
import heapq
import time
from itertools import count

from algorithms.heuristics import manhattan


def a_star_search(environment, heuristic=manhattan):
    start_time = time.perf_counter()
    start, goal = environment.start_state, environment.goal_state

    order = count()
    h = heuristic(start, goal)
    # Entry: (f, h, order, g, state). Equal f is broken by the smaller h.
    frontier = [(h, h, next(order), 0, start)]
    best_cost = {start: 0}
    parent = {}
    explored = []
    generated, expanded, max_frontier = 1, 0, 1
    found = None

    while frontier:
        _, _, _, g, current = heapq.heappop(frontier)

        if g != best_cost[current]:  # outdated queue entry
            continue
        explored.append(current)

        if environment.is_goal(current):
            found = current
            break

        expanded += 1
        for next_state, action, step_cost in environment.get_successors(current):
            new_cost = g + step_cost
            if new_cost < best_cost.get(next_state, float("inf")):
                best_cost[next_state] = new_cost
                parent[next_state] = (current, action, step_cost)
                h = heuristic(next_state, goal)
                heapq.heappush(
                    frontier,
                    (new_cost + h, h, next(order), new_cost, next_state))
                generated += 1

        max_frontier = max(max_frontier, len(frontier))

    path, actions, path_cost = [], [], 0

    if found is not None:
        current = found
        path = [current]

        while current != start:
            previous, action, step_cost = parent[current]
            path.append(previous)
            actions.append(action)
            path_cost += step_cost
            current = previous

        path.reverse()
        actions.reverse()

    return {
        "success": found is not None,
        "path": path,
        "actions": actions,
        "path_cost": path_cost if found is not None else None,
        "path_length": len(path) - 1 if found is not None else None,
        "generated_nodes": generated,
        "expanded_nodes": expanded,
        "max_frontier": max_frontier,
        "explored_states": explored,
        "runtime": time.perf_counter() - start_time
    }