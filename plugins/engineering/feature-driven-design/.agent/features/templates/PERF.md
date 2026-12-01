# Perf: <feature title> — <baseline | after>

<!--
  One of these per side of the comparison: perf/baseline.md (BEFORE any of the feature's
  code changed) and perf/after.md (AFTER, same instruments, same dataset, same scenarios).
  Hand-authored by continue_task. Not a projection.

  Rules that make this evidence rather than assertion:
  - Baseline is captured before the first line of feature code changes. A baseline taken
    afterwards proves nothing.
  - Same instruments, same dataset, same scenarios on both sides, or the comparison is void.
  - Paste the ACTUAL commands and their RAW output. A number with no command behind it is
    not a measurement.
  - The headline metric should be environment-independent (counts of queries / RPC calls
    per request). Wall-clock is corroborating evidence — local topology usually understates
    network cost.
-->

## Measured tree

- **git SHA**: `<sha>` — branch `<branch>`
- **Build is live**: <how you confirmed the running binary matches this tree>
- **Date**: <ISO date>

## Environment

- <service/container versions, ports, whether everything is co-located on one host>
- **Distortion to keep in mind**: <e.g. all containers on one host → sub-ms RTT →
  wall-clock understates the real penalty; therefore the headline metric is call count>

## Dataset (pinned)

| Entity | Count |
|---|---|
| <table/collection> | <n> |

If these counts differ between baseline and after, the comparison is void — reseed or
re-baseline.

## Instruments

- <tool 1 — what it measures, and any setup it required>
- <tool 2>

## Scenarios

| # | Scenario | Command |
|---|---|---|
| a | <happy path, primary shape> | `<command>` |
| b | <scaling check — same shape, different size>  | `<command>` |
| c | <different query/code path> | `<command>` |

## Results

### Scenario a — <name>

**Command**

```
<exact command>
```

**Raw output**

```
<pasted output — trimmed only of noise, never of numbers>
```

**Summary**

| Metric | Value |
|---|---|
| Wall clock p50 / p95 | <…> |
| Backend calls per request | <…> |
| DB statements per request | <…> |
| Rows examined vs returned | <…> |

_(repeat per scenario)_

## Conclusions

- <what the numbers say, stated as the environment-independent metric first>
- <the distortion caveat, restated so nobody quotes the local latency win as the headline>
