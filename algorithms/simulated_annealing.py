"""
Simulated Annealing with geometric cooling: T = T0 * alpha^k.

A worse neighbor is accepted with probability exp(-delta / T), which lets
the search leave local minima while the temperature is high.
"""
import math
import random
import time

from algorithms.path_operators import (
    local_result, neighbor, path_cost, random_solution)

INITIAL_TEMPERATURE = 10.0
COOLING_RATE = 0.9995
MIN_TEMPERATURE = 0.05


def simulated_annealing(environment, seed=0,
                        initial_temperature=INITIAL_TEMPERATURE,
                        cooling_rate=COOLING_RATE,
                        min_temperature=MIN_TEMPERATURE):
    start_time = time.perf_counter()
    rng = random.Random(seed)

    current = random_solution(environment, rng)
    current_cost = path_cost(environment, current)
    best, best_cost = current, current_cost
    history = [best_cost]
    temperature = initial_temperature

    while temperature > min_temperature:
        candidate = neighbor(environment, current, rng)
        cost = path_cost(environment, candidate)
        delta = cost - current_cost

        if delta <= 0 or rng.random() < math.exp(-delta / temperature):
            current, current_cost = candidate, cost
            if cost < best_cost:
                best, best_cost = candidate, cost

        history.append(best_cost)
        temperature *= cooling_rate

    iterations = len(history) - 1
    return local_result(
        environment, best, history, iterations + 1, iterations,
        3, time.perf_counter() - start_time)