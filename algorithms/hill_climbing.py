"""
Steepest-ascent Hill Climbing (here: minimising path cost).

Each iteration samples several neighbors and moves to the cheapest one.
It stops as soon as none of them improves, so it can get stuck in a
local minimum.
"""
import random
import time

from algorithms.path_operators import (
    local_result, neighbor, path_cost, random_solution)

NEIGHBORS = 200
MAX_ITERATIONS = 1000


def hill_climbing(environment, seed=0, neighbors=NEIGHBORS,
                  max_iterations=MAX_ITERATIONS):
    start_time = time.perf_counter()
    rng = random.Random(seed)

    current = random_solution(environment, rng)
    current_cost = path_cost(environment, current)
    history, evaluated = [current_cost], 1

    for _ in range(max_iterations):
        candidates = [neighbor(environment, current, rng)
                      for _ in range(neighbors)]
        evaluated += neighbors
        best = min(candidates, key=lambda p: path_cost(environment, p))
        best_cost = path_cost(environment, best)

        if best_cost >= current_cost:
            break
        current, current_cost = best, best_cost
        history.append(current_cost)

    return local_result(
        environment, current, history, evaluated, len(history) - 1,
        neighbors + 1, time.perf_counter() - start_time)