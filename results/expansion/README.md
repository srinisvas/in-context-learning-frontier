# Expansion checkpoints

**Initial archive status** · Offline verification only. The 128-history bank regenerated exactly and shared no equivalent training history with the four V2 pilots under the bank's symmetry checks. A complete synthetic run exercised 14,592 jobs with 256 complete model-history combinations and zero parsing failures. Those counts describe a software test. No synthetic performance measures are included in the research results.

## Completed exploratory checkpoint

[Batch 001](batch-001) contains 24 histories, 2,736 stored responses and 48 complete model-history combinations. The original 128-history manifest remains unchanged, so the snapshot status is partial relative to that larger bank. Read the [analysis](../../docs/expansion-batch-001.md) before beginning new collection. Recompute its tables with `python -m tools.analyze_checkpoint`.

## Export a live checkpoint

Run at the repository root after pausing or finishing collection. The following command reads the default database in `icl-expansion/LIVE`.

```powershell
py -3 -m tools.snapshot batch-001
```

For an existing run in a sibling directory named `in-context-learning`, use the original database directly.

```powershell
py -3 -m tools.snapshot batch-001 --source ..\in-context-learning\icl-expansion\LIVE
```

Use one of the two commands per checkpoint. Choose a fresh name for each subsequent export. The exporter checks the live manifest, reads the database in read-only mode, and rescores the records using the original runner. It refuses simulated runs, incompatible manifests and existing checkpoint names.

The new directory contains coverage, per-history metrics, joint answers, summary statistics and a run descriptor. Raw JSONL, free-text reports, the SQLite database, usage metadata and session IDs stay outside Git. Keep a private backup of the original run for auditing.

Review the tables, update the [study log](../../docs/study-log.md), and commit the new directory. Each checkpoint covers all observations available at export time. Compare snapshots by job or history identifier and avoid double-counting repeated observations.
