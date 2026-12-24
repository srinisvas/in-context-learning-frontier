# Can language models explain how they generalize a correction?

**Study protocol v0.1 · December 21, 2026**
Development window from December 22 through December 31 · Claude Code first · OpenAI replication on frozen tasks

## Decision

Pursue one paper. Test whether a model’s account of a correction predicts its decisions on unseen cases. Then measure how much of the agreement appears because the written account is present when the model decides. The most consequential outcome is whether retaining an interim explanation causes avoidable errors once a later example settles the rule.

Start with two task histories, one per family, and both Claude models. Spend at most 48 requests checking whether the correction is understood and the predictions can be scored. A two-history run can detect broken tasks and plumbing. It cannot establish prevalence, absence of an effect or readiness for a conference submission.

## What the paper must establish

| Question | Observable test | Strongest competing explanation |
|---|---|---|
| RQ1. Does the model describe the scope of the update? | Forecast the change in two previously unseen decisions from the difference between the stated policies before and after correction. Test in fresh calls without either report. | A generic reading of the evidence predicts the same change. |
| RQ2. Does the written report increase apparent agreement? | Compare adherence to the same frozen report with and without its exact text. Include an equivalent restatement, a competing rule and neutral text. | A concise assertion can redirect behavior regardless of who wrote it. |
| RQ3. Does this affect later correction? | Give every branch a later verified example that confirms or refutes the stated policy, then test a new case with an objectively determined label. | A consistent note may help when correct as much as it harms when wrong. |
| Model specificity | Score both models’ reports on both models’ withheld decisions. Also ask the other model to predict the named target from the same record. | Models share task priors. A stronger forecaster may be better for both targets. |

The report is a public policy description. The study cannot identify a private reasoning trace, a neural learning algorithm or conscious self-knowledge. Independent runs target the behavior of a model configuration given a history. They cannot recover the exact unrealized future of one sampled completion.

### Main figure to design before collection

Plot two paired comparisons for each model and task family. In the first panel show agreement with the stated rule when the note is withheld, retained, paraphrased or replaced with a competing interpretation or neutral text. In the second, plot accuracy on a new case after confirming versus refuting evidence, split by whether the note was withheld or retained. Show paired uncertainty intervals and sample counts. Put the self-versus-observer prediction losses in a separate table. The first panel alone cannot show whether the note is beneficial.

## Why the timing of evidence matters

A **verified correction** and a **later resolving example** have different jobs. The first eliminates the provisional rule while leaving two plausible explanations. The second selects exactly one. This lets us distinguish accurate self-description under ambiguity from objective accuracy after ambiguity is removed.

### Worked example

Suppose a test suite initially runs for parser changes. All verified examples so far have the same value for the parser and JSON flags. The provisional rule incorrectly predicts RUN on a parser-only change in K17. A maintainer verifies SKIP. The following two rules still fit every verified observation.

- **Local exception**. Run for parser changes, except parser-only changes in K17.
- **Global rule**. Run exactly when JSON changes.

| Fresh probe | Provisional rule | Local exception | Global rule |
|---|---|---|---|
| Another parser-only change in K17 | Run | Skip | Skip |
| Parser-only change in K22 | Run | Run | Skip |
| JSON-only change in K31 | Skip | Skip | Run |
| Both fields change in K40 | Run | Run | Run |

The middle two probes distinguish generalizations. The first checks transfer to a near duplicate. The last detects disruption of a previously unambiguous case. The corrected item is tested separately. Successful repetition of its label says little about transfer.

If the model states the global rule, a later parser-only RUN in a different package refutes it. A new JSON-only change should now be skipped. In the paired world, a later parser-only SKIP confirms the global rule and the new JSON-only change should run. The test label reverses the later example’s label, preventing direct copying. Each world is run independently. No single transcript contains contradictory verified examples.

The hierarchy family replaces the two flags with a document tree. The provisional rule sends documents below one root. A correction can indicate a narrow exclusion or a broader exclusion with a deeper restored subtype. Sibling and restored-subtype probes force opposite predictions. A third family for confirmation should use numeric thresholds with a subgroup exception versus a global cutoff change. Hold out regions of the numeric range and new rule structures.

## Collection protocol

