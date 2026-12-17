# Task Assignment with Linear Programming and a Genetic Algorithm

Assign each of $n$ workers to a different task to minimize total cost. Row $i$ of the cost matrix represents worker $i$ and column $j$ represents task $j$. The GA encodes a solution as a zero-based permutation. For example, `[1, 0, 2, 3]` assigns worker 0 to task 1 and worker 1 to task 0.

## Linear programming baseline

For an $n \times n$ cost matrix, $c_{ij}$ is the cost of assigning worker $i$ to task $j$. The decision variable $x_{ij}$ is 1 when that assignment is selected and 0 otherwise. The objective is to minimize the total assignment cost.

$$
\min_x \sum_{i=1}^{n}\sum_{j=1}^{n}c_{ij}x_{ij}
$$

Each worker receives exactly one task and each task is assigned to exactly one worker.

$$
\begin{aligned}
\sum_{j=1}^{n}x_{ij} &= 1 && i=1,\ldots,n \\
\sum_{i=1}^{n}x_{ij} &= 1 && j=1,\ldots,n \\
0 \leq x_{ij} &\leq 1 && i,j=1,\ldots,n
\end{aligned}
$$

The assignment constraint matrix is totally unimodular. With integral right-hand sides and bounds, an integral optimal extreme point exists for this continuous LP. The baseline uses SciPy's HiGHS dual simplex solver and checks that the returned solution is integral and has exactly one 1 per row and column. [LP solver](lp_assignment.py)

### Worked 4×4 example

| Worker | Task 1 | Task 2 | Task 3 | Task 4 | Optimal task |
|---|---:|---:|---:|---:|---|
| 1 | 9 | **2** | 7 | 8 | 2 |
| 2 | **6** | 4 | 3 | 7 | 1 |
| 3 | 5 | 8 | **1** | 8 | 3 |
| 4 | 7 | 6 | 9 | **4** | 4 |

The minimum cost is $2+6+1+4=13$. The equivalent zero-based GA chromosome is `[1, 0, 2, 3]`.

## Genetic algorithm

```mermaid
flowchart TD
    A["Generate and score random permutations"] --> B["Record the best cost"]
    B --> C{"Generation limit reached?"}
    C -->|Yes| D["Return assignment and cost history"]
    C -->|No| E["Reserve one slot for the best parent"]
    E --> F["Select parents by binary tournament"]
    F --> G["Apply PMX and attempt improving swaps"]
    G --> H["Score both children from every mating"]
    H --> I["Fill vacant slots with cheapest children"]
    I --> B
```

- **Selection.** Draw two distinct population slots and use the individual with the lower cost. Run a new tournament for each parent.
- **Crossover.** Partially matched crossover (PMX) copies a randomly chosen segment and resolves conflicts through the paired genes in that segment. Every mating produces two feasible permutations.
- **Mutation.** Each child independently attempts a two-position swap with probability 0.10 by default. Accept the swap only if the total assignment cost decreases. Generation zero is the initial random population.
- **Replacement.** Copy the cheapest current individual unchanged and fill the remaining slots with the cheapest children. Score both children from the final mating before ranking. Tied offspring retain their production order. Duplicate chromosomes can occupy separate slots.

With four population slots, an elite of cost 9 and children produced with costs 8, 14, 20, and 7 give a next population with costs **9, 7, 8, 14**. The fourth child survives because replacement ranks the complete offspring pool.

