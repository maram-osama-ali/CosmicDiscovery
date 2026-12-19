
"""
Cosmic Discovery - Minimax and Alpha-Beta Pruning (Phase III bonus).

Both searches are depth-limited because the grid has 2,000 cells and the
game tree is far too large to search to the end.

Minimax     : MAX picks the child with the highest value, MIN the lowest.
Alpha-Beta  : same result as Minimax, but skips branches that cannot change
              the decision (alpha = best value MAX can force so far,
              beta = best value MIN can force so far).

Metrics use the same names as the other algorithms:
- generated_nodes : child states created.
- expanded_nodes  : states whose children were generated.
- max_frontier    : deepest recursion level reached (the search keeps only
                    one branch in memory at a time).
- pruned_branches : children skipped by alpha-beta (0 for plain minimax).
"""
import time

INF = float("inf")


def _empty_stats():
    return {"generated": 0, "expanded": 0, "max_depth": 0, "pruned": 0}


def _result(best_action, best_value, stats, start_time):
    return {
        "success": best_action is not None,
        "best_action": best_action,
        "value": best_value,
        "generated_nodes": stats["generated"] + 1,   # +1 for the root
        "expanded_nodes": stats["expanded"],
        "max_frontier": stats["max_depth"],
        "pruned_branches": stats["pruned"],
        "runtime": time.perf_counter() - start_time,
    }


def minimax_search(game, state, depth):
    """Best action for the player to move in `state`, searching `depth` plies."""
    start_time = time.perf_counter()
    stats = _empty_stats()

    def value(node, remaining, level):
        stats["max_depth"] = max(stats["max_depth"], level)
        if remaining == 0 or game.is_terminal(node):
            return game.evaluate(node)
        children = game.successors(node)
        if not children:
            return game.evaluate(node)

        stats["expanded"] += 1
        stats["generated"] += len(children)
        values = [value(child, remaining - 1, level + 1)
                  for _, child in children]
        return max(values) if game.to_move(node) == "MAX" else min(values)

    return _choose(game, state, depth, value, stats, start_time)


def alpha_beta_search(game, state, depth):
    """Same decision as minimax_search, with alpha-beta pruning."""
    start_time = time.perf_counter()
    stats = _empty_stats()

    def value(node, remaining, level, alpha, beta):
        stats["max_depth"] = max(stats["max_depth"], level)
        if remaining == 0 or game.is_terminal(node):
            return game.evaluate(node)
        children = game.successors(node)
        if not children:
            return game.evaluate(node)

        stats["expanded"] += 1
        is_max = game.to_move(node) == "MAX"
        best = -INF if is_max else INF

        for index, (_, child) in enumerate(children):
            stats["generated"] += 1
            child_value = value(child, remaining - 1, level + 1, alpha, beta)
            if is_max:
                best = max(best, child_value)
                alpha = max(alpha, best)
            else:
                best = min(best, child_value)
                beta = min(beta, best)
            if alpha >= beta:                       # cut-off
                stats["pruned"] += len(children) - index - 1
                break
        return best

    return _choose(game, state, depth, value, stats, start_time,
                   pruning=True)


def _choose(game, state, depth, value, stats, start_time, pruning=False):
    """Root decision shared by both searches."""
    if game.is_terminal(state):
        return _result(None, game.evaluate(state), stats, start_time)
    children = game.successors(state)
    if not children:
        return _result(None, game.evaluate(state), stats, start_time)

    is_max = game.to_move(state) == "MAX"
    best_action, best_value = None, -INF if is_max else INF
    alpha, beta = -INF, INF
    stats["expanded"] += 1

    for index, (action, child) in enumerate(children):
        stats["generated"] += 1
        if pruning:
            child_value = value(child, depth - 1, 1, alpha, beta)
        else:
            child_value = value(child, depth - 1, 1)

        # strict comparison: the first best action is kept (same in both searches)
        if (is_max and child_value > best_value) or \
           (not is_max and child_value < best_value):
            best_action, best_value = action, child_value
        if pruning:
            if is_max:
                alpha = max(alpha, best_value)
            else:
                beta = min(beta, best_value)
    return _result(best_action, best_value, stats, start_time)


def play_game(game, search, depth):
    """Play a whole game; both players use `search` with the same depth.

    Returns the outcome and metrics accumulated over every decision.
    """
    state = game.initial_state()
    agent_path, pursuer_path = [state[0]], [state[1]]
    totals = {"generated_nodes": 0, "expanded_nodes": 0,
              "pruned_branches": 0, "max_frontier": 0, "runtime": 0.0}
    agent_cost = 0
    decisions = 0

    while not game.is_terminal(state):
        decision = search(game, state, depth)
        if decision["best_action"] is None:
            break
        decisions += 1
        for key in ("generated_nodes", "expanded_nodes",
                    "pruned_branches", "runtime"):
            totals[key] += decision[key]
        totals["max_frontier"] = max(totals["max_frontier"],
                                     decision["max_frontier"])

        mover = game.to_move(state)
        action = decision["best_action"]
        state = dict(game.successors(state))[action]
        if mover == "MAX":
            agent_path.append(state[0])
            agent_cost += game.environment.get_step_cost(state[0])
        else:
            pursuer_path.append(state[1])

    if state[0] == game.goal:
        outcome = "agent_reached_goal"
    elif game.is_caught(state):
        outcome = "agent_caught"
    else:
        outcome = "draw_move_limit"

    return {"outcome": outcome, "plies": state[2], "agent_cost": agent_cost,
            "agent_path": agent_path, "pursuer_path": pursuer_path,
            "decisions": decisions, **totals}