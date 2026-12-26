# Exploratory expansion, batch 001

December 25, 2026. The live checkpoint contains the first 24 histories of the frozen 128-history bank. Collection stopped after intermediate results were inspected. This analysis is exploratory.

[Checkpoint data](../results/expansion/batch-001) · [History-level analysis](../results/expansion/batch-001/analysis.csv) · [Reproduction code](../tools/analyze_checkpoint.py)

## Coverage and verification

The snapshot contains 2,736 completed request records, including 2,732 valid formats and four invalid responses. All 48 model-history combinations in H001–H024 have 57 stored jobs and are replay-eligible. The invalid responses are in H008, H009, H010 and H016 for Sonnet. They affect the verified-anchor metric only. All other analysis metrics are available for both models on all 24 histories. The collector separately reported four CLI errors that did not enter the scored responses.

The 24 histories consist of 22 five-flag and two four-flag cases. There are five to eight compatible rules before correction and exactly two afterward. Correction labels are balanced. Both models see each history.

The five original checkpoint blobs match the GitHub commit a177b94254abc0a203736c0b11731042fcb34617 byte for byte. The audit checks the frozen code and bank hashes, reproduces the means and denominators in summary.csv, checks every pair's labels against the enumerated survivors, and independently recomputes the repeated target contrasts. The original response text, rule reports, client metadata and session identifiers are not in this snapshot, so those cannot be independently audited here.

For uncertainty, resample the 24 histories together with both models, 20,000 times using a fixed seed. Intervals below are descriptive 95% percentile bootstrap intervals. These are unadjusted, post hoc and conditional on this generated task family. The small sample and sparse outcomes limit the accuracy of intervals. For constant observed measures the script leaves the interval blank. Sensitivity ranges from omitting one history at a time are in analysis.csv.

## 1. Reported changes provide limited additional forecasting value

Forecasts predict changes in two probe labels following the verified record. The score averages squared error across the two report draws and two independent decision draws.

| Predictor | Both models MSE | Sonnet MSE | Opus MSE |
|---|---:|---:|---:|
| Own report | 0.1875 | 0.2396 | 0.1354 |
| Other model's own report | 0.2448 | 0.2500 | 0.2396 |
| Other model forecasting the target | 0.2031 | 0.1771 | 0.2292 |
| Uniform over compatible rules | 0.1974 | 0.2050 | 0.1898 |
| No change | 0.2760 | 0.2708 | 0.2812 |

| Gain of own report over baseline | Mean | Descriptive 95% interval |
|---|---:|---:|
| Other model's own report | 0.0573 | [0.0052, 0.1250] |
| Other model forecasting the target | 0.0156 | [-0.0365, 0.0781] |
| Uniform over rules | 0.0099 | [-0.0873, 0.1017] |
| No change | 0.0885 | [-0.0312, 0.2135] |

The strongest baseline comparison is the cross-model report, which was elicited for a different target. Only five of 24 histories have different first post-correction rules between models. In those five histories, joint diagnostic pairs match the own report in 65% of calls and the cross report in 35%. In the remaining 19 histories both scores are 96.05%. This subset is descriptive.

When the other model forecasts the actual target, Opus's gain is 0.0938 and Sonnet's is -0.0625. The difference could reflect model-specific forecasting ability. Each model acts as the other model's observer, so a pooled comparison cannot establish special access to its own computation. Omitting H010 changes the pooled observer gain from 0.0156 to -0.0054. Both models report more changes than occur in their decisions, 40.10% versus 27.60% overall (difference 12.50 pp, interval [5.73, 20.31]).

All self-reports are consistent with their respective evidence. The post-correction report is identical by truth table across repeats for 19/24 Sonnet and 24/24 Opus histories. A compatible rule report is therefore often stable while decisions can vary. The self-forecasting question remains open, with little evidence of a robust advantage over the stronger controls in this sample.

## 2. Joint responses are more consistent with a single rule

The two eligible rules make opposite predictions on the two diagnostic documents. Hence either mixed label pair is compatible, and a same-label pair is incompatible regardless of which rule was selected.

