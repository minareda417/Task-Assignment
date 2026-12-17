# Task Assignment Linear Programming Baseline

Assign each worker to one task at minimum total cost, with each task assigned exactly once.

## Formulation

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

The assignment constraint matrix is totally unimodular. With integral right-hand sides and bounds, an integral optimal extreme point exists for this continuous LP. The baseline uses SciPy's HiGHS dual simplex solver and checks that the returned solution is integral and has exactly one 1 per row and column.

## Worked 4×4 example

| Worker | Task 1 | Task 2 | Task 3 | Task 4 | Optimal task |
|---|---:|---:|---:|---:|---|
| 1 | 9 | **2** | 7 | 8 | 2 |
| 2 | **6** | 4 | 3 | 7 | 1 |
| 3 | 5 | 8 | **1** | 8 | 3 |
| 4 | 7 | 6 | 9 | **4** | 4 |

The minimum cost is $2+6+1+4=13$. The equivalent zero-based GA chromosome is `[1, 0, 2, 3]`.

## Run the baseline

```sh
python -m pip install numpy scipy
python lp_assignment.py
python lp_assignment.py path/to/cost_matrix.csv
```

CSV inputs are square, comma-separated numeric cost matrices with no header. The command accepts more than one input file. The printed worker and task numbers start at 1.

The shared benchmark uses this branch's `solve_assignment` function. It generates the same inputs for both methods and records the optimum, assignment, and solver time. [Benchmark instructions and published comparisons](https://github.com/minareda417/Task-Assignment/tree/task-assignment-ga#comparison-with-linear-programming)
