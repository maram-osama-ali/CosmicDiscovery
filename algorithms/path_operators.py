
"""
Solution representation used by the three local search algorithms.

Solution : a list of adjacent free cells from start to goal, with no loops.
Quality  : total path cost (lower is better).
Neighbor : the same path with one segment replaced by a new random segment.
"""
from algorithms.heuristics import manhattan

GOAL_BIAS = 0.7       # chance that a random-walk step moves toward the target
SEGMENT_LENGTH = 12   # largest segment replaced by one neighbor move


def path_cost(environment, path):
    """Sum of the costs of entering every cell after the first one."""
    return sum(environment.get_step_cost(state) for state in path[1:])


def remove_loops(path):
    """If a cell appears twice, cut out everything between the two visits."""
    result, position = [], {}
    for state in path:
        if state in position:
            keep = position[state] + 1
            for removed in result[keep:]:
                del position[removed]
            del result[keep:]
        else:
            position[state] = len(result)
            result.append(state)
    return result


def random_walk(environment, source, target, rng):
    """Random walk from source to target, biased toward the target."""
    path = [source]
    current = source
    while current != target:
        options = [s for s, _, _ in environment.get_successors(current)]
        closer = [s for s in options
                  if manhattan(s, target) < manhattan(current, target)]
        if closer and rng.random() < GOAL_BIAS:
            current = rng.choice(closer)
        else:
            current = rng.choice(options)
        path.append(current)
    return remove_loops(path)


def random_solution(environment, rng):
    return random_walk(
        environment, environment.start_state, environment.goal_state, rng)


def neighbor(environment, path, rng):
    """Re-route one randomly chosen segment of the path."""
    if len(path) < 3:
        return path[:]
    i = rng.randrange(len(path) - 2)
    j = rng.randrange(i + 2, min(len(path), i + SEGMENT_LENGTH + 1))
    segment = random_walk(environment, path[i], path[j], rng)
    return remove_loops(path[:i] + segment + path[j + 1:])


def local_result(environment, best, history, evaluated, iterations,
                 stored, runtime):
    """Result dictionary with the same keys as the tree/graph searches."""
    return {
        "success": True,
        "path": best,
        "path_cost": path_cost(environment, best),
        "path_length": len(best) - 1,
        "generated_nodes": evaluated,   # candidate solutions evaluated
        "expanded_nodes": iterations,   # iterations / generations
        "max_frontier": stored,         # candidate solutions held at once
        "history": history,             # best cost after each iteration
        "runtime": runtime,
    }