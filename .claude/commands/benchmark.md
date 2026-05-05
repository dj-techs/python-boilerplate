---
description: Micro-benchmark a function with pytest-benchmark and compare to baseline.
allowed-tools: Read, Write, Edit, Bash(uv:*), Bash(pytest:*), Glob, Grep
argument-hint: "<path>"
---

Benchmark the public functions in **${1}**.

### Steps

1. **Read** `${1}` and identify the public callables worth measuring (anything not prefixed with `_`).
2. **Generate a benchmark file** at `tests/benchmarks/test_<module>_bench.py` if one doesn't exist. Use `pytest-benchmark`.
   - For each public function, build a representative input and benchmark a single call.
   - Use `@pytest.mark.benchmark(group="<module>")`.
3. **Install pytest-benchmark** if missing (`uv add --dev pytest-benchmark`) and tell the user.
4. **Run** `uv run pytest tests/benchmarks/test_<module>_bench.py --benchmark-only --benchmark-columns=mean,median,stddev,iqr`.
5. **Compare** — if `.benchmarks/` has a saved baseline, run with `--benchmark-compare`. Otherwise save with `--benchmark-save=<module>` so the next run can compare.

### Output

```
## Benchmarks for ${1}

| Function | mean   | median | stddev | vs baseline |
| -------- | ------ | ------ | ------ | ----------- |
| ...      |        |        |        |             |

## Hot spots
<functions worth optimizing — slowest, or biggest regressions>

## Suggested optimizations
<concrete: which call is the bottleneck, what to try>
```

**Do not optimize** unless the user asks. Measure first, change second.