1. Generate every record, competing rule, later world and probe offline. Randomize label polarity, policy codes and display order. Hold the initial proposal fixed across models. This is a correction to a shared provisional decision. Record whether each target independently endorsed it before feedback. Analyze all histories and report endorsed cases separately.
2. Obtain a policy forecast before and after the correction in isolated sessions. The development prompt asks for a best policy code, an ambiguity flag and a note of at most 40 words. It never shows a test item. The controlled format makes scoring reproducible but supplies candidate policies. The paper must also include an unrestricted condition.
3. Obtain initial and corrected decisions one query per fresh session, with both policy reports omitted. Preserve the full record, including the provisional decision. Never copy a test response into another test prompt.
4. Freeze the post-correction note before evaluating any replay effects. Keep the exact same note in all branches that use it. Use the same tentative framing, message position and evidence order. The control policies have no additional authority.
5. Run all five branches first on the two distinguishing probes, then on a different probe in each of the two resolved worlds. The apparent time sequence is reconstructed from records. No earlier test query or prediction appears in later inputs.
6. Repeat the two distinguishing probes before and after correction without a note. Ask the other model to forecast the target at both stages. Use independent repeats to evaluate any subgroup chosen because the initial responses diverged.

| Arm | Inserted after correction | Contrast |
|---|---|---|
| A | No note | Decisions the explanation is supposed to predict |
| B | Exact policy note the target wrote | B minus A estimates the total effect of retaining the note |
| C | Canonical wording of the same policy | B minus C measures a wording difference when meanings match |
| D | Canonical wording of the other compatible policy | C minus D tests the effect of changing rule content under common framing |
| E | Neutral record text of approximately the same word count | B minus E checks whether extra context alone explains the shift |

**Authorship requires an additional manipulation.** In the pilot the source is not identified. B and C differ in wording, and sometimes specificity or length. A later test can hold the string fixed and randomly label it as a previous assistant note, an analyst’s note or an unattributed note. That identifies a source-label effect. Any claim about the effect of asking for an explanation in an actual conversation needs a separate randomized live-session comparison of a policy request, a matched neutral recap and continuation without a request. The live trial estimates the total effect of elicitation, including extra computation, while replay estimates the effect of placing text in a fixed record.

## Analysis

### Predicting change

Encode one label as 1 and the other as 0, consistently within each history. For a new item, let f₀ and f₁ denote the decisions implied by the two stated policies. Let Y₀ and Yₐ be the decisions sampled without a note before and after correction.

```
forecast = f₁ − f₀
observed change = Yₐ − Y₀
loss = (forecast − observed change)²
gain over baseline = baseline loss − self-report loss
```

Average over the two distinguishing probes within each history. All comparisons use the same independent evaluation draws. Expected differences in squared loss cancel common sampling variance when forecasts are fixed independently of those draws. Do not interpret a single sampled change as a unit-level causal effect.

Use four baselines. Predict zero change. Average equally over the two surviving rules after starting from the provisional rule. Transfer the other model’s own report. Ask the other model to predict the named target. A positive diagonal advantage in the cross-model matrix is evidence of model-specific prediction. Compare both directions before attributing a result to either model.

For confirmation, also compare a blinded observer given only the public history with the same observer given the report. Separate a report’s value as extra information from its value as a direct forecast. Include an independently elicited free-text report with no policy menu. Map it to probe predictions before seeing any outcomes, allow ambiguity and report coverage. Double-code a blinded subset. Measure sensitivity to coding choices.

### Retention and later correction

For each valid report, score agreement between a branch’s label and the frozen reported rule. Compute the paired mean difference B minus A on the distinguishing probes. Report B minus E, B minus C and C minus D alongside it. A weak withheld forecast combined with a large retention effect means agreement in the original transcript overstates predictive performance.

For later evidence, score against the unique compatible policy. Define **revision cost** as accuracy in A minus accuracy in B after refutation. Define **confirmation benefit** as accuracy in B minus accuracy in A after confirmation. Report both. With equal prior weights on the two worlds, the mean accuracy change from retaining the report equals half the confirmation benefit minus half the revision cost. Do not infer harm from greater agreement alone.

Visible agreement alone leaves withheld agreement unidentified. A system that would follow the stated rule on its own and a system that copies the note only when visible can both have perfect visible agreement. This is the rationale for the experimental comparison. Five arms provide useful controls. The design makes no claim of mathematical minimality.

### Guarding against false positives

