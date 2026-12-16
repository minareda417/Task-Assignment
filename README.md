# Task Assignment Genetic Algorithm

This project finds low-cost one-to-one assignments between workers and tasks. The GA uses permutations, binary tournament selection, partially matched crossover (PMX), improving swap mutation, and one-elite replacement.

## GA flowchart

```mermaid
flowchart TD
    A["Load cost matrix and GA settings"] --> B["Generate and score random permutations"]
    B --> C["Record best cost"]
    C --> D{"Generation limit reached?"}
    D -->|Yes| I["Return best assignment and cost history"]
    D -->|No| E["Copy the best parent"]
    E --> F["Select parents by binary tournament"]
    F --> G["Apply PMX and attempt improving swaps"]
    G --> H["Score offspring and fill remaining slots"]
    H --> C
```

## Mutation changes one child

After PMX, give each child one chance to attempt mutation. With the proposed probability of 0.10, approximately one in ten children attempts a swap over many trials. For an attempt, choose two distinct worker positions randomly and exchange their tasks. Every task still appears once. Keep the swap only if the new cost is strictly lower. A skipped, tied, or worsening swap leaves the original child available for replacement.

| Worker | Task before | Cost before | Task after | Cost after |
| --- | ---: | ---: | ---: | ---: |
| 0 | 2 | 8 | 0 | 2 |
| 1 | 0 | 7 | 2 | 3 |
| 2 | 1 | 4 | 1 | 4 |
| **Total** | | **19** | | **9** |

The proposed move swaps workers 0 and 1, so `[2, 0, 1]` becomes `[0, 2, 1]`. Comparing 8 + 7 with 2 + 3 is enough because worker 2 still contributes 4. The paper calls this move inversion and describes it as swapping two positions. Setting the mutation probability to zero gives the comparison run with mutation disabled.

## Replacement builds the next population

After the offspring are generated and scored, copy the cheapest member of the current population unchanged. This is the **elite**. Fill the remaining slots with offspring. With population size 4, keep one elite and admit three children. If the final mating produces an extra child, take only as many as needed in generation order.

| Group | Costs | What goes into the next generation |
| --- | --- | --- |
| Current population | 9, 13, 15, 18 | Copy the elite with cost 9 |
| Offspring | 8, 14, 20 | Admit all three children |
| Next population | 9, 8, 14, 20 | The child with cost 8 becomes the new best |

The child with cost 20 still enters because the offspring fill three slots. This gives new assignments a chance to take part in the next round. The elite keeps the best cost from getting worse across generations. Here it improves from 9 to 8. Binary tournament selection chooses who produces children. Replacement decides who appears in the next population.



![Worked examples of improving swap mutation and elitist replacement](ga-mutation-and-replacement.png)

## GA results

Results will be added after the implementation and benchmark runs. The examples above illustrate the operators.

| Instance | Seed | Population | Generations | Mutation probability | Best GA cost | LP optimum | Cost gap | GA runtime |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pending | | | | | | | | |

Record the best assignment and include the best-cost convergence curves and parameter comparisons here once they are generated.

## References

- [Sahu and Tapadar, Section II](https://www.iaeng.org/IJAM/issues_v36/issue_1/IJAM_36_1_7.pdf)
