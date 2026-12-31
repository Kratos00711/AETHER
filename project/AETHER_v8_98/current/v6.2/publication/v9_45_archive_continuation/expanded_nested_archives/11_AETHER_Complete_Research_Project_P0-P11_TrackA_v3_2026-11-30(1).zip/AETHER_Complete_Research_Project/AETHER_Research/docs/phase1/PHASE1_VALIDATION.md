# AETHER Phase 1 measured validation

- Python: `3.13.5`
- Platform: `Linux-6.18.57-x86_64-with-glibc2.41`

| Horizon | Top-down value | Bottom-up value | States | Top-down seconds | Bottom-up seconds | Abs. difference |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.395833333333333 | 0.395833333333333 | 715 | 0.001388 | 0.001602 | 0 |
| 6 | 0.800887345679012 | 0.800887345679012 | 5005 | 0.011017 | 0.011368 | 0 |
| 8 | 1.25216710758377 | 1.25216710758377 | 24310 | 0.105342 | 0.064717 | 0 |

## Interpretation

Both independently structured solvers agree within 1e-12 and enumerate the full weak-composition state space for each tested horizon. The measured timings are machine-specific, not general performance guarantees.

## Machine-readable results

```json
{
  "python": "3.13.5",
  "results": [
    {
      "horizon": 4,
      "value": 0.39583333333333326,
      "first_action": 0,
      "reachable_states": 715,
      "expected_states": 715,
      "top_down_seconds": 0.0013875260010536294,
      "bottom_up_seconds": 0.0016020620005292585,
      "absolute_difference": 0.0
    },
    {
      "horizon": 6,
      "value": 0.8008873456790123,
      "first_action": 0,
      "reachable_states": 5005,
      "expected_states": 5005,
      "top_down_seconds": 0.011017221000656718,
      "bottom_up_seconds": 0.011368175999450614,
      "absolute_difference": 0.0
    },
    {
      "horizon": 8,
      "value": 1.2521671075837741,
      "first_action": 0,
      "reachable_states": 24310,
      "expected_states": 24310,
      "top_down_seconds": 0.1053420489988639,
      "bottom_up_seconds": 0.06471709000106785,
      "absolute_difference": 0.0
    }
  ]
}
```
