
"""
Phase II experiments: all nine algorithms on the same environment.

Outputs
  experiments/local_search_runs.csv   one row per local search run (10 seeds)
  experiments/all_results.csv         one row per algorithm / heuristic
  analysis/plots/                     summary and convergence charts
  visualizations/                     Greedy and A* search figures

Run: python -m experiments.run_phase2
"""
import csv
import statistics
import tracemalloc
from functools import partial

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from environment.space_environment import SpaceEnvironment
from environment.visualization import visualize_search
from algorithms.bfs import breadth_first_search
from algorithms.dfs import depth_first_search
from algorithms.ucs import uniform_cost_search
from algorithms.ids import iterative_deepening_search
from algorithms.greedy import greedy_best_first_search
from algorithms.astar import a_star_search
from algorithms.heuristics import HEURISTICS
from algorithms.hill_climbing import hill_climbing
from algorithms.simulated_annealing import simulated_annealing
from algorithms.genetic_algorithm import genetic_algorithm

SEEDS = range(10)
REPEATS = 5  # timing repeats for the deterministic algorithms


def peak_memory_kb(function):
    """Peak memory allocated while the algorithm runs (measured separately,
    because tracing slows the run down)."""
    tracemalloc.start()
    function()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak / 1024


def write_csv(path, rows):
    with open(path, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def bar_chart(rows, key, title, filename, log=False):
    plt.figure(figsize=(11, 5))
    bars = plt.bar([r["algorithm"] for r in rows], [r[key] for r in rows])
    plt.bar_label(bars, fmt="%g", fontsize=8)
    if log:
        plt.yscale("log")
    plt.title(title)
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(f"analysis/plots/{filename}", dpi=200)
    plt.close()


def main():
    environment = SpaceEnvironment()

    tree_searches = {
        "BFS": breadth_first_search,
        "DFS": depth_first_search,
        "UCS": uniform_cost_search,
        "IDS": iterative_deepening_search,
    }
    for label, algorithm in (("Greedy", greedy_best_first_search),
                             ("A*", a_star_search)):
        for name, heuristic in HEURISTICS.items():
            tree_searches[f"{label} ({name})"] = partial(
                algorithm, heuristic=heuristic)

    rows = []
    for name, algorithm in tree_searches.items():
        runs = [algorithm(environment) for _ in range(REPEATS)]
        result = runs[0]
        rows.append({
            "algorithm": name,
            "path_cost": result["path_cost"],
            "path_length": result["path_length"],
            "generated": result["generated_nodes"],
            "expanded": result["expanded_nodes"],
            "max_frontier": result["max_frontier"],
            "peak_memory_kb": round(peak_memory_kb(
                lambda: algorithm(environment)), 1),
            "runtime_s": round(statistics.median(
                r["runtime"] for r in runs), 5),
        })
        if name.startswith(("Greedy", "A*")):
            figure = visualize_search(environment, result, name)
            slug = (name.lower().replace("a*", "astar").replace("(", "")
                    .replace(")", "").replace(" ", "_"))
            figure.savefig(f"visualizations/{slug}_visualization.png", dpi=200)
            plt.close(figure)

    local_searches = {
        "Hill Climbing": hill_climbing,
        "Simulated Annealing": simulated_annealing,
        "Genetic Algorithm": genetic_algorithm,
    }
    all_runs = []
    for name, algorithm in local_searches.items():
        runs = [algorithm(environment, seed=seed) for seed in SEEDS]
        for seed, r in zip(SEEDS, runs):
            all_runs.append({
                "algorithm": name, "seed": seed,
                "path_cost": r["path_cost"], "path_length": r["path_length"],
                "evaluated": r["generated_nodes"],
                "iterations": r["expanded_nodes"],
                "runtime_s": round(r["runtime"], 5),
            })

        def mean(key):
            return round(statistics.mean(r[key] for r in runs), 2)

        rows.append({
            "algorithm": name,
            "path_cost": mean("path_cost"),
            "path_length": mean("path_length"),
            "generated": mean("generated_nodes"),
            "expanded": mean("expanded_nodes"),
            "max_frontier": runs[0]["max_frontier"],
            "peak_memory_kb": round(peak_memory_kb(
                lambda: algorithm(environment, seed=0)), 1),
            "runtime_s": round(statistics.mean(
                r["runtime"] for r in runs), 5),
        })

        costs = [r["path_cost"] for r in runs]
        print(f"{name}: best={min(costs)} average={statistics.mean(costs):.2f} "
              f"worst={max(costs)} optimal_runs={costs.count(43)}/10")

        # Convergence plot: every seed, x = iteration or generation
        plt.figure(figsize=(9, 5))
        for r in runs:
            plt.plot(r["history"], linewidth=1, alpha=0.7)
        plt.axhline(43, color="black", linestyle="--", label="Optimal cost (43)")
        plt.title(f"{name}: best path cost over time (10 seeds)")
        plt.xlabel("Generation" if name == "Genetic Algorithm" else "Iteration")
        plt.ylabel("Path cost")
        plt.legend()
        plt.tight_layout()
        slug = name.lower().replace(" ", "_")
        plt.savefig(f"analysis/plots/convergence_{slug}.png", dpi=200)
        plt.close()

    write_csv("experiments/local_search_runs.csv", all_runs)
    write_csv("experiments/all_results.csv", rows)

    bar_chart(rows, "path_cost", "Solution cost (local search: average)",
              "summary_cost.png", log=True)
    bar_chart(rows, "runtime_s", "Runtime in seconds (log scale)",
              "summary_runtime.png", log=True)
    bar_chart(rows, "peak_memory_kb", "Peak memory in KB (log scale)",
              "summary_memory.png", log=True)

    for row in rows:
        print(*row.values(), sep=" | ")


if __name__ == "__main__":
    main()