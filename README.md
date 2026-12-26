# In-context learning in frontier language models

When a correction leaves more than one rule consistent with the evidence, what determines how a model generalizes it? We test whether a model can predict its own new decisions, whether nearby examples change them, and whether retaining a written explanation affects later decisions.

This repository tracks behavioral experiments with Claude Sonnet and Opus through Claude Code. The experiments use fresh sessions and visible model outputs. They do not measure internal activations.

**Study status · December 25, 2026**
The expanded exploratory study completed 24 histories and 2,736 requests. The remaining 104 histories are unrun. Joint rule compatibility and the effect of supplying a rule are the strongest observations. [Read the detailed analysis](docs/expansion-batch-001.md). All six research questions remain open.

[Research objectives](research-objectives.md) · [Observations](docs/observations.md) · [Study log](docs/study-log.md) · [Expansion protocol](docs/ICL-Expansion-Protocol.md) · [Data provenance](results/README.md)

## Experiments

| Study | Histories | Calls across both models | Evidence | Runner |
|---|---:|---:|---|---|
| V1 policy menu | 2 | 120 | [Reported scores](results/v1/reported_summary.csv) and [rule selections](results/v1/reported_transitions.csv) | [icl_pilot.py](icl_pilot.py) |
| V2 open Boolean rules | 4 | 120 | [Sanitized response log](results/v2/responses.jsonl) and [per-history scores](results/v2/episodes.csv) | [icl_pilot_v2.py](icl_pilot_v2.py) |
| Joint evaluation on V2 | Same 4 | 32 additional | [Reported labels](results/joint/reported_labels.csv) and [position-matched comparisons](results/joint/shared_target.csv) | [icl_joint.py](icl_joint.py) |
| Expanded experiment | 24 of 128 fresh histories | 2,736 collected | [Checkpoint](results/expansion/batch-001) and [analysis](docs/expansion-batch-001.md) | [icl_expand.py](icl_expand.py) |

The joint study reuses the V2 histories. Each history contributes multiple correlated model calls. The 272 reported pilot calls cover six distinct histories across the two designs.

## Reproduce the pilot tables

Python 3.10 or later and its standard library are sufficient. Run from the repository root. On Windows, `py -3` can replace `python`.

```bash
python -m tools.reproduce
python -m unittest discover -v
python icl_expand.py validate
python -m tools.verify_bank
```

These commands use no model service. The first checks six derived tables against the archived V2 responses and joint labels. The last reconstructs the 128 histories from the V2 generator and checks for equivalent training histories. Use `python -m tools.reproduce --write` only to refresh the derived tables. V1 is available at the summary level.

## Run the expansion

The optional offline simulation exercises the whole collection and scoring pipeline with invented responses.

```bash
python icl_expand.py simulate
```

Live runs require a separately configured Claude Code subscription login and access to the model identifiers in the runner. Review the [protocol](docs/ICL-Expansion-Protocol.md) before spending quota. The limit counts prompt attempts per invocation. The runner commits each completed response locally and resumes when the same command runs again.

```bash
python icl_expand.py run --live --through 24 --limit 2736
python icl_expand.py score
```

The 24-history collection is complete. The command above reproduces the collection scope, and does not need to be run again. The original bank and runner remain frozen. To reproduce the checkpoint analysis without model calls, run `python -m tools.analyze_checkpoint`.

For an existing local campaign, keep its original runner, manifest and SQLite database together. Use the [snapshot helper](results/expansion/README.md) to archive results without starting another run. Do not commit local LIVE or SIMULATED folders.

## Study history

- [Initial research shortlist](docs/archive/Claude-Behavioral-Research-Shortlist.md)
- [Original explanation study plan](docs/archive/ICL-Explanation-Study-Plan.md)
- [Design changes and open decisions](docs/study-log.md)

The archived planning documents reflect the original proposal. Their schedules, literature notes and proposed decision rules are historical. The expansion protocol describes the current experiment.
