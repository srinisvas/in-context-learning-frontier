# Which example should an agent keep for a future update?

This exploratory study asks Claude to select the last record to pass to a teammate. The teammate will later receive a verified record whose identity and label are unknown at selection time. We test whether Claude chooses the record that preserves what can be inferred after any one such update. A Python program checks the choice against the stated rule family. There is no model acting as a judge.

## Run from the repository root

Use Python 3.10 or later. The first command requires no Claude account. The live commands reuse the expansion study's Claude Code subscription checks, model IDs, disabled tools and separate prompts. Check your available plan usage and any extra usage settings first. There is no API fallback.

```powershell
py -3 -m tools.handoff check
py -3 -m tools.handoff run --live --through 8
py -3 -m tools.handoff score
```

The first stage collects up to 64 replies. After reviewing it, the following command extends the same run to 192 replies in total.

```powershell
py -3 -m tools.handoff run --live --through 24
```

Each successful call is committed to the ignored local file `outputs/handoff/LIVE/run.sqlite`. Repeat the same command after a CLI error. Failed or interrupted invocations can consume usage without producing stored replies. The runner keeps malformed replies and skips stored keys. The original expansion outputs are untouched.

## Construction

For each history we include the initial verified examples and the additional verified record. Exactly two distinct Boolean functions fit. A label is determined if all fitting functions agree, and ambiguous otherwise. The benchmark compares sets of possible labels, without assigning probabilities to rules.

1. Enumerate all subsets. Find the fewest records that retain precisely those two functions.
2. Swap one retained record for an omitted record of the same label. Keep swaps for which every input absent from the original history retains exactly the same possible labels. At least one valid future observation must leave a different set of possible labels on a second unseen input. Check this by constructing a specific pair of inputs and labels from the truth tables.
3. Of 128 histories, 114 allow this swap. Exclude H001 through H024 because they appeared in the earlier live batch. Of the remaining 91 eligible histories, 26 permit a swap where the two candidate records have identical summed Hamming distances to the common SEND examples and identical summed distances to the common HOLD examples. An earlier unmatched design made distance a strong cue.
4. Select 24 histories, preferring smaller differences in nearest distance within each label. Break ties by seeded shuffle. Fifteen cases also match both nearest distances. Report those separately. All choices precede model responses.

For example, in H074 both eight-record options preserve the possible labels for every unseen input in the original 16-record history. After learning that 00001 is HOLD, the original history and the correct option force 00100 to HOLD. The other option still allows SEND. The model never sees this particular future in the prompt.

## Interpretation

For each history, ask both Sonnet and Opus with the records alone and with a complete list of distinct rules fitting the shared records. Reverse A and B in separate sessions. The two orders share a history. A robust success requires the correct record in both orders. A fixed letter preference scores zero. Two independent fair guesses would succeed on both orders with probability 0.25. Invalid pairs count as failures and are reported separately.

Compare gains and losses in robust successes within the same histories for each model. Eight histories check feasibility. Review invalid replies, order sensitivity and whether the assisted task is tractable. If neither model can use the supplied rules, inspect the task before scaling. If both models are already at ceiling in both conditions, additional repetitions of this design have little value. The 24-history results are exploratory, including the initial eight.

An improvement with the supplied list shows that making possible rules explicit helps selection. It cannot identify internal reasoning. The correct option always leaves fewer rules, so counting survivors can solve this pilot. A stronger follow-up would require matched counts over a restricted future query set and a second task family. Success here alone does not establish that Claude anticipates future updates, creates good free-form summaries, or improves a real teammate's performance.

## Closely related work

- [Same Answer, Different Future](https://arxiv.org/abs/2611.07913) compares updating after different ways of establishing matching predictions.
- [KEEP-Bench](https://arxiv.org/abs/2610.26827) evaluates evidence preservation under compression.
- [WhenLoss](https://arxiv.org/abs/2605.24579) examines memory writing and retrieval failures.

The narrower question here concerns an agent's prospective choice between two verifiably equivalent options for current single-input queries. These references are a preliminary check. Novelty remains open.
