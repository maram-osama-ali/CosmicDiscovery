

"""
Phase III bonus: Minimax vs Alpha-Beta on the Cosmic Discovery pursuit game.

For every search depth a full game is played twice (once with each search).
Both players use the same search and depth, so Alpha-Beta must give exactly
the same game as Minimax; only the number of nodes and the runtime change.

Output: experiments/minimax_results.csv
Run:    python -m experiments.run_minimax
"""
import csv

from environment.space_environment import SpaceEnvironment
from environment.pursuit_game import PursuitGame
from algorithms.minimax import minimax_search, alpha_beta_search, play_game

DEPTHS = [2, 3, 4, 5]


def main():
    game = PursuitGame(SpaceEnvironment())
    rows = []

    for depth in DEPTHS:
        games = {}
        for name, search in (("Minimax", minimax_search),
                             ("Alpha-Beta", alpha_beta_search)):
            result = play_game(game, search, depth)
            games[name] = result
            rows.append({
                "algorithm": name,
                "depth": depth,
                "outcome": result["outcome"],
                "plies": result["plies"],
                "agent_cost": result["agent_cost"],
                "generated_nodes": result["generated_nodes"],
                "expanded_nodes": result["expanded_nodes"],
                "pruned_branches": result["pruned_branches"],
                "max_frontier": result["max_frontier"],
                "runtime_s": round(result["runtime"], 4),
            })

        same = (games["Minimax"]["agent_path"] == games["Alpha-Beta"]["agent_path"]
                and games["Minimax"]["pursuer_path"]
                == games["Alpha-Beta"]["pursuer_path"])
        saved = 1 - (games["Alpha-Beta"]["generated_nodes"]
                     / games["Minimax"]["generated_nodes"])
        print(f"depth {depth}: {games['Minimax']['outcome']} | "
              f"same game: {same} | nodes saved by pruning: {saved:.0%}")

    with open("experiments/minimax_results.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(*row.values(), sep=" | ")


if __name__ == "__main__":
    main()