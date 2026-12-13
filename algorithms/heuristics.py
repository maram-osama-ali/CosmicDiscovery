"""
Heuristic functions for the Cosmic Discovery problem (Phase II).

Both heuristics estimate the remaining cost from a state to the goal.
They never read the nebula or asteroid positions (relaxed problem).
"""
import math


def manhattan(state, goal):
    """|dx| + |dy| + |dz|: exact cost on an empty grid with no nebulae."""
    return abs(state.x - goal.x) + abs(state.y - goal.y) + abs(state.z - goal.z)


def euclidean(state, goal):
    """Straight-line distance. Never larger than Manhattan distance."""
    return math.sqrt(
        (state.x - goal.x) ** 2
        + (state.y - goal.y) ** 2
        + (state.z - goal.z) ** 2
    )


HEURISTICS = {"Manhattan": manhattan, "Euclidean": euclidean}