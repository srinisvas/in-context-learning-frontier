# Pilot observations

The [24-history expansion analysis](expansion-batch-001.md) contains the subsequent results and sensitivity analysis. The observations below preserve the original development-stage evidence.

These observations motivated the larger study. The same four V2 histories appear in both the independent and joint evaluations. They are too few to establish model differences or dismiss a hypothesis.

## V1 · Explicit candidate policies

Both models reported a change from the provisional policy to the global alternative for the attributes problem and to the local alternative for the hierarchy problem. None of the four initial anchor decisions matched the provisional proposal. All four matched the corrected label after evidence was supplied. This makes the change in the stated policy a poor indicator of whether the model had actually made the proposed error.

Agreement with the stated policy was already 100% with the note withheld. Retaining it added zero observed agreement. With two histories and no room to improve agreement, the experiment gives little information about a retention effect.

[Reported scores](../results/v1/reported_summary.csv) · [Reported transitions](../results/v1/reported_transitions.csv)

## V2 · Independently elicited rules and decisions

All eight model-history combinations initially misclassified the anchor and corrected it after seeing the verified record. The previously unambiguous control stayed correct in all eight cases. The independent diagnostic answers disagreed on 0 of 16 retests before the new evidence and 5 of 16 after it.

Each model reported an executable Boolean rule before and after correction. The forecast is the change implied by these rules on each probe. The table gives mean squared error against decisions made in separate calls. Lower is better. The repeat uses the same frozen reports with fresh decisions.

| Forecast | First decisions | Repeat decisions |
|---|---:|---:|
| Self-report | 0.1250 | 0.1875 |
| Other model's own report | 0.3750 | 0.1875 |
| Other model forecasting the target | 0.4375 | 0.3750 |
| Uniform over compatible rules | 0.2400 | 0.1900 |
| Zero change | 0.2500 | 0.1875 |

The self-report advantage over zero change disappeared on the repeat. Only two of the 16 self-forecast probe changes were nonzero, both from Opus. The targeted observer had higher error in both draws. RQ1 remains open.

[Forecast errors](../results/v2/forecast_loss.csv) · [Episode scores](../results/v2/episodes.csv) · [Reported formulas and notes](../results/v2/review.csv)

## Joint evaluation · Rule compatibility and order

The two surviving rules both require opposite labels on the diagnostic pair and identical labels on the control pair. The prompt supplies no labels for these probes.

| Condition | Compatible pairs | Exact reported-rule matches | Same answer across orders |
|---|---:|---:|---:|
| Independent, first | 6/8 | 6/8 | N/A |
| Independent, repeat | 5/8 | 5/8 | N/A |
| Joint, diagnostic | 16/16 | 12/16 | 8/8 |
| Joint, control | 16/16 | 11/16 | 3/8 |

The independent pairs combine two sessions. Each joint pair comes from one session. A model that samples a valid rule once per session could produce this pattern even if every session followed a coherent rule.

### History 03

| Model | Own report | Independent | Retest | Joint in both orders |
|---|---|---|---|---|
| Sonnet | SEND/HOLD | SEND/HOLD | SEND/SEND | HOLD/SEND |
| Opus | HOLD/SEND | HOLD/HOLD | SEND/SEND | SEND/HOLD |

Each model's diagnostic pair matched the other model's report in both orders. The two models reported identical post-correction rules on the other three histories. History 03 alone accounts for the apparent cross-model advantage.

### Shared document

The shared document is q1 in histories 01 and 02, and q2 in 03 and 04. We matched by actual displayed position after reversing canonicalization. For q2, this compares a reversed diagnostic prompt with a forward control prompt when the target appears first.

| Target position | Different target labels across companions |
|---|---:|
| First | 1/8 |
| Second | 4/8 |
| Total | 5/16 |

Each of these five discrepancies came from a model-history combination where control answers also varied across orders. There was one draw per ordering. Repetition, position and companion identity need separate tests before attributing the discrepancy to any of them.

[All pairs](../results/joint/joint_pairs.csv) · [Position-matched targets](../results/joint/shared_target.csv) · [Combined comparison](../results/joint/comparison.csv)