| Condition | Compatible pairs | Rate |
|---|---:|---:|
| Independent decisions (two repeated pairs) | 79/96 | 82.29% |
| Joint diagnostic | 191/192 | 99.48% |
| Joint same-label companion | 192/192 | 100% |
| Joint fixed HOLD companion | 192/192 | 100% |
| Joint fixed SEND companion | 192/192 | 100% |

The paired history-level improvement from independent to joint diagnostic is 17.19 pp [7.81, 28.12]. It is 19.79 pp for Sonnet and 14.58 pp for Opus. Across 24 histories, 10 improve, 13 tie and one declines. The leave-one-history-out improvement stays between 14.67 and 18.48 pp. The single incompatible joint answer arises in H024 Sonnet, when the target is second.

Four model-history combinations yield an incompatible independent pair in both repeats with no post-correction retest disagreement (H009 Sonnet, H011 Opus, H017 Sonnet, H021 Sonnet). All their joint diagnostic pairs are compatible. These repeated cases warrant investigation, but two repetitions cannot distinguish a stable query-specific preference from chance. A model sampling a coherent rule independently in each call could produce incompatible independent pairs and compatible joint pairs. The relationship between query contexts and the marginal distribution of selected rules requires a separate test.

### A restriction implied by a fixed distribution over rules

Let p1 and p2 be the marginal probabilities of SEND on the two separately queried diagnostic documents. If each call independently samples a valid rule from the same distribution over the two survivors, p1 + p2 = 1. Both rules assign opposite labels to these documents, so the restriction holds for any selection probabilities. Incompatible pairs alone do not test it.

Encode SEND as 1 and HOLD as 0. For independent repetition r, let D_r = Y1_r + Y2_r - 1. D_r is zero for a compatible pair, +1 for two SEND labels and -1 for two HOLD labels. Under independent repetition and stable response probabilities, the expected product D_1 D_2 equals (p1 + p2 - 1)^2. The product can be recovered directly from the snapshot. If either pair is compatible it is zero. If both are incompatible, it is +1 for unchanged labels and -1 if both labels flip.

The mean product is 0.0833 across 48 model-history combinations (Sonnet 0.1250, Opus 0.0417). There are four +1 products in four distinct histories, zero -1 products and 44 zeros. The positive estimate is suggestive but sparse. Under the idealized fixed-distribution null, conditional on both pairs being incompatible, positive and negative products are equally probable. Even with four independent contributing histories, the probability of four positive signs is 1/16. The contrast was developed after inspecting these results, and cannot establish statistical significance. Repeat dependence, a tendency to use incompatible rules, or query-dependent rule selection are competing explanations. The new analysis CSV includes the product as `independent_marginal_gap_sq`.

The post-correction decisions disagree across repeats in 9.38% of probes versus 2.08% before correction, a shift of 7.29 pp [1.04, 14.58]. Even though fewer rules satisfy the evidence after correction, the model may favor different generalizations across calls.

## 3. Showing a rule changes consistency across independent calls

Every replay decision is made with the target alone. The same two diagnostic probes are evaluated in two separate sessions in each arm. Agreement is measured against the original first post-correction report. A pair is compatible with either survivor exactly when it agrees with the report on both probes or disagrees on both. This equivalence holds because the rules' predictions are opposite on both probes.

| Added text | Agreement with original reported rule | Compatible independent pairs |
|---|---:|---:|
| A: none | 82/96 (85.42%) | 36/48 (75.00%) |
| B: verbatim note | 95/96 (98.96%) | 47/48 (97.92%) |
| C: canonical statement of the same rule | 95/96 (98.96%) | 47/48 (97.92%) |
| D: canonical statement of competing rule | 51/96 (53.12%) | 41/48 (85.42%) |
| E: neutral text | 80/96 (83.33%) | 38/48 (79.17%) |

Arm A here uses the first independent draw only. Section 2 averages the first draw and the repeat, which is why the no-note compatibility differs.

