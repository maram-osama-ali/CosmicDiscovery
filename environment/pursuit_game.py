
"""
Cosmic Discovery - Pursuit Game (adversarial version of the problem).

Two players take turns on the same 3D grid:
- MAX : the spacecraft. It wants to reach the goal.
- MIN : a hostile pursuer drone. It wants to catch the spacecraft.

Asteroids block both players. Nebula cells keep their movement cost, which
is added to the spacecraft's real travelled cost when a game is played.

Game state : (spacecraft cell, pursuer cell, ply)
             ply is the number of moves made so far (even = MAX to move).
Terminal   : spacecraft reaches the goal, pursuer lands on the spacecraft
             (or the spacecraft walks into the pursuer), or max_plies is hit.
"""
import heapq

from environment.state import State

PURSUER_START = (10, 10, 4)   # z = 4 is the asteroid-free layer
WIN_SCORE = 1000
MAX_PLIES = 120

# Evaluation weights (see evaluate)
GOAL_WEIGHT = 3
DANGER_RADIUS = 6


def manhattan(a, b):
    return abs(a.x - b.x) + abs(a.y - b.y) + abs(a.z - b.z)


class PursuitGame:

    def __init__(self, environment, pursuer_start=PURSUER_START,
                 max_plies=MAX_PLIES):
        self.environment = environment
        self.goal = environment.goal_state
        self.pursuer_start = State(*pursuer_start)
        self.max_plies = max_plies
        self.goal_cost = self._cost_to_goal()

    def _cost_to_goal(self):
        """Cheapest real cost from every free cell to the goal (Dijkstra
        backwards from the goal). It sees asteroids and nebulae but not the
        pursuer, and is used only by the evaluation function. A Manhattan
        distance is not enough here: it traps the spacecraft behind
        asteroids that force a detour through the free top layer."""
        cost, queue, order = {self.goal: 0}, [(0, 0, self.goal)], 1
        while queue:
            current_cost, _, current = heapq.heappop(queue)
            if current_cost > cost[current]:
                continue
            step = self.environment.get_step_cost(current)
            for previous, _, _ in self.environment.get_successors(current):
                if current_cost + step < cost.get(previous, float("inf")):
                    cost[previous] = current_cost + step
                    heapq.heappush(queue, (cost[previous], order, previous))
                    order += 1
        return cost

    def initial_state(self):
        return (self.environment.start_state, self.pursuer_start, 0)

    def to_move(self, state):
        return "MAX" if state[2] % 2 == 0 else "MIN"

    def is_caught(self, state):
        return state[0] == state[1]

    def is_terminal(self, state):
        agent, _, ply = state
        return (agent == self.goal or self.is_caught(state)
                or ply >= self.max_plies)

    def successors(self, state):
        """List of (action, next_state) for the player whose turn it is."""
        agent, pursuer, ply = state
        mover = agent if self.to_move(state) == "MAX" else pursuer
        result = []
        for cell, action, _ in self.environment.get_successors(mover):
            if self.to_move(state) == "MAX":
                result.append((action, (cell, pursuer, ply + 1)))
            else:
                result.append((action, (agent, cell, ply + 1)))
        return result

    def evaluate(self, state):
        """Utility from MAX's point of view (higher is better for MAX).

        Terminal states get +/-WIN_SCORE, adjusted by ply so that MAX prefers
        a faster win and a slower loss. Other states use
            -GOAL_WEIGHT * cost_to_goal(agent) + min(distance(agent, pursuer), DANGER_RADIUS)
        The pursuer distance is capped so MAX only cares about the pursuer
        when it is close, instead of running away from the goal.
        """
        agent, pursuer, ply = state
        if self.is_caught(state):
            return -WIN_SCORE + ply
        if agent == self.goal:
            return WIN_SCORE - ply
        gap = min(manhattan(agent, pursuer), DANGER_RADIUS)
        return -GOAL_WEIGHT * self.goal_cost[agent] + gap