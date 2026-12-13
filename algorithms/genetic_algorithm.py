
"""
Genetic Algorithm on start-to-goal paths.

Representation : a loop-free path (variable length).
Fitness        : path cost (lower is fitter).
Selection      : tournament.
Crossover      : join two parents at a cell that both of them visit.
Mutation       : re-route one segment.
Elitism        : the best paths survive unchanged.
"""
import random
import time

from algorithms.path_operators import (
    local_result, neighbor, path_cost, random_solution, remove_loops)

POPULATION_SIZE = 60
GENERATIONS = 150
TOURNAMENT_SIZE = 3
CROSSOVER_RATE = 0.9
MUTATION_RATE = 0.9
ELITE_SIZE = 2


def crossover(first, second, rng):
    """Head of the first parent + tail of the second, joined at a shared cell."""
    index_in_second = {state: i for i, state in enumerate(second)}
    shared = [i for i, state in enumerate(first[1:-1], start=1)
              if state in index_in_second]
    if not shared:
        return first[:]
    i = rng.choice(shared)
    return remove_loops(first[:i] + second[index_in_second[first[i]]:])


def genetic_algorithm(environment, seed=0, population_size=POPULATION_SIZE,
                      generations=GENERATIONS, mutation_rate=MUTATION_RATE):
    start_time = time.perf_counter()
    rng = random.Random(seed)

    def cost(path):
        return path_cost(environment, path)

    def select(population):
        return min(rng.sample(population, TOURNAMENT_SIZE), key=cost)

    population = [random_solution(environment, rng)
                  for _ in range(population_size)]
    population.sort(key=cost)
    history, evaluated = [cost(population[0])], population_size

    for _ in range(generations):
        children = population[:ELITE_SIZE]
        while len(children) < population_size:
            parent_a, parent_b = select(population), select(population)
            if rng.random() < CROSSOVER_RATE:
                child = crossover(parent_a, parent_b, rng)
            else:
                child = parent_a[:]
            if rng.random() < mutation_rate:
                child = neighbor(environment, child, rng)
            children.append(child)
            evaluated += 1
        population = sorted(children, key=cost)
        history.append(cost(population[0]))

    return local_result(
        environment, population[0], history, evaluated, generations,
        2 * population_size, time.perf_counter() - start_time)