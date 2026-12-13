
import heapq

import pytest

from config.environment_config import RANDOM_SEED
from environment.space_environment import SpaceEnvironment
from algorithms.heuristics import HEURISTICS

environment = SpaceEnvironment(seed=RANDOM_SEED)


def free_states():
    """All cells reachable from the start."""
    seen, stack = {environment.start_state}, [environment.start_state]
    while stack:
        for state, _, _ in environment.get_successors(stack.pop()):
            if state not in seen:
                seen.add(state)
                stack.append(state)
    return seen


def true_costs_to_goal():
    """Dijkstra backwards from the goal (entering a cell costs its step cost)."""
    goal = environment.goal_state
    cost, queue, order = {goal: 0}, [(0, 0, goal)], 1
    while queue:
        current_cost, _, current = heapq.heappop(queue)
        if current_cost > cost[current]:
            continue
        step = environment.get_step_cost(current)
        for previous, _, _ in environment.get_successors(current):
            if current_cost + step < cost.get(previous, float("inf")):
                cost[previous] = current_cost + step
                heapq.heappush(queue, (cost[previous], order, previous))
                order += 1
    return cost


@pytest.mark.parametrize("heuristic", HEURISTICS.values())
def test_heuristic_is_admissible_and_consistent(heuristic):
    goal = environment.goal_state
    real = true_costs_to_goal()
    assert heuristic(goal, goal) == 0
    for state in free_states():
        assert heuristic(state, goal) <= real[state] + 1e-9
        for following, _, step in environment.get_successors(state):
            assert heuristic(state, goal) <= step + heuristic(following, goal) + 1e-9