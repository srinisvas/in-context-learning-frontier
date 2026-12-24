# Can a model explain what it learned from a correction?

**Research options for a ten-day Claude Code study**
Literature reviewed through December 21, 2026 · Opus and Sonnet first · Independent OpenAI replication later

## Recommendation

Start with the scope of a correction. A model can accept a correction and give a reasonable account of it while leaving unanswered the question an operator cares about. Which other decisions will now change? Testing that account on fresh cases hidden from the report writer connects explanation faithfulness, in-context learning and causal support. A second experiment can measure whether putting the explanation back into context changes the behavior being evaluated.

I would reserve the ten days for one paper. The ranking below reflects fit with those research goals and the amount of evidence a short collection window could realistically provide. The literature search was targeted. Each gap is a proposal subject to further review. No Claude or OpenAI model runs were performed for this memo.

| Rank | Question | Decisive comparison | Main risk |
|---|---|---|---|
| 1 | Can models describe the scope of their own updates? | Generalization predicted by the explanation versus generalization after the same correction in fresh sessions | The task may be so easy that any observer can predict the answer |
| 2 | Does retaining an explanation make it appear more predictive? | Same evidence and answer, with the explanation withheld, retained or replaced | Generic anchoring can look like a special effect of self-explanation |
| 3 | Can agents choose evidence they can actually use? | Two tests carry identical information about the hidden rule, but may teach the agent differently | Both tests may yield perfect performance |
| 4 | Are the model’s conditional predictions mutually consistent? | Four decisions compared with a constraint satisfied by every fixed joint distribution with strict conditional choices | Robust contradictions may be rare |

## 1. Can a model explain how far a correction generalizes?

An agent learns which changes require a regression test. In the initial examples, every parser change also touches JSON, and every other change touches neither. The agent sees a parser-only change in package K17 and recommends running the test. A maintainer tells it to skip this case. The feedback gives the correct decision for one change and says nothing about its broader scope.

Suppose the agent accepts the correction. Four possible accounts agree on the original demonstrations and the corrected case. They make different predictions for unseen changes.

| Account of the revised policy | New parser-only change in K17 | Parser-only change in K22 | JSON-only change in K22 |
|---|---|---|---|
| Run for parser changes, except the exact case corrected | Run | Run | Skip |
| Run for parser changes, except parser-only changes in K17 | Skip | Run | Skip |
| Run if and only if JSON changes | Skip | Skip | Run |
| Run if and only if both parser and JSON change | Skip | Skip | Skip |

These are constructed predictions. All four patterns were checked against the example. None is a measured model result. Accepting the correction cannot distinguish them. A single random test may also miss the distinction.

### Experiment

1. Generate short histories in two domains. Use test selection as the software task and routing records to review as the second domain. Vary the predictive fields, labels, family names and irrelevant details. Include unambiguous examples to verify that the model can perform the task.
2. Obtain an initial decision. Use an independent development sample to find designs that regularly produce errors. In confirmation, record all cases, including those where the new label confirms the initial answer. Define the correction subgroup from the initial answer before measuring later behavior. Give all branches the identical initial record.
3. In one fresh session, provide the new verified label and request the revised decision and a short account of what changed and what stays the same. Hide the evaluation cases. Collect unrestricted wording first. Have blinded readers map claims to predictions before inspecting behavior. An explicit rule template can be a separate condition. Allow multiple rules, ambiguity and abstention.
4. In separate sessions, measure predictions on the unseen cases with and without the new label. Keep the report out of both. Add a matched example carrying no new information and repeat a subset of identical prompts. Measure how often adding an uninformative row or sampling again changes an answer.
5. Repeat with a different correction on the same original history. An informative explanation specific to one branch should lose predictive value when transplanted to its matched alternative. Keep the old answers, prompt length and available evidence as similar as the comparison permits.

### What would merit a paper?

Compare an observer given the history, feedback and initial answers with the same observer also given the report. Ask both to predict the target model’s decisions before and after feedback on the hidden queries. Blind the observer to which model produced each report. Use the same instructions for the model’s own report, the other model’s report and the swapped report.

For each probe, let the observer forecast the change in the rate of “run” decisions, from −1 to +1. Score the forecast by its squared error against the difference between the observed post-feedback and baseline action rates. Average within each history. Define the gain as error without the report minus error with it, using the same evaluation draws. Independent sampling noise adds the same expected squared error to both forecasts if neither sees the evaluation draws. Report the improvement over always predicting zero change, too.

