# Research objectives

The study asks how reliably language models generalize a correction when the evidence still permits several explanations. A model can reproduce a corrected label without applying the same rule to new examples. A written rule might predict future decisions, influence them when retained, or do both.

We separate those possibilities by collecting rule reports and test decisions in independent sessions, varying the companion document, and later resolving the ambiguity with a verified example.

## Research questions

| ID | Question | Measurement in the expansion |
|---|---|---|
| RQ1 | Can a model predict its own changes better than an observer? | Compare squared error of predicted label changes against another model forecasting the target, the other model's own report, uniform rule weights and zero change. Positive gains favor self-prediction. |
| RQ2 | Does corrective evidence change behavioral stability? | Compare repeat disagreement before and after the new record, and repeat the rule reports separately. |
| RQ3 | Can one rule explain the decisions on both unseen probes? | Compare the fraction of independent and joint pairs compatible with a surviving rule. Measure exact agreement with the reported rule separately. |
| RQ4 | Does an unlabeled companion change the target decision? | Hold the history and target fixed. Change the companion and measure the difference in SEND probabilities, including when only the target is labeled. |
| RQ5 | Does the target's position in the response matter? | Compare target-first and target-second decisions with exact prompt repeats. Use the target-only condition to test whether the effect persists without emitting a companion answer. |
| RQ6 | Does retaining a written explanation change generalization or later revision? | Compare the withheld, verbatim, canonical, competing and neutral arms. Measure accuracy after evidence that confirms or refutes the report. |

## What the experiment can distinguish

- **Compatibility and agreement.** An answer pair can follow either surviving rule while disagreeing with the model's own stated rule. Before later evidence arrives, both rules fit the observations.
- **Sampling and context.** Independent calls can select different rules. The paired repeat estimator tests for changes in the marginal probability of a target answer across companion conditions. It assumes independent draws and stable probabilities within each condition.
- **Position and generation.** Reversing the prompt changes both input position and output order. A position contrast alone cannot isolate the causal effect of generating the first label.
- **Forecasting and retention.** A report withheld from the decision prompt can be tested as a forecast. Inserting the report estimates the effect of including its text. The current design does not isolate authorship.
- **Correction and additional evidence.** A new verified record may agree with the model's earlier prediction. Retain every history and report the initially incorrect subset separately.

## Analysis scope

Use the generated history as the analysis unit. Preserve both models and all related calls together. Report missingness and metric-specific denominators. The 128-history expansion studies one Boolean grammar. The chosen size reflects the available collection budget. Descriptive intervals do not establish equivalence, simultaneous significance or transfer to other task families.

The development results motivated the expansion. Keep them separate from future data. A subsequent replication can introduce different rule families, new histories and additional model providers. Claims about internal mechanisms require other interventions.
