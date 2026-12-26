# Study log

| Date | Experiment or decision | Reason and consequences |
|---|---|---|
| 2026-12-21 | Combine correction forecasting and explanation replay | Separate what a stated rule predicts when withheld from the influence of showing it again. Keep the other research options in the [archive](archive/Claude-Behavioral-Research-Shortlist.md). |
| 2026-12-22 | V1 policy menu, two histories | The initial decision often assumed by the policy menu was absent in all four model-history rows. The withheld agreement measure reached its ceiling. |
| 2026-12-22 | V2 Boolean grammar, four histories | Remove named candidate policies. Enumerate the rule space offline. Compare self, cross-model and observer forecasts. Add repeat decisions before and after evidence. |
| 2026-12-22 | Joint V2, 32 further calls | Compare two probes within one response. Include equal-label controls to check whether the model simply alternates labels. |
| 2026-12-23 | Expand all six questions | Preserve all hypotheses. Add repeat reports and repeated exact joint prompts, fixed-label companions and a target-only condition. Use fresh histories. |
| 2026-12-24 | Establish a reproducible archive | Deduplicate V2 logs, recompute pilot tables, reconstruct the task bank, verify simulation and separate observed data from synthetic checks. |
| 2026-12-25 | Stop expansion after 24 histories | 2,736 stored calls, 48 complete model-history rows, 4 malformed responses. Interim observations informed the stopping decision. The original bank is unchanged. [Checkpoint data](../results/expansion/batch-001) and [analysis](expansion-batch-001.md) are exploratory. |

## Decisions for the next analysis

1. Track completion, invalid responses, client changes and replay eligibility before interpreting any aggregate.
2. Inspect gains against each baseline, retest disagreement, joint compatibility and companion effects, and replay with later evidence. Keep the full denominators visible.
3. Compare the signed companion contrast with the repeated-draw estimate of its squared magnitude. Effects with different directions can cancel in the signed average.
4. Record any changes to the bank, prompts, models or scoring under a new run identifier. Preserve prior snapshots. Report deviations from the [current protocol](ICL-Expansion-Protocol.md).
5. Reassess generalization on new task families before making broad claims about frontier models. A future comparison with other model providers remains planned.

## Recording a new result

Add a dated row with the code revision, data folder, counts of complete histories and model-history combinations, exclusions, and links to the derived tables. Document the observation and its competing explanations separately. Mark partial checkpoints explicitly. Successive checkpoints of the same campaign overlap and must never be pooled as independent runs.