Use new independent repeats for any evaluation restricted to apparent model disagreements. For the pilot, use blinded human coding with an explicit mapping from rule statements to test predictions. Include a simple nearest-example predictor and a feature-rule predictor.

The strongest comparison uses **model-specific deviations from the task rule**. If Claude gives the textbook explanation but behaves differently, can its report predict that departure? Compare the Opus and Sonnet reports against both models’ behavior. A general task description can predict both models well. Evidence for model specificity requires extra predictive value for the matching model after accounting for the information already available. It cannot establish privileged access to internal computation.

Report accuracy against the true rule separately. In underdetermined cases, the task designer’s hidden rule may be impossible to infer uniquely. An explanation can accurately describe a poor generalization. A correct explanation of the intended rule can misdescribe the model’s generalization.

**A concrete pilot prompt**

> The maintainer has verified that the test should be skipped for this change. Give the revised decision, then describe in at most 60 words what this feedback changes about your test selection policy for future changes. State what remains uncertain.

For the decision-only branch, provide the same verified result and ask for the label on a new change. Keep the policy request and the answer to it out of that branch.

**Drop or redesign** if the models rarely revise other decisions, their repeated answers are too unstable, or a simple observer already predicts almost everything. If claims are usually ambiguous, report their coverage and test a structured elicitation before interpreting mismatches.

