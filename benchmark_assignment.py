"""Compare the GA with the existing LP worktree on reproducible shared inputs."""

import argparse
import csv
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter

from genetic_assignment import assignment_cost, solve_assignment_ga


SMOKE_MATRIX = ((9, 2, 7, 8), (6, 4, 3, 7), (5, 8, 1, 8), (7, 6, 9, 4))
SEEDS = (0, 1, 2, 3, 4)
SETTINGS = {
    "default": (40, 100, 0.10),
    "no-mutation": (40, 100, 0),
    "more-mutation": (40, 100, 0.30),
    "small-population": (20, 100, 0.10),
    "large-population": (80, 100, 0.10),
    "longer-run": (40, 200, 0.10),
}


def benchmark_instances():
    yield "smoke-4", SMOKE_MATRIX
    for size in (5, 10, 20):
        for index in range(3):
            rng = Random(1000 * size + index)
            matrix = tuple(tuple(rng.randint(1, 100) for _ in range(size)) for _ in range(size))
            yield f"random-{size}-{index}", matrix


def load_lp_solver(path):
    spec = spec_from_file_location("lp_assignment", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Expected a Python LP solver file, got {path}.")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.solve_assignment


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run_benchmarks(solve_lp, output):
    output.mkdir(parents=True, exist_ok=True)
    baseline_rows, ga_rows, history_rows = [], [], []
    for instance, matrix in benchmark_instances():
        started = perf_counter()
        lp_matrix, optimum = solve_lp(matrix)
        lp_time = perf_counter() - started
        lp_assignment = tuple(map(int, lp_matrix.argmax(axis=1)))
        if assignment_cost(matrix, lp_assignment) != optimum:
            raise RuntimeError(f"LP assignment and reported cost disagree for {instance}.")
        baseline_rows.append(dict(
            instance=instance, size=len(matrix), lp_cost=optimum, lp_seconds=lp_time,
            assignment=" ".join(map(str, lp_assignment)),
        ))
        for label, (size, generations, probability) in SETTINGS.items():
            for seed in SEEDS:
                started = perf_counter()
                result = solve_assignment_ga(
                    matrix, population_size=size, generations=generations,
                    mutation_probability=probability, seed=seed,
                )
                ga_time = perf_counter() - started
                if (sorted(result.assignment) != list(range(len(matrix)))
                        or assignment_cost(matrix, result.assignment) != result.cost
                        or result.cost < optimum):
                    raise RuntimeError(f"Invalid GA result for {instance}, {label}, seed {seed}.")
                first_hit = next((g for g, c in enumerate(result.best_history) if c == optimum), None)
                ga_rows.append(dict(
                    instance=instance, size=len(matrix), setting=label, seed=seed,
                    population=size, generations=generations, mutation_probability=probability,
                    ga_cost=result.cost, lp_cost=optimum, gap=result.cost - optimum,
                    gap_percent=100 * (result.cost - optimum) / optimum,
                    first_optimal_generation=first_hit, ga_seconds=ga_time,
                    assignment=" ".join(map(str, result.assignment)),
                ))
                history_rows.extend(
                    dict(instance=instance, size=len(matrix), setting=label, seed=seed,
                         generation=generation, best_cost=cost,
                         gap_percent=100 * (cost - optimum) / optimum)
                    for generation, cost in enumerate(result.best_history)
                )
    write_rows(output / "lp_results.csv", baseline_rows)
    write_rows(output / "ga_runs.csv", ga_rows)
    write_rows(output / "convergence.csv", history_rows)
    for size in (4, 5, 10, 20):
        for setting in SETTINGS:
            rows = [row for row in ga_rows if row["size"] == size and row["setting"] == setting]
            hits = [row["first_optimal_generation"] for row in rows if row["gap"] == 0]
            print(
                f"{size:2} {setting:17} {len(hits):2}/{len(rows):2} "
                f"median gap {median(row['gap_percent'] for row in rows):6.2f}% "
                f"median hit {str(median(hits) if hits else '-'):>5} "
                f"median runtime {1000 * median(row['ga_seconds'] for row in rows):7.2f} ms"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lp-script", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    run_benchmarks(load_lp_solver(args.lp_script), args.output)
