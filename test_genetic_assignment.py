from itertools import combinations, permutations
import unittest

from genetic_assignment import (
    _replace, assignment_cost, improving_swap, pmx, solve_assignment_ga,
)


COSTS = ((9, 2, 7, 8), (6, 4, 3, 7), (5, 8, 1, 8), (7, 6, 9, 4))


class GeneticAssignmentTests(unittest.TestCase):
    def test_score(self):
        self.assertEqual(assignment_cost(COSTS, (0, 1, 2, 3)), 18)
        self.assertEqual(assignment_cost(COSTS, (1, 0, 2, 3)), 13)

    def test_pmx_example_and_feasibility(self):
        self.assertEqual(
            pmx((1, 2, 3, 4), (3, 1, 4, 2), 1, 3),
            ((4, 2, 3, 1), (2, 1, 4, 3)),
        )
        for first in permutations(range(4)):
            for second in permutations(range(4)):
                for start, stop in combinations(range(5), 2):
                    child1, child2 = pmx(first, second, start, stop)
                    self.assertEqual(sorted(child1), list(range(4)))
                    self.assertEqual(sorted(child2), list(range(4)))
                    self.assertEqual(child1[start:stop], first[start:stop])
                    self.assertEqual(child2[start:stop], second[start:stop])

    def test_swap(self):
        original, improved = (0, 1, 2, 3), (1, 0, 2, 3)
        self.assertEqual(improving_swap(COSTS, original, 0, 1), improved)
        self.assertEqual(improving_swap(COSTS, improved, 0, 1), improved)
        self.assertEqual(improving_swap(((1, 1), (1, 1)), (0, 1), 0, 1), (0, 1))

    def test_best_extra_child_survives(self):
        parents = [(12, "a"), (17, "b"), (22, "c"), (32, "d")]
        children = [(22, "e"), (9, "f"), (13, "g"), (7, "h")]
        self.assertEqual(_replace(parents, children), [parents[0], children[3], children[1], children[2]])

    def test_reproducibility_and_history(self):
        optimum = min(assignment_cost(COSTS, p) for p in permutations(range(4)))
        for size in (3, 4):
            for probability in (0, 0.1, 1):
                settings = dict(population_size=size, generations=50,
                                mutation_probability=probability, seed=7)
                result = solve_assignment_ga(COSTS, **settings)
                self.assertEqual(result, solve_assignment_ga(COSTS, **settings))
                self.assertEqual(sorted(result.assignment), list(range(4)))
                self.assertEqual(result.cost, assignment_cost(COSTS, result.assignment))
                self.assertEqual(len(result.best_history), 51)
                self.assertEqual(result.best_history, tuple(sorted(result.best_history, reverse=True)))
                self.assertEqual(result.cost, result.best_history[-1])
                self.assertGreaterEqual(result.cost, optimum)
        self.assertEqual(solve_assignment_ga(COSTS, seed=7).cost, optimum)

    def test_small_and_invalid_inputs(self):
        self.assertEqual(solve_assignment_ga(((-3,),), generations=2).best_history, (-3,) * 3)
        self.assertEqual(len(solve_assignment_ga(COSTS, generations=0).best_history), 1)
        for matrix in ((), ((3, 4),), ((float("nan"),),)):
            with self.assertRaises(ValueError):
                solve_assignment_ga(matrix)
        for settings in (dict(population_size=1), dict(generations=-1),
                         dict(mutation_probability=1.1)):
            with self.assertRaises(ValueError):
                solve_assignment_ga(COSTS, **settings)


if __name__ == "__main__":
    unittest.main()
