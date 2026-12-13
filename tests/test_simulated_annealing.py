
from config.environment_config import RANDOM_SEED
from environment.space_environment import SpaceEnvironment
from algorithms.simulated_annealing import simulated_annealing


def test_simulated_annealing():

    environment = SpaceEnvironment(seed=RANDOM_SEED)
    result = simulated_annealing(environment, seed=3)

    assert result["success"] is True
    assert result["path"][0] == environment.start_state
    assert result["path"][-1] == environment.goal_state
    assert result["path_length"] == len(result["path"]) - 1

    total_cost = 0

    for i in range(len(result["path"]) - 1):

        current_state = result["path"][i]
        next_state = result["path"][i + 1]

        successors = environment.get_successors(current_state)

        valid_successors = {
            state: cost for state, action, cost in successors
        }

        assert next_state in valid_successors

        total_cost += valid_successors[next_state]

    assert result["path_cost"] == total_cost

    # The same seed must give the same path
    second_result = simulated_annealing(environment, seed=3)
    assert result["path"] == second_result["path"]

    # The best cost never gets worse
    assert result["history"] == sorted(result["history"], reverse=True)