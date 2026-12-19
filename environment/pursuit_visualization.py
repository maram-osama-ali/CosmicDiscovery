
import matplotlib.pyplot as plt


def visualize_pursuit(game, result, title):
    """3D picture of one finished pursuit game (same style as visualize_search)."""
    environment = game.environment
    fig = plt.figure(figsize=(12, 9))
    ax = fig.add_subplot(111, projection="3d")

    if environment.obstacles:
        cells = list(environment.obstacles)
        ax.scatter([s.x for s in cells], [s.y for s in cells],
                   [s.z for s in cells], color="gray", marker="s",
                   label="Obstacles", alpha=0.3, s=15)

    if environment.nebula_cells:
        cells = list(environment.nebula_cells)
        ax.scatter([s.x for s in cells], [s.y for s in cells],
                   [s.z for s in cells], color="purple", marker="o",
                   label="Nebula", alpha=0.35, s=15)

    for path, color, label in ((result["agent_path"], "red", "Spacecraft (MAX)"),
                               (result["pursuer_path"], "blue", "Pursuer (MIN)")):
        ax.plot([s.x for s in path], [s.y for s in path], [s.z for s in path],
                color=color, linewidth=2.2, marker="o", markersize=3,
                label=label)
        end = path[-1]
        ax.scatter(end.x, end.y, end.z, color=color, marker="X", s=140)

    start, pursuer, goal = (environment.start_state, game.pursuer_start,
                            environment.goal_state)
    ax.scatter(start.x, start.y, start.z, color="green", marker="^", s=120,
               label="Start")
    ax.scatter(pursuer.x, pursuer.y, pursuer.z, color="black", marker="v",
               s=120, label="Pursuer start")
    ax.scatter(goal.x, goal.y, goal.z, color="gold", marker="*", s=180,
               label="Goal")

    ax.set_title(f"{title} - {result['outcome']} ({result['plies']} plies)")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    ax.set_xlim(0, environment.width - 1)
    ax.set_ylim(0, environment.height - 1)
    ax.set_zlim(0, environment.depth - 1)
    ax.legend()
    plt.tight_layout()
    return fig