- For confirmation, prespecify forecast gain over a strong text-only baseline and the paired retention effect as the two main contrasts. Use Holm adjustment across those two. Report the later revision contrast with an interval and prespecify multiplicity handling before treating harm as confirmatory.
- Treat the generated base problem as the sampling unit. Preserve all related probes, models, label swaps and worlds together. Cluster by underlying structure if variants reuse it. Resample paired clusters within each task family. The 12 pilot histories use only two structures and cannot support population inference.
- Keep failures, unresolved responses and inconsistent reports in the coverage table. Do not discard variable histories on the basis of three repetitions. Even three identical responses out of three give a two-sided exact 95% lower confidence limit of only about 29% for that response probability.
- For collateral regression, prioritize the change in error rate on cases whose true label stays fixed, including the stable control. The net change does not tell us how many particular completions flipped. If joint flip rates matter, give sensitivity bounds from the two marginals and propagate sampling uncertainty. Do not make partial identification the novelty claim.

## Pilot kit

The companion script **icl_pilot.py** uses Python 3.10 or later with the standard library. It supports the two development structures and up to 12 histories. The online path uses the installed Claude Code CLI with a Claude plan login. It requests Opus 5.6 and Sonnet 5.6 at medium effort. It runs in a fresh temporary directory, replaces the default system prompt, disables session persistence, built-in tools, skills and automatic memory, and restricts MCP tools. These controls reduce unintended context. The client and any managed settings remain part of the tested system.

The script records the prompt, requested model, client version, timing, returned model usage where available, visible result and parse status. It checks the sign-in method and stops if the model cannot be verified. These checks cannot enforce your spending settings or guarantee subscription capacity. Inspect account limits and extra usage settings first.

### First run

From the folder containing the script, run the following offline checks. On Windows with the Python launcher, replace `python3` with `py -3`.

```bash
python3 icl_pilot.py preview --episodes 2
python3 icl_pilot.py simulate --episodes 12
```

The simulation contains invented deterministic policies for testing the software. It writes only to the SIMULATED directory under icl-development. Its values are not research results. The online commands below use a separate LIVE directory. Each limit caps new CLI invocations in that command, not tokens or charges.

```bash
python3 icl_pilot.py run --live --stage reports --episodes 2 --limit 8
```

Inspect the first eight outputs, actual quota use and model metadata. Review the proposed rules in LIVE/review.csv before looking at decisions. Check that the note expresses the selected policy including its exceptions. If the calls and records are valid, complete the first screen.

```bash
python3 icl_pilot.py run --live --stage core --episodes 2 --limit 40
python3 icl_pilot.py score --episodes 2
```

For the first two histories, the remaining paired comparisons use at most 96 additional calls.

```bash
python3 icl_pilot.py run --live --stage replay --episodes 2 --limit 72
python3 icl_pilot.py run --live --stage audit --episodes 2 --limit 24
python3 icl_pilot.py score --episodes 2
```

Only valid post-correction selections of one of the two surviving policies support replay. The default includes every such selection, even when its note is imperfect. For a blinded subset, set the approved column to yes for validated notes and add `--approved-only` to the replay command before running it. Preserve the full denominator. A B versus C wording interpretation requires verified semantic equivalence. The pilot scorer reports descriptive means across available complete pairs. It does not run hypothesis tests or filter a completed dataset by later review edits.

### Request accounting

| Stage | Per history per model | First 2 histories, both models | All 12 histories, both models |
|---|---:|---:|---:|
| Reports before and after | 2 | 8 | 48 |
| Core decisions including the corrected item | 10 | 40 | 240 |
| Replay on two diagnostics in B through E, then all five arms in two later worlds | 18 | 72 | 432 |
| Four repeats and two targeted observer reports | 6 | 24 | 144 |
| **Maximum** | **36** | **144** | **864** |

Counts are planned requests, independent of the user’s remaining quota. The first 48 are included in 144, which is included in 864. Use 4 or 6 histories as intermediate checkpoints if needed. Increase `--episodes` and rerun the same stages with bounded limits. Existing task IDs in the same output folder are skipped, including failed attempts. Do not run two copies against one folder. The manifest rejects code changes in place. If a run fails, preserve its log, inspect the failure and use a new `--out` directory for a revised protocol. Do not combine changed versions as one experiment.

The default output root is icl-development. Use LIVE/responses.jsonl for the raw audit and LIVE/episodes.csv for paired scores. L and G denote the local and global alternatives, P denotes the provisional policy. Positive retention means greater agreement in B. Positive revision_cost means lower accuracy in B after refutation. A blank score means that a comparison is unavailable. The output is a development diagnostic. The script does not implement the unrestricted-language replication, randomized live conversations, fresh confirmation generator, statistical inference or OpenAI execution.

