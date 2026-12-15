# Hardware sizing (rule of thumb)

Memory needed ≈ parameters × bytes-per-weight + KV cache + overhead.

| Quantisation | Bytes / weight (approx.) |
|---|---|
| FP16 | 2.0 |
| INT8 | 1.0 |
| 4-bit | ~0.5-0.6 |

| Model size | 4-bit weights (approx.) | Plus KV cache / overhead |
|---|---|---|
| 8B | ~5 GB | +1-3 GB |
| 14B | ~9 GB | +2-4 GB |
| 70B | ~40 GB | +5-10 GB |

KV cache grows with context length and concurrent requests. **Replace these estimates with
measured VRAM from your own runs** and record GPU model, driver, and serving engine version.
