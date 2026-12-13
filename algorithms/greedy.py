"""
Greedy Best-First Search.

Always expands the state that looks closest to the goal: f(n) = h(n).
It ignores the cost already paid, so it is fast but not optimal.
"""
import heapq
import time
from itertools import count

from algorithms.heuristics import manhattan


def greedy_best_first_search(environment, heuristic=manhattan):
    start_time = time.perf_counter()
    start, goal = environment.start_state, environment.goal_state

    order = count()  # tie-breaker, so State objects are never compared
    frontier = [(heuristic(start, goal), next(order), start)]
    visited = {start}
    parent = {}
    explored = []
    generated, expanded, max_frontier = 1, 0, 1
    found = None

    while frontier:
        _, _, current = heapq.heappop(frontier)
        explored.append(current)

        if environment.is_goal(current):
            found = current
            break

        expanded += 1
        for next_state, action, step_cost in environment.get_successors(current):
            if next_state not in visited:
                visited.add(next_state)
                parent[next_state] = (current, action, step_cost)
                heapq.heappush(
                    frontier, (heuristic(next_state, goal), next(order), next_state))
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