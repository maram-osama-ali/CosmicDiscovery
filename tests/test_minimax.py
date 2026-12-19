

from environment.space_environment import SpaceEnvironment
from environment.pursuit_game import PursuitGame
from algorithms.minimax import minimax_search, alpha_beta_search, play_game


def make_game():
    return PursuitGame(SpaceEnvironment())


def test_alpha_beta_matches_minimax_and_prunes():
    game = make_game()
    state = game.initial_state()

    for depth in (1, 2, 3, 4):
        plain = minimax_search(game, state, depth)
        pruned = alpha_beta_search(game, state, depth)

        assert plain["best_action"] == pruned["best_action"]
        assert plain["value"] == pruned["value"]
        assert pruned["generated_nodes"] <= plain["generated_nodes"]
        assert plain["pruned_branches"] == 0

    assert pruned["pruned_branches"] > 0


def test_game_is_identical_with_both_searches():
    game = make_game()
    first = play_game(game, minimax_search, 3)
    second = play_game(game, alpha_beta_search, 3)

    assert first["agent_path"] == second["agent_path"]
    assert first["pursuer_path"] == second["pursuer_path"]
    assert first["outcome"] == second["outcome"]


def test_moves_are_legal():
    game = make_game()
    result = play_game(game, alpha_beta_search, 3)
    env = game.environment

    for path in (result["agent_path"], result["pursuer_path"]):
        for current, following in zip(path, path[1:]):
            assert following in [s for s, _, _ in env.get_successors(current)]


def test_takes_the_win_and_avoids_the_catch():
    game = make_game()
    env = game.environment
    goal = env.goal_state

    # Spacecraft one step from the goal, pursuer far away: MAX steps onto the goal.
    neighbour = next(s for s, _, _ in env.get_successors(goal))
    state = (neighbour, game.pursuer_start, 0)
    move = alpha_beta_search(game, state, 2)
    assert dict(game.successors(state))[move["best_action"]][0] == goal
    assert move["value"] > 900

    # Pursuer next to the spacecraft: MAX must not step into it.
    agent = env.start_state
    pursuer = next(s for s, _, _ in env.get_successors(agent))
    state = (agent, pursuer, 0)
    move = alpha_beta_search(game, state, 2)
    assert dict(game.successors(state))[move["best_action"]][0] != pursuer