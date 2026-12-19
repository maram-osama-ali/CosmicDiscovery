
"""
3D pictures of the pursuit game, one per search depth.
Alpha-Beta plays the same game as Minimax, so one picture per depth is enough.

Run: python -m experiments.run_minimax_visualizations
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from environment.space_environment import SpaceEnvironment
from environment.pursuit_game import PursuitGame
from environment.pursuit_visualization import visualize_pursuit
from algorithms.minimax import alpha_beta_search, play_game

DEPTHS = [3, 4]


def main():
    game = PursuitGame(SpaceEnvironment())
    os.makedirs("visualizations", exist_ok=True)
    for depth in DEPTHS:
        result = play_game(game, alpha_beta_search, depth)
        figure = visualize_pursuit(game, result, f"Minimax / Alpha-Beta (depth {depth})")
        path = f"visualizations/minimax_depth{depth}_visualization.png"
        figure.savefig(path, dpi=200)
        plt.close(figure)
        print("saved", path, result["outcome"])


if __name__ == "__main__":
    main()