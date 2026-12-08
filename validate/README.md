# validate

Standard library only; nothing here imports `src/` or `scripts/`.

- `validate_eval.py [eval_dir] [out_json]`: recomputes the win count, Wilson interval, verdict and Spearman correlation from raw runs, checks seeds, row counts, the seal and the receipt, and rejects planted corruptions.
- `compare_rerun.py <sealed_dir> <rerun_dir> <out_json> <commands_json>`: compares a rerun with the sealed run.
- `findings_breakdown.py <runs.jsonl> <out_json>`: pairwise win counts and the median split by hidden share.
