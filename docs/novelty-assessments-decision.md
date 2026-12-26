# Independent novelty assessments and research decision

December 25, 2026. This note records the Gemini and Claude deep-research assessments requested after the [preliminary literature audit](novelty-audit-and-deep-research.md). The source reports were supplied separately; this note does not reproduce or redistribute them. The recommendation below is not a decision to delete the repository, alter the frozen protocol, or resume the study.

## Assessments

- Gemini: do not complete the original 128-history collection. A narrow redesign might support a distinct test of joint versus separate behavioral prediction marginals under ambiguous evidence. It proposed 8,832 core calls plus 360 positive-control calls and conditioned continuation on reading the closest papers in full.
- Claude: stop as a standalone paper, with a possible narrow short/workshop study. Its additional leads include Goodman et al. (2008), *A Rational Analysis of Rule-Based Concept Learning* (hypothesis sampling and simplicity priors), Si et al. (2023), *Measuring Inductive Biases of In-Context Learning with Underspecified Demonstrations* ([ACL Anthology](https://aclanthology.org/2023.acl-long.632/)), and Qiu et al. (2024), *Phenomenal Yet Puzzling* ([arXiv](https://arxiv.org/abs/2310.08559)). It proposed approximately 11,500 sampled calls and open-weight forward passes if the narrower question were pursued.

Neither assessment found a strong new standalone contribution. The reviews were separately obtained using the same study description and seed literature, so their agreement is not an independent verification of every cited claim. Gemini accessed portions of the closest ICLR 2027 submission; Claude could not access its primary text and relied on the preliminary audit for that comparison. Full-text overlap is still not settled. The additional bibliographic leads in this note were not independently audited in this pass.

## Offline verification of the moderator and response direction

Using the frozen 128-history bank in `icl_expand.py` and the 48 model-history rows in `results/expansion/batch-001/episodes.csv`, I enumerated allowed clauses and all pairs of clauses. For each distinct truth table, I retained the minimum literal count among representations in the allowed grammar (constants cost zero). SEND density is the truth-table count of SEND labels. No new model calls were made.

| Surviving rules | Histories | Model-history groups | Incompatible independent pairs | Within-probe retest disagreements | Incompatible joint diagnostic pairs |
|---|---:|---:|---:|---:|---:|
| Different minimum literal counts | 14 | 28 | 0/56 | 0/56 | 1/112 |
| Equal minimum literal counts | 10 | 20 | 17/40 | 9/40 | 0/80 |

For all 14 untied histories, the simpler rule has strictly more SEND labels in its complete truth table. In both independent repeats, both models match that simpler and more SEND-heavy rule on both diagnostic probes (56/56 independent pairs). Conversely, all 10 tied histories also have equal SEND densities for their two survivors. The first 24 histories completely confound these two properties. In the entire 128-history bank, 74 histories have different complexity and different density, 51 have equal complexity and equal density, and only three have equal complexity but different density. Among all 74 untied histories the simpler rule also has strictly greater SEND density. Thus completing the remaining frozen bank would not meaningfully separate simplicity preferences from SEND-density preferences.

The four stable incompatible groups (H009 Sonnet, H011 Opus, H017 Sonnet, H021 Sonnet) have `solo_send = 1`, `independent_compatible = 0` and `A_disagreement = 0`. Both pairs in each group must be SEND/SEND. All four assigned the target q1 and belong to the tied stratum. More generally, I enumerated the 16 possible binary label vectors for the two probes and two draws for each history-model group, retaining those matching `solo_send`, `independent_compatible`, `A_disagreement`, `adhere_A` and `independent_exact` for at least one possible reported-rule signature. The archived aggregates identify at least 11 SEND/SEND pairs among the 17 incompatible pairs. The six other pairs have unresolved direction using these constraints. It is incorrect to conclude that no HOLD/HOLD responses occurred without the original local response log. The 11 identifiable positives are not 11 independent histories.

After removing the four stable incompatible groups post hoc, both the independent pair incompatibility count and the within-probe retest disagreement count are 9/88. This equality agrees with an independently sampled fixed distribution over complementary rules, but does not prove that model or justify treating these excluded cases as errors. All of these results are retrospective and descriptive.

## Identification limitation

Let the two admissible rules be f and g. Because f and g agree on every observed labeled example, their pointwise union f OR g and intersection f AND g also fit the entire observed history. Since the diagnostic queries have opposite predictions under the two survivors, these alternative functions produce SEND/SEND and HOLD/HOLD respectively. They are outside the restricted grammar in these histories: if they belonged to it, there could not be exactly two surviving functions. A fixed out-of-class rule therefore explains the incompatible patterns without requiring per-query switching. A SEND-label preference provides a further plausible alternative.

Adding another query may falsify a particular proposed union or intersection model, but cannot in general establish query-dependent rule selection from finite behavioral marginals. At every input an unrestricted Boolean function can match the decisions, and a distribution over unrestricted evidence-consistent truth tables can match arbitrary prediction marginals on unseen inputs. Non-rejection of an expanded fixed-rule model also does not prove that the model does not switch rules. Thus the proposed third probe and larger sample sizes alone cannot settle the original mechanism question.

## Recommendation

Do not resume the 104 remaining histories. Do not authorize the 9,192-call or approximately 11,500-call redesigns solely to establish the current framing. The current data support descriptive patterns of ambiguity, rule text effects, and joint compatibility, but not a compelling independent paper about query-conditioned rule choice, rule-level consistency, or privileged self-knowledge. The most informative follow-up question, if a fundamentally stronger design or scientific motivation is identified later, is whether joint elicitation changes behavioral marginals compared with separate queries after accounting for label bias, execution error, and departures from the stated rule class.

Recommend preserving the work as a completed exploratory study and moving research effort to questions with a clearer potential contribution. This is an advisory verdict pending the researcher's decision. No frozen code, original checkpoint, or prior result was changed.
