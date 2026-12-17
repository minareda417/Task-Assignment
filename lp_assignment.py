"""Solve the square task-assignment LP and validate its integral solution."""

import argparse
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

def solve_assignment(C):
    C = np.asarray(C, dtype=float)
    if C.ndim != 2 or C.shape[0] != C.shape[1] or not C.size or not np.isfinite(C).all():
        raise ValueError("Expected a nonempty square matrix of finite costs.")
    n = len(C)

    # One task per worker, one worker per task.
    A_workers = np.kron(np.eye(n), np.ones((1, n)))
    A_tasks = np.tile(np.eye(n), (1, n))
    A_eq = np.vstack((A_workers, A_tasks))
    b_eq = np.ones(2 * n)

    result = linprog(C.ravel(), A_eq=A_eq, b_eq=b_eq,
                     bounds=(0, 1), method="highs-ds")
    if not result.success:
        raise RuntimeError(result.message)

    X = result.x.reshape(n, n)
    if not np.allclose(X, np.rint(X), atol=1e-7, rtol=0):
        raise RuntimeError("Nonintegral LP solution.")
    X = np.rint(X).astype(int)
    if not (np.all(X.sum(axis=0) == 1) and np.all(X.sum(axis=1) == 1)
            and np.isin(X, [0, 1]).all()):
        raise RuntimeError("Infeasible assignment.")
    return X, float(np.sum(C * X))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cost_matrices", metavar="CSV", nargs="*", type=Path,
                        help="Headerless cost matrices. Defaults to the 4×4 example.")
    args = parser.parse_args()
    matrices = (
        [(str(path), np.loadtxt(path, delimiter=",", ndmin=2)) for path in args.cost_matrices]
        if args.cost_matrices else
        [("4×4 example", [[9, 2, 7, 8], [6, 4, 3, 7], [5, 8, 1, 8], [7, 6, 9, 4]])]
    )
    for label, costs in matrices:
        assignment, cost = solve_assignment(costs)
        print(label)
        print(assignment)
        for worker, task in enumerate(assignment.argmax(axis=1), start=1):
            print(f"Worker {worker} -> Task {task + 1}")
        print(f"Minimum cost: {cost:g}")


if __name__ == "__main__":
    main()