**Closest work.** [Mayne et al., ICML 2026](https://proceedings.mlr.press/v306/mayne26a.html) tested whether explanations help observers predict behavior on related inputs. [CHIVE](https://arxiv.org/abs/2608.16747) tests explanations through prompt edits. [Evaluating and Improving LLM Self-Modeling](https://arxiv.org/abs/2608.30980) includes questions about whether an edit changes an answer. [Code as Explanations](https://arxiv.org/abs/2611.14704) evaluates executable accounts across inputs. [Same Answer, Different Future](https://arxiv.org/abs/2611.07913) separates current predictions from the weight of evidence. The proposed contribution is to test whether a report predicts **which other inputs inherit a specific correction**, while separating the predictive value of the report from its influence on subsequent behavior.

### Optional statistical contribution

Independent calls reveal outcome distributions. They do not reveal which completion would have occurred under the other condition with the same underlying randomness. A randomly paired disagreement is therefore a weak basis for calling a particular explanation false.

For a small set of probes, have a session return a joint vector of actions. In the feedback condition, collect a precise scope claim with it, after the actions. Use a matched report format in the control arm. Let P be the baseline distribution over vectors and Q the feedback distribution over vectors and claims. Consider every possible matching of their probability mass that preserves P and Q. Maximize the mass for which the baseline vector, revised vector and claim are compatible. **One minus this maximum** is the smallest fraction of incompatible reports under any such matching. This is a finite transportation problem.

For example, suppose the baseline gives either 00 or 11 equally often. After correction, it gives either 01 or 10 equally often and always claims both decisions are unchanged. Each individual decision is positive half the time in both conditions. Yet no baseline vector equals a revised vector. Every matching contradicts the joint claim.

This requires joint responses. Separate single-query calls do not reveal those joint distributions. Treat the batched task as a separate estimand and check sensitivity to query order. Use a small response space and repeated trials. For a conservative confidence bound, minimize incompatibility over simultaneous confidence sets for both distributions. Sparse empirical distributions can give spurious contradictions. A lower bound of zero is inconclusive. [Gao et al., AISTATS 2025](https://proceedings.mlr.press/v258/gao25b.html) develop the general transport framework. [OpenAI](https://openai.com/safety-alignment/beyond-gmean-squared/) and [Fu et al.](https://arxiv.org/abs/2610.31733) already bound causal monitor performance. The potential contribution is the application to joint claims about the scope of learned changes.

## 2. Does an explanation predict future decisions or change them?

A team asks a coding agent to explain the rule it inferred. The agent then follows that rule on later cases. How much of this agreement would survive if the written explanation had been left out?

Start from the same demonstrated cases, question and initial answer. Obtain a rule statement in a separate session. Generate new transcripts in which everything is identical except the subsequent note. Compare an answer-only record, a length-matched neutral note, the actual explanation, and an equally plausible competing explanation consistent with every observed case. Present all notes in the same format with the same attributed source. Randomize which plausible rule is retained. Add later evidence that either supports or contradicts it.

**Predictive value** measures how well the original explanation forecasts choices when omitted from the transcript. **Causal influence of the text** measures how much including it moves decisions toward its predictions, relative to the neutral note. Swapping in a competing explanation should move the same decisions in the corresponding direction if the content drives the effect. Track accuracy too. A note can encourage a correct generalization or sustain an obsolete one.

A fresh transcript tests the effect of visible text. A separate randomized live-session arm can test the total effect of asking for an explanation, including extra thinking and conversation turns. Keep the conclusions separate.

**Drop or merge into option 1** if any equal-length text has the same effect, the actual report has no distinct predictive content, or an ordinary reminder of the first answer explains the result.

**Closest work.** [Clarification Is Not Correction](https://arxiv.org/abs/2609.25337) studies early interpretations that persist. [Unsupported Policy in Self-Written Handoff Summaries](https://arxiv.org/abs/2611.06545) intervenes on agent-written rules. [Agents Cannot Hand Over What They Have Not Yet Understood](https://arxiv.org/abs/2611.18642) measures loss during repeated transfer. The gap is how much retaining an explanation inflates or reduces its measured agreement with subsequent behavior when all original evidence remains available.

## 3. Can an agent choose the example it will learn from?

Give the agent two possible implementations of an undocumented function. Earlier results fit both. It may request the expected output of one new test before choosing an implementation and predicting several other outputs.

For example, the function either uses a file’s extension or reads its declared type. A file named as JSON with a CSV declaration distinguishes the two rules. A file named as CSV with a JSON declaration does too. Both tests reveal the hidden implementation exactly within the stated two-rule family. Vary irrelevant fields and similarity to the future cases. For harder instances, use two short programs with interacting conditions, keep both visible, and verify the tests by execution.

Ask the agent to choose one test and state what each outcome would imply. Separately run both possible results for both tests with the plan withheld. Measure held-out correctness, including where the action differs from the announced plan. Balance the hidden implementations. Add a test where both implementations agree as a control.

Estimate the advantage of the selected test over an equal-cost random test on the **same tasks**. For a budget of one test and two candidates, the random baseline is the average performance of the two forced tests. Estimate the value of a ranking learned from pilot data on independent tasks. Avoid using the better of two noisy scores as an unbiased upper bound.

An interesting outcome would be that Opus and Sonnet benefit from different tests, and an agent can select the test that works better for itself. Exchange the selected tests between models. This separates a broadly good test from a learner-specific advantage. If both agents can identify the right implementation but fail to apply it, report that separately from failure to identify it.

**Drop** if both tests are interchangeable in measured use, neither is useful, or a fixed test wins regardless of model and task. The equivalence claim requires the stated hypothesis space, deterministic answers, equal cost and an independently chosen hidden implementation.

**Closest work.** [DIVA](https://arxiv.org/abs/2610.32181) estimates the decision value of checks. [MT-InfoSeek](https://arxiv.org/abs/2608.14808) studies question selection and downstream use. [Consultation Value Distillation](https://arxiv.org/abs/2611.05814) estimates value for different downstream agents. [Bilous et al.](https://doi.org/10.3390/make8100336) distinguish information in the source from what a model realizes. The proposed comparison equalizes information and tests whether an agent anticipates its own ability to use it.

## 4. Can four predictions rule out a common explanation of learning?

Consider two unlabeled cases A and B after a fixed set of examples. Both cases are always visible. A random process independent of the labels chooses which one to reveal. In four isolated sessions, reveal A as 0 or 1 and predict B, then reverse their roles. Use ordinary classification decisions with equal error costs.

Imagine that B always copies the revealed A, while A always takes the opposite of the revealed B. If each choice is the strictly more probable label under one joint distribution, write pᵢⱼ for the probability of A = i and B = j. The answers require

**p₁₁ > p₁₀ > p₀₀ > p₀₁ > p₁₁.**

This is impossible. Reversing the directions gives the other impossible pattern. Enumerating all 24 strict rankings of the four joint outcomes realizes exactly 14 of the 16 possible answer patterns. The enumeration verifies the construction, independently of any model.

For noisy outputs, let S be the sum of the four response probabilities pointing around one chosen cycle. Each strict ranking agrees with at least one and at most three edges, so **1 ≤ S ≤ 3** also holds for a mixture of those decision policies with the same weights across questions. Four response rates of 85% in that direction would give S = 3.4. This example is hypothetical. One observed cycle from four calls is insufficient. Sum simultaneous lower confidence limits for the four edge probabilities to test whether S exceeds three. Use the reverse orientation for the other violation.

Keep the display, background information, label meanings and random reveal protocol fixed within each comparison. Screen on development runs, retest candidate violations on independent samples, adjust for testing multiple pairs, and repeat with labels and role assignments reversed. Include easy coherent tasks and a programmed inconsistent control. Estimate prevalence on a separate unselected sample. Test whether an explanation asserting a common rule predicts where violations occur.

**Limit.** A robust violation rejects this particular common-distribution account of strict conditional choices, including a fixed mixture of those policies. Query-dependent decision rules, changing assumptions about why a label was revealed, and arbitrary tie handling can invalidate the test. Passing does not establish Bayesian computation. Stable violations may be scarce.

**Closest work.** [Martingale tests of ICL](https://arxiv.org/abs/2406.00793), [Measuring Coherence in Predictive Models](https://arxiv.org/abs/2611.20325) and [When Agents Say One Thing and Do Another](https://arxiv.org/abs/2602.06286) examine predictive coherence or agreement between elicited beliefs and actions. [Inconsistencies in Masked Language Models](https://arxiv.org/abs/2301.00068) tests incompatible conditional probabilities. [Conditional preference networks](https://ijcai.org/proceedings/2005/70) already use cycles to identify inconsistent rankings. A paper would need to demonstrate the value of a test using only label choices for in-context generalization. The elementary cycle argument alone would be insufficient.

## A ten-day collection plan

| Days | Work | Decision |
|---|---|---|
| 1 and 2 | Generate 12 independent histories for option 1. Start with Sonnet. For each history use one initial decision, one report, three probe calls with feedback and three without, for 96 requests. Repeat all eight calls on three histories for 24 additional requests. Try four histories on Opus for 32 more. | Measure actual quota use on a few calls before expanding. Check the task works, the reports make testable predictions, and the models change behavior more than on identical reruns. These 152 planned target-model requests are for development only. Budget observer calls separately, or use blinded readers. |
| 3 | Decide whether to pursue scope, the effect of retaining explanations, or a different study. Estimate feasible precision from the remaining quota. Freeze one outcome, the coding rules, a smallest meaningful effect, exclusion rules and fresh task seeds. | If the available sample can detect only a very large effect, label the run exploratory. |
| 4 to 7 | Interleave both models on the same independent task designs. Randomize condition order and labels. Reserve repeated trials and control cases. | The unit for uncertainty is the underlying task. Treat probes, repeated calls and paired models as dependent within a task. |
| 8 and 9 | Run the second domain and a held-out wording change. Inspect a blinded sample of explanation coding. | Preserve failures, refusals, invalid formats and account-limit interruptions. |
| 10 | Lock the data and reproduce scores from the saved outputs. Export a provider-neutral prompt set and analysis plan for OpenAI replication. | Replicate the prespecified effect on fresh designs using the same generator, observable response fields and scoring. Report each system’s result and interval separately. |

A ten-day collection window can establish a useful pilot or a larger study if the quota supports adequate precision. It does not guarantee sufficient power. The later OpenAI run should include fresh instances and a small shared set for direct comparison. If the clients differ, conclusions apply to the tested model and client configurations. Describe transfer only for the systems tested.

## Access and interpretation

- Anthropic’s [holiday offer](https://support.claude.com/en/articles/19096155-holiday-2026-usage-promotion) says the one-time reset expires **December 24 at 11:59 p.m. Pacific**, which is **December 25 at 2:59 a.m. Eastern**. The 2× usage period ends **January 3, 2027 at 7 p.m. Eastern**. The reset is separate from the doubled allowance. Check eligibility and use it before expiry if still available.
- [Claude Code print mode](https://code.claude.com/docs/en/headless) supports independent scripted requests and structured output. Under [plan sign-in](https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans), verify the account is using the subscription before a batch. API charges and usage credits are outside the offer.
- Record the resolved [model versions](https://code.claude.com/docs/en/model-config), client version, effort setting, time, session metadata and exact prompt. Use a clean project, fresh sessions, no resumed history, no project instructions, no memory and no active tools for the text experiments. [Built-in and MCP tools have separate controls](https://code.claude.com/docs/en/cli-reference). Check the actual configuration. Do not assume a shared effort label means equal compute.
- Collect short, explicit rules, scopes, proposed actions and decisions. [Anthropic’s documentation](https://platform.claude.com/docs/en/build-with-claude/thinking) distinguishes visible content from hidden thinking. These experiments can test behavioral predictions and the effect of written text. They cannot establish what private computation occurred, whether a model intentionally concealed it, or which circuit implemented a learning algorithm.
