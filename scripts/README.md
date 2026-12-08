# scripts

- `run_eval.py [out_dir]`: the sealed run, 100 worlds (seeds 0 to 99) at 10,000 rows. Checks the seal and refuses to overwrite results.
- `analyze_eval.py <runs.jsonl> <summary.json>`: primary endpoint, Wilson interval and Spearman check as fixed in PROTOCOL.md.
- `dev_slice.py <out.jsonl> <rows>`: development seeds 9001 to 9008, used before the seal.

These import the toolkit from `../../toolkit` for the seal and receipt helpers.
