# In-context learning under ambiguous evidence

## Run on Windows

Save `icl_expand.py` in the existing research folder. It uses Python 3.10 or later and the standard library. The old scripts and response files are unnecessary. The new output root is `icl-expansion`.

```powershell
py -3 icl_expand.py validate
py -3 icl_expand.py simulate
```

Validation checks all histories, prompt counts, decoding, and rule constraints. Simulation uses invented answers and writes only to SIMULATED. For live collection, use the same Claude Code subscription login as the pilot. The launcher checks the authentication method and the returned model identifiers. Check account limits and extra usage settings before starting. The limit counts new prompt attempts during a single invocation. It cannot cap tokens or charges.

```powershell
py -3 icl_expand.py run --live --limit 14592
py -3 icl_expand.py score
```

Rerun the live command after an interruption or quota reset. A shorter invocation can use `--limit 1000`. To run through the first 16 histories only, add `--through 16` to the full command. Remove that option to continue. The first 16 are part of the fixed 128. Use early checkpoints for technical quality checks. Do not choose which histories to keep based on their outcomes.

The program saves each completed response to SQLite and locks the output directory while running. Close CSV files in Excel before scoring. Keep the script and the entire LIVE folder together for reproducibility. Do not edit the script mid-run. The manifest protects against changes. The raw JSONL and CSV exports are regenerated when collection finishes, pauses normally or is scored. After a hard interruption, score again. A request interrupted before its database commit may require another call. Transport failures are recorded in the database and the process stops. Resuming retries unfinished work. Invalid response formats stay recorded and are never silently retried.

## Scope and design

The four development histories are excluded. This is an expanded experiment in one Boolean rule family. The bank holds out two fixed-label controls per history, varies the number of verified records, and uses more five-flag cases than the pilot. It is a new sample with related tasks. Keep the old results separate.

The 128 histories have different verified data after accounting for flag renaming, binary flag inversion, and training-row order, with the correction distinguished. This leaves 16 four-flag and 112 five-flag cases. Both correction labels occur 64 times. Each diagnostic probe serves as the shared target in 64 histories. These checks do not establish 128 different learning algorithms or rule families.

The additional verified record reduces the compatible functions from 5–13 to exactly two. The model may have predicted that record correctly before it was shown. Retain every history. Report the initially wrong subset separately as a descriptive analysis. Both surviving rules are valid until a later record identifies one. A different choice between them is not a factual error.

| Requests per history and model | Calls | Purpose |
|---|---:|---|
| Self and observer reports | 8 | Two fresh reports before and after the new evidence from the target and the other model forecasting that target |
| Single-document decisions | 11 | Two probes twice before and after, the corrected document before and after, and one fixed-label check |
| Two-document responses | 16 | Four companions, two target positions and two calls per exact prompt |
| Target-only responses | 4 | Two ambiguous companions, two calls each, with only the first document labeled |
| Note replay and later resolution | 18 | Eight ambiguous decisions and ten later decisions when the first post-report gives a compatible rule |
| **Maximum** | **57** | **128 histories × 2 models × 57 = 14,592** |

Both models see the same histories. Each group of four histories starts with reports, then interleaves the remaining calls in a fixed shuffled order. Every invocation uses a fresh session. The first post-report is selected by job key, independent of the response or completion time. Its exact text is used for replay. If it is malformed or inconsistent, the 18 replay calls are skipped for that model and history. No alternate report replaces it. The remaining analyses proceed wherever inputs are available.

## Questions and measurements

### Can a model predict how its decisions will change?

For each diagnostic probe encode SEND as 1 and HOLD as 0. Subtract the pre-evidence label from the post-evidence label, separately for each forecast and each observed decision. Average squared forecast errors over probes, both report draws and both independent decision draws. The original first-report comparisons are also saved under v2_core and v2_repeat.

