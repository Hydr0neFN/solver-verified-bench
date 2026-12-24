**English** · [繁體中文](README.md)

# solver-verified-bench

I wanted to know which model in the Antigravity CLI (`agy`) solves problems best, and my first set of tasks gave four of five models full marks. Two harder tiers later they finally spread out: 15% to 85% on tier 3. Code computes or re-derives the answer for 20 of the 33 tasks (the rest are hand-written), scoring is mechanical, and every raw reply is in the repo.

<img src="docs/img/tier-means.png" width="760" alt="Mean score per tier: four of five models score 100% on tier 1, and tier 3 spreads them from 15% to 85%">

Read [METHODOLOGY.md](METHODOLOGY.md) before quoting a number. The models had a shell and code execution on every run, and used it to write Python that searched for rules, so these are model-plus-tools scores and not "reasoning ability". All had the same access, which keeps the comparison between them fair. It is also 2 to 5 trials per cell (`H1_arc2` got more), one provider and one day, 2026-08-30.

## How the set grew to three tiers

| tier | tasks | trials per cell | why it exists |
|---|---|---|---|
| 1, baseline | 12 reasoning + 3 fact batteries | 2 | The start. Four models got everything, `gpt-oss-120b-medium` 96.7%, so it only shows the floor. |
| 2, hard | 14 | 3 | Written because tier 1 barely separated anyone. The generator computes 8 of the answers (brute force, DFS and so on); 6 are hand-written. |
| 3, rule induction | 4 grid transformation rules | 5 | Built to settle the task where tier 2 disagreed most. |

That task is `H1_arc2`: infer a rule from four pairs of 4×4 bit grids (rotate 90° clockwise, then XOR each column with the column parity of the original). `gemini-3.6-flash-high` got it nine times out of nine, `gemini-3.7-flash-high` 38% of eight. But over tier 3, four rules of the same kind with twenty runs per model, the two tie at 85.0%. On this set the newer 3.7 does not beat 3.6.

Per-task scores are in [docs/results.md](docs/results.md). `⚠` marks a row with a cell below the trial target, `partial` means missing tasks and no mean. The latency table is there too; it cannot be compared across the two subscription accounts, see [ACCOUNT-PROVENANCE.md](ACCOUNT-PROVENANCE.md).

## Three measurement faults, and how they were handled

**When every model misses, suspect the key.** One task asks for the largest integer IEEE 754 binary64 represents exactly. The key said `2^53`; every model said `2^1024 - 2^971`. The models were right: `2^53` answers a different question. The same rule caught a second bad key, and both fixes apply to all models alike: [docs/answer-keys.md](docs/answer-keys.md).

**Parallelism changes the score.** With three tier-3 cells running at once, one model failed at a flat ~201 s every time with an empty reply. Run alone with a 15-minute budget it solved the same task in 3 min 14 s. That was throttling, and scoring it would have recorded "cannot solve".

**A timeout is a zero.** A model that burns its own time budget and returns nothing scores 0, because dropping it flatters the slowest model. Quota, throttling and auth failures are excluded. A cell that answered on a re-run is scored on what it produced, and "timeout then retry" is counted separately: [docs/scoring.md](docs/scoring.md).

## Re-score it

Python 3 is enough. The checked-in raw replies need no `agy`:

```bash
python3 bench/score.py             # all three tiers from the raw replies
python3 bench/make_tier1.py && python3 bench/make_tier2.py && python3 bench/make_tier3.py
python3 bench/verify_tier1.py      # re-derive the computable tier-1 answers
python3 bench/audit_ambiguity.py   # do H1_arc2's examples point to one answer?
```

I re-ran these on 2026-12-22: score files, task files and keys came out byte-identical, and `verify_tier1.py` reports 8 verified, 0 mismatched, 7 not computable.

Sweeping a new model is not that easy. `bench/run-model.sh` still expects the layout from before publication (`bench/tasks/`, `tasks2/`, `out/`), so it does not run as checked in, and the agy runs have been paused since 2026-10-10. `bench/render_readme.py` generated an older README and would overwrite this hand-written one.

## Layout

- `tasks/`: the exact prompts sent to the models.
- `truth/`: answer keys as data; [truth/README.md](truth/README.md) covers the two corrections.
- `results/`: score JSON plus every raw reply, stderr and timing.
- `bench/`: generators, runner, scorer, ambiguity audit.
- More: [the runner and parallelism](docs/bench.md).

## License

MIT, see [LICENSE](LICENSE).
