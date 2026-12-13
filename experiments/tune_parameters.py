
"""
Parameter study for the local search methods.

One parameter is changed at a time. Seeds 100-104 are used so that tuning
does not use the same seeds (0-9) as the final evaluation.

Run: python -m experiments.tune_parameters
"""
import csv
import statistics

from environment.space_environment import SpaceEnvironment
from algorithms.hill_climbing import hill_climbing
from algorithms.simulated_annealing import simulated_annealing
from algorithms.genetic_algorithm import genetic_algorithm

TUNING_SEEDS = range(100, 105)

STUDY = [
    (hill_climbing, "neighbors", [10, 30, 100, 200]),
    (simulated_annealing, "initial_temperature", [1.0, 10.0, 50.0]),
    (simulated_annealing, "cooling_rate", [0.99, 0.995, 0.999, 0.9995]),
    (genetic_algorithm, "population_size", [20, 60, 120]),
    (genetic_algorithm, "mutation_rate", [0.1, 0.5, 0.9]),
    (genetic_algorithm, "generations", [50, 150, 300]),
]


def main():
    environment = SpaceEnvironment()
    rows = []
    for algorithm, parameter, values in STUDY:
        for value in values:
            runs = [algorithm(environment, seed=s, **{parameter: value})
                    for s in TUNING_SEEDS]
            rows.append({
                "algorithm": algorithm.__name__,
                "parameter": parameter,
                "value": value,
                "mean_cost": round(statistics.mean(r["path_cost"] for r in runs), 2),
                "mean_runtime": round(statistics.mean(r["runtime"] for r in runs), 3),
            })
            print(rows[-1])

    with open("experiments/parameter_study.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()