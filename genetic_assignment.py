"""Minimize a square task-assignment cost matrix with a genetic algorithm."""

from dataclasses import dataclass
from math import isfinite
from random import Random


@dataclass(frozen=True)
class AssignmentResult:
    assignment: tuple[int, ...]
    cost: float
    best_history: tuple[float, ...]


def assignment_cost(cost_matrix, chromosome):
    """Score a feasible permutation indexed by worker."""
    return sum(cost_matrix[worker][task] for worker, task in enumerate(chromosome))


def pmx(first, second, start, stop):
    """Return both PMX children for a half-open segment [start, stop)."""
    def make_child(segment_parent, other_parent):
        mapping = dict(zip(segment_parent[start:stop], other_parent[start:stop]))
        child = list(other_parent)
        child[start:stop] = segment_parent[start:stop]
        for index in (*range(start), *range(stop, len(child))):
            task = child[index]
            while task in mapping:
                task = mapping[task]
            child[index] = task
        return tuple(child)

    return make_child(first, second), make_child(second, first)


def improving_swap(cost_matrix, chromosome, first, second):
    """Exchange tasks only when the two affected workers pay less."""
    first_task, second_task = chromosome[first], chromosome[second]
    before = cost_matrix[first][first_task] + cost_matrix[second][second_task]
    after = cost_matrix[first][second_task] + cost_matrix[second][first_task]
    if after >= before:
        return chromosome
    child = list(chromosome)
    child[first], child[second] = second_task, first_task
    return tuple(child)


def _tournament(population, rng):
    return min(rng.sample(population, 2), key=lambda individual: individual[0])[1]


def _replace(population, offspring):
    elite = min(population, key=lambda individual: individual[0])
    ranked_children = sorted(offspring, key=lambda individual: individual[0])
    return [elite, *ranked_children[:len(population) - 1]]


def solve_assignment_ga(
    cost_matrix, *, population_size=40, generations=100,
    mutation_probability=0.10, seed=None,
):
    """Return the best assignment and best cost from generation zero onward."""
    costs = tuple(tuple(row) for row in cost_matrix)
    size = len(costs)
    if not size or any(len(row) != size for row in costs):
        raise ValueError("Expected a nonempty square cost matrix.")
    if any(not isfinite(value) for row in costs for value in row):
        raise ValueError("All costs must be finite.")
    if not isinstance(population_size, int) or population_size < 2:
        raise ValueError("Population size must be an integer of at least 2.")
    if not isinstance(generations, int) or generations < 0:
        raise ValueError("Generations must be a nonnegative integer.")
    if not 0 <= mutation_probability <= 1:
        raise ValueError("Mutation probability must be between 0 and 1.")

    rng = Random(seed)
    tasks = range(size)
    initial = [tuple(rng.sample(tasks, size)) for _ in range(population_size)]
    population = [(assignment_cost(costs, chromosome), chromosome) for chromosome in initial]
    best_cost, best_assignment = min(population)
    history = [best_cost]

    for _ in range(generations):
        offspring = []
        while len(offspring) < population_size - 1:
            first = _tournament(population, rng)
            second = _tournament(population, rng)
            start, stop = sorted(rng.sample(range(size + 1), 2))
            for child in pmx(first, second, start, stop):
                if size > 1 and rng.random() < mutation_probability:
                    i, j = rng.sample(tasks, 2)
                    child = improving_swap(costs, child, i, j)
                offspring.append((assignment_cost(costs, child), child))
        population = _replace(population, offspring)
        best_cost, best_assignment = min(population)
        history.append(best_cost)

    return AssignmentResult(best_assignment, best_cost, tuple(history))
