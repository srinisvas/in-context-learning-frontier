# Data provenance

| Source | Evidence preserved | Reproducibility |
|---|---|---|
| [V1](v1/reported_summary.csv) | Reported aggregates and selected per-history fields from the two-history run. The 120 calls comprise 8 reports, 40 core calls and 72 replay calls. | Original session log unavailable. No V1 audit calls are counted. P, L and G denote provisional, local and global policies. |
| [V2](v2/responses.jsonl) | Sanitized log of 120 live calls with prompts, raw answer text, parsed decisions, actor, target, model identifiers, client version and job fields. | All jobs and raw parses checked against the V2 generator. The earlier 24- and 72-record uploads were byte-for-byte prefixes of the final upload. |
| [Joint V2](joint/reported_labels.csv) | Eight rows transcribed from the console comparison, including 32 canonical answer pairs. | The original joint session log was unavailable. The offline scorer reconstructs presentation order from the fixed job design and recomputes compatibility, report agreement and the shared target comparison. |
| [Expansion](expansion/README.md) | Frozen bank, protocol, offline verification and [24-history live checkpoint](expansion/batch-001). | Snapshot reproduces the saved aggregate metrics and joint contrasts. Original session logs remain private. |

The [batch 001 analysis](../docs/expansion-batch-001.md) describes the scope, coverage, uncertainty and limitations of the live expansion checkpoint.

The V2 log contains 24 screen, 48 core and 48 audit responses. Claude Code 2.1.355 reported 60 calls each for claude-sonnet-5-6 and claude-opus-5-6. The original 120 session identifiers were distinct. Public session fields contain sequential row aliases. Start and finish times, usage details and billing metadata were removed. The aliases support the pilot loader's uniqueness check but cannot independently authenticate sessions.

V2's observer is the other model explicitly forecasting the named target. The cross-model baseline uses the other model's own rule. Blank V2 replay fields mean those calls were not present. A blank is never a zero. Joint pair labels use canonical query order, including for reverse prompts. The shared-target table restores actual presentation position.

Run `python -m tools.reproduce` from the repository root to recompute the six derived CSVs and compare them with the archive. The reported V1 tables and joint labels are source records. No reconstructed model transcripts are stored as captured data.