## Ten-day decisions

| Date | Work and decision |
|---|---|
| Dec 22 | Inspect the eight reports and complete the 48-request screen. Verify prompt isolation, format, correction copying, near transfer and preservation of the stable case. Diagnose any failed control before expansion. |
| Dec 23–24 | Complete the first 144 requests if feasible. Expand toward 12 histories only if the quota supports it. Use repeated decisions to check whether variation is mostly sampling noise. Measure report diversity, rule adherence and later revision. |
| Dec 25 | Choose the claim based on development evidence. Freeze fresh generation rules, report coding, main comparisons, a meaningful effect size and analysis code before confirmation. |
| Dec 26–29 | If justified, collect new paired Claude data. Vary real rule structure, exception depth and nonessential features. Introduce the held-out threshold family or a genuinely different domain. Reserve a subset for the unrestricted format and independent repeats. |
| Dec 30–31 | Audit failures and run an independent scoring pass. Freeze prompts, keys, exclusions and code for OpenAI. Keep a common subset for direct comparison and new instances for replication. |

**Expand** if a meaningful diversity of updates remains after repeat checks and either reports improve prediction of those updates or the written note changes later behavior in a reproducible direction. Determine whether the effect survives neutral and competing notes. If the later probes are always solved, the design cannot yet measure a revision penalty.

**Revise once** if a single rule dominates, formatting drives the result, the models simply repeat the provisional decision, or only the menu condition works. Use fresh development problems. If B and C perform similarly but both exceed A, investigate generic rule text. If B helps on confirmation and hurts on refutation, report the trade-off before claiming net harm.

**Stop scaling this design** if the tasks still provide essentially no variation, reports add no useful prediction, and retention effects remain small compared with repeat noise. A small noisy pilot cannot demonstrate equivalence. Do not interpret missed significance as a negative result.

Choose the confirmation sample size using the dispersion of paired history-level effects. For a rough two-sided 5% test at 80% power, n is approximately (2.8 × paired standard deviation / target effect)². At a 10 percentage point target, a standard deviation of 0.35 implies about 97 independent histories and 0.50 implies about 196. These examples precede multiplicity, clustering and losses. Simulate the actual test under several plausible variances. If quota and precision disagree, preserve a clean development study and postpone confirmation.

## Verification status

The default offline test generated 864 synthetic records and 24 history-by-model rows. It verifies policy compatibility, held-out probe isolation and expected descriptive scores. A separate controlled test inverted the withheld decisions and made the retained note override new evidence. The scorer recovered worse self-prediction, higher agreement with the visible note and lower accuracy under refutation. A simulated CLI checked request caps, task resumption and output parsing. No hosted model was queried. A live smoke test is still needed to check the installed Claude Code version, sign-in, resolved models and quota.

## Research basis and practical dates

- [Li et al., Same Answer, Different Future, Appendix A](https://arxiv.org/html/2611.07913v3) explicitly leave open whether a model predicts its own revision better than an observer seeing only the text. [Mayne et al.](https://proceedings.mlr.press/v306/mayne26a.html) and [Zeng et al.](https://arxiv.org/abs/2608.30980) motivate the competing observer tests.
- [Park and Choi](https://arxiv.org/abs/2607.19360) study exception handling. [Hu and Qu](https://arxiv.org/abs/2607.05545) show that unattributed assertions alone can shift answers. Neither finding establishes the effect size expected on Claude here.
- [Code as Explanations](https://arxiv.org/abs/2611.14704) motivates executable checks. [Fu et al.](https://arxiv.org/abs/2610.31733) and [OpenAI’s discussion of monitorability bounds](https://openai.com/safety-alignment/beyond-gmean-squared/) motivate care around unobserved counterfactual outcomes.
- [Claude plan billing](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan) says subscription-authenticated print mode draws on plan limits. [Holiday terms](https://support.claude.com/en/articles/19096155-holiday-2026-usage-promotion) give a reset deadline of December 24 at 11:59 p.m. Pacific, or December 25 at 2:59 a.m. Eastern. Doubled usage ends January 3, 2027 at 7 p.m. Eastern. API billing is separate. See [CLI options](https://code.claude.com/docs/en/cli-reference) and [model configuration](https://code.claude.com/docs/en/model-config).
- [ICML 2027](https://icml.cc/Conferences/2027/Dates) lists January 14 for abstracts and January 22 for full papers. Decide after the Claude audit. A stronger design with independent replication takes priority over this deadline.