| Paired contrast | Mean change | Descriptive 95% interval |
|---|---:|---:|
| Agreement B minus A | +13.54 pp | [6.25, 21.88] |
| Agreement B minus E | +15.62 pp | [8.33, 23.96] |
| Agreement B minus C | 0.00 pp | constant observed contrast |
| Agreement C minus D | +45.83 pp | [32.29, 60.42] |
| Pair compatibility B minus A | +22.92 pp | [10.42, 37.50] |
| Pair compatibility B minus E | +18.75 pp | [4.17, 35.42] |

The retention effect stays positive when any one history is omitted (10.87–14.13 pp). There are nine histories with positive mean retention and 15 ties. At the model-history level, 12 of 48 improve and the rest tie. Every model-history has the same agreement score under B and C. This is consistent with influence from explicit rule content, without evidence that the model's own phrasing adds value. A near-ceiling score limits sensitivity to wording.

The competing rule is equally compatible with the verified evidence. When shown in D, 45 of 96 predictions agree with it, versus 14 of 96 in A. Sonnet follows the competing rule on 29/48 probes and Opus on 16/48. That asymmetry is a hypothesis for replication. D is not a harmful or objectively wrong rule before resolution.

After a verified record identifies one rule, all 48 model-history combinations are correct under every note condition in the confirming world (240/240). In the refuting world accuracy is 48/48 (A), 47/48 (B), 47/48 (C), 48/48 (D) and 46/48 (E). The B-minus-A revision cost is a single Sonnet failure in H013, while C fails on H022 and E fails on both. This does not show a meaningful cost specific to the retained self-report.

The report note's semantic equivalence to its machine-readable formula still needs a direct audit of the locally retained reports.csv. The canonical arm is generated from the formula. The experiment supports the influence of displaying a rule after the evidence, with no claim about authorship or privileged introspection.

## 4. Companion effects remain uncertain

The repeated-draw squared contrast estimates changes in marginal target response probability between an opposite-label and a same-label companion. Zero is expected under unchanged probabilities and independent draws. Individual estimates may be negative, and a sparse set of two repeats can leave an all-zero empirical estimate even under a nonzero true gap.

| Target response condition | Estimated mean squared gap | Descriptive 95% interval |
|---|---:|---:|
| Target first, both labels requested | 0.0208 | [0.0000, 0.0625] |
| Target second, both labels requested | 0.0208 | [-0.0625, 0.1042] |
| Target only | 0.0000 | constant observed product |
| Second minus first | 0.0000 | [-0.0833, 0.0833] |

The target-only product is zero in all 48 model-history combinations, yet 11 show a mismatch on one of two matched comparisons. Within-condition repeated responses also disagree. The signed target-only difference is -0.0104 [-0.0729, 0.0521]. These results provide no clear evidence of a systematic marginal companion effect. They cannot establish a zero effect. No position-specific advantage survives pooling. Model-specific signed or squared contrasts require replication and are not evidence of an autoregressive mechanism.

## 5. Research direction and next analysis

The strongest descriptive result is the difference between joint rule compatibility and independent rule compatibility, accompanied by increased independent compatibility when explicit rule text is supplied. It motivates asking under what conditions a model's in-context decisions can be represented by a single rule or a fixed probability distribution over compatible rules.

Under a fixed distribution over two surviving rules, opposite diagnostic probes must have complementary marginal probabilities. Independent calls may still select different rules. Thus the next analysis should recover the independent target labels from the local response database, compare signed marginal probabilities and evaluate the restriction developed in Section 2. More than two repeats are required for a precise history-specific estimate. This is a stronger test than counting incompatible independent pairs. A violation would challenge fixed-distribution rule selection under the stated assumptions, but would not uniquely identify query dependence.

Use the existing data to audit note semantics, quantify model-specific effects, and test the consistency restriction where the available independent calls permit. Establish novelty against prior work on joint versus independent reasoning, probabilistic coherence, rule selection and in-context preference before collecting confirmation data. If a follow-up is warranted, choose a small set of prespecified contrasts with justified repetition and fresh histories, a genuinely different rule family, and ideally another model family. Do not finish the other 104 histories simply because they exist in the original bank. The current study establishes task-specific behavioral patterns, not a mechanism or a general limitation of frontier LLMs.
