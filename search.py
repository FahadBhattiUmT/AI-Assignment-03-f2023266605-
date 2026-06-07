import math
import random
from utils import num_conflicts, get_neighbors, random_neighbor, random_state


def hill_climbing(N, initial_state):

    current = initial_state

    if num_conflicts(current) == 0:
        return current

    while True:

        current_conflicts = num_conflicts(current)

        neighbors = get_neighbors(current)

        best_conflicts, best_state = neighbors[0]

        if best_conflicts >= current_conflicts:
            return current

        current = best_state


def random_restart_hc(N, max_restarts, seed=42):

    rng = random.Random(seed)

    best_state = None
    best_conflicts = float("inf")
    best_restart = 0

    for restart in range(1, max_restarts + 1):

        start = random_state(N, rng)

        result = hill_climbing(N, start)

        conflicts = num_conflicts(result)

        if conflicts < best_conflicts:
            best_conflicts = conflicts
            best_state = result
            best_restart = restart

        if conflicts == 0:
            return result, restart

    return best_state, best_restart


def simulated_annealing(
    N,
    initial_state,
    T=30.0,
    cooling_rate=0.995,
    seed=42
):

    rng = random.Random(seed)

    current = initial_state
    current_conflicts = num_conflicts(current)

    best_state = current[:]
    best_conflicts = current_conflicts

    while T >= 1e-3 and current_conflicts > 0:

        neighbor = random_neighbor(current, rng)

        neighbor_conflicts = num_conflicts(neighbor)

        delta = neighbor_conflicts - current_conflicts

        if delta < 0:
            current = neighbor
            current_conflicts = neighbor_conflicts

        else:
            probability = math.exp(-delta / T)

            if rng.random() < probability:
                current = neighbor
                current_conflicts = neighbor_conflicts

        if current_conflicts < best_conflicts:
            best_conflicts = current_conflicts
            best_state = current[:]

        T *= cooling_rate

    return best_state


def beam_search(N, beam_width=4, seed=42):

    rng = random.Random(seed)

    beam = [random_state(N, rng) for _ in range(beam_width)]

    best_state = min(
        beam,
        key=lambda s: (num_conflicts(s), tuple(s))
    )

    best_conflicts = num_conflicts(best_state)

    previous_best = min(num_conflicts(state) for state in beam)

    while True:

        if previous_best == 0:
            return best_state

        all_neighbors = []

        for state in beam:
            for conflicts, neighbor in get_neighbors(state):
                all_neighbors.append((conflicts, neighbor))

        all_neighbors.sort(
            key=lambda x: (x[0], tuple(x[1]))
        )

        beam = [state for _, state in all_neighbors[:beam_width]]

        current_best = min(num_conflicts(state) for state in beam)

        beam_best = min(
            beam,
            key=lambda s: (num_conflicts(s), tuple(s))
        )

        beam_best_conflicts = num_conflicts(beam_best)

        if beam_best_conflicts < best_conflicts:
            best_conflicts = beam_best_conflicts
            best_state = beam_best

        if current_best >= previous_best:
            return best_state

        previous_best = current_best