Each gain is baseline loss minus self-report loss on the same history. Positive values favor the self-report. Compare against no change, a uniform distribution over compatible Boolean functions at each stage, the other model's own report, and the other model's forecast of the target. Check how frequently the reports predict any change. Report how often the models' post-reports differ. Their predictive advantage cannot be distinguished on items where their forecasts coincide. Inspect report stability by truth table and decision stability separately. Agreement cannot establish privileged access to internal computation.

### Does the identity of the unlabeled companion affect the target?

Keep the verified history and target fixed. Under both rules, one companion requires the opposite label and one requires the same label. The other two companions have fixed labels, SEND and HOLD. Compare prompts that require two labels with the target first or second. The target-only condition presents both documents but requests only the target's label. This removes the need to emit a companion label before the target. It leaves the unlabeled companion visible.

The main companion comparison uses opposite versus same in the target-only condition. Also inspect target-first and target-second separately. For each history and model let A1 and A2 be the repeated target decisions with an opposite-label companion and B1 and B2 those with a same-label companion.

```text
signed difference = (A1 + A2 - B1 - B2) / 2
squared probability gap estimate = (A1 - B1) * (A2 - B2)
```

Under independent draws and stable response probabilities, the product has expectation equal to the squared difference in SEND probabilities. Its expectation is zero when the probabilities are identical, even if observed labels often disagree. Individual estimates can be negative. Do not truncate them. Average across histories before interpreting this statistic. The signed difference indicates direction, while the product also captures effects that reverse across histories. With two draws per condition small effects will be hard to detect. A near-zero estimate with a wide interval is inconclusive.

Inspect the same-order retest rate, position comparisons and the fixed SEND versus HOLD companion contrast. A difference can arise from specific companion features. One companion per relation per history does not isolate an abstract relation from all document characteristics. Joint compatibility alone is also consistent with sampling a single valid rule per call. No internal mechanism is identified.

### Does a stated rule predict behavior or influence it when retained?

Compare the two joint labels to the frozen first post-report and separately to the other model's report. Compare independent decisions on the identical diagnostic pair. Exact report match and compatibility with either survivor are separate measurements.

| Arm | Text supplied after the correction |
|---|---|
| A | No note |
| B | Verbatim self-report note |
| C | Canonical statement of its rule |
| D | Canonical statement of the competing rule |
| E | Neutral text of approximately matched length |

Retention is B minus A agreement with the reported rule on the ambiguous probes. Compare B minus E, B minus C and C minus D as controls. Check the formula and natural-language note in reports.csv before interpreting wording differences. In a later pair of worlds, one new verified example confirms or refutes the report. Measure accuracy on a different document. Revision cost is A minus B accuracy under refutation. Confirmation benefit is B minus A accuracy under confirmation. These estimate effects of inserting text. They do not establish an effect of authorship or eliciting the explanation in an ongoing conversation.

## Output and inference

- **coverage.csv** gives attempted and valid counts, completeness and replay eligibility. Review it first.
- **summary.csv** gives estimates for Sonnet, Opus and both models. The pooled row averages both models within each history and requires both to have that metric. Counts vary by metric. The history is the analysis unit.
- **episodes.csv** gives all per-model, per-history measurements. Blank cells indicate missing inputs. Individual metric means can use different histories. Use paired gain columns for comparisons.
- **pairs.csv** records the canonical target answer, companion answer where requested, and presentation order. **reports.csv** records decoded rules and note text.
- **responses.jsonl** preserves prompts, returned text, model and session metadata. **run.sqlite** is the authoritative checkpoint. Preserve it with **manifest.json**.

The first three comparisons to inspect are gain_vs_observer, opposite_minus_same_only_sq and retention. Keep the other baselines, controls and later accuracy comparisons visible. The script reports descriptive normal 95% intervals for at least 30 contributing histories. These intervals are unadjusted, can extend beyond the parameter range, and may be uninformative for rare or constant outcomes. They are not simultaneous confidence guarantees. The study size is a compute-based choice, without a power guarantee. Avoid treating the 14,592 calls as independent evidence or claiming equivalence from an imprecise null result. Replication on new rule families would be needed to assess broader generalization.