The operators are adapted from [Sahu and Tapadar, Section II](https://www.iaeng.org/IJAM/issues_v36/issue_1/IJAM_36_1_7.pdf). Their paper discusses selecting from a combined parent–child pool across cost strata and separately retaining the best solution. This implementation uses a fixed population, one preserved parent, and ranked offspring.

![Worked examples of improving swap mutation and elitist replacement](ga-mutation-and-replacement.png)

## Run the GA and reproduce the comparisons

The GA and tests use the Python standard library. The LP solver and benchmark require NumPy and SciPy. The benchmark passes the same generated matrices to both solvers.

```sh
python -m unittest -v
python -m pip install numpy scipy
python lp_assignment.py
python benchmark_assignment.py --lp-script lp_assignment.py --output /tmp/task-assignment-results
python plot_convergence.py /tmp/task-assignment-results/convergence.csv /tmp/task-assignment-results/convergence.svg
```

The standalone LP command solves the worked 4×4 example by default. To use your own inputs, run `python lp_assignment.py path/to/cost_matrix.csv` with one or more headerless, square CSV cost matrices. Its printed worker and task numbers start at 1.

```python
from genetic_assignment import solve_assignment_ga

result = solve_assignment_ga(
    [[9, 2, 7, 8], [6, 4, 3, 7], [5, 8, 1, 8], [7, 6, 9, 4]],
    seed=7,
)
print(result.assignment, result.cost)  # (1, 0, 2, 3) 13
```

## Comparison with linear programming

The benchmark uses the original 4×4 example and three generated matrices per size at 5×5, 10×10, and 20×20. Generated costs are independently sampled as integers from 1 through 100, with a fixed seed of `1000 * size + instance_index`. Each GA setting runs with seeds 0 through 4 on all ten instances. The LP solver uses SciPy with HiGHS dual simplex. The percentage gap is $100 \times \frac{C_{GA}-C_{LP}}{C_{LP}}$.

### LP optima for the shared benchmark

| Size | Instance 0 | Instance 1 | Instance 2 |
|---|---:|---:|---:|
| 5×5 | 87 | 129 | 106 |
| 10×10 | 105 | 167 | 101 |
| 20×20 | 186 | 155 | 144 |

These values are for the seeded matrices specified above. The initial LP worksheet reports results for a different set of nine input matrices.

### Default GA by size

Default settings are population 40, 100 generations, and mutation probability 0.10. GA times cover the full run and are medians across runs. LP times are medians across instances, or a single measurement at size 4. These are measurements from one environment.

| Size | Optimal GA runs | Median final gap | Median GA time | Median LP time |
|---|---:|---:|---:|---:|
| 4×4 | 5/5 | 0.00% | 12.42 ms | 2.57 ms |
| 5×5 | 15/15 | 0.00% | 11.47 ms | 1.65 ms |
| 10×10 | 2/15 | 19.05% | 13.59 ms | 1.96 ms |
| 20×20 | 0/15 | 51.08% | 16.74 ms | 2.43 ms |

### Parameter effects on the larger instances

Each count is out of 15 runs per size. Parentheses show the median final gap across all 15 runs. Each variant changes one default setting.

| Setting | Population | Generations | Mutation | 10×10 hits (gap) | 20×20 hits (gap) |
|---|---:|---:|---:|---:|---:|
| Default | 40 | 100 | 0.10 | 2 (19.05%) | 0 (51.08%) |
| No mutation | 40 | 100 | 0.00 | 1 (11.38%) | 0 (119.35%) |
| More mutation | 40 | 100 | 0.30 | 2 (5.94%) | 0 (34.03%) |
| Smaller population | 20 | 100 | 0.10 | 1 (14.85%) | 0 (77.78%) |
| Larger population | 80 | 100 | 0.10 | 6 (2.99%) | 0 (39.35%) |
| Longer run | 40 | 200 | 0.10 | 2 (19.05%) | 0 (40.86%) |

At 10×10, increasing the population to 80 raised the hit count from 2 to 6 and reduced the median generation of first hit among successful runs from 24 to 12.5, at about twice the median runtime. At 20×20, mutation probability 0.30 yielded the smallest median gap of the six settings. All attempts at that size ended above the LP optimum. The results describe these instances and settings.

### Convergence by generation

The figure plots the median gap to the LP optimum for all six settings. Each panel aggregates 15 GA runs per setting. A curve ends at its configured generation limit.

![Median percentage gap by generation for the 5, 10, and 20 worker instances](results/convergence.svg)

[GA results for each run](results/ga_runs.csv) · [LP optima and assignments](results/lp_results.csv)

## Verification

The unit suite checks PMX across every pair of four-task permutations and legal crossover segment, swap acceptance and rejection, survival of the extra child, scoring, seeded reproducibility, and edge cases. The benchmark checks each assignment and its reported cost. A second SciPy assignment algorithm independently cross-checked the ten LP optima, and a repeat benchmark reproduced all non-timing results.
