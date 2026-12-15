# Local vs hosted: decision framework

1. **Is data allowed to leave the boundary?** If no, local is the only option; skip to step 4.
2. **Does the task need frontier capability?** (long-horizon planning, hard reasoning, huge context)
   If yes and data may leave, hosted is likely better. Check against your benchmark table.
3. **Volume and cost.** Compare hardware amortisation to API cost per 1k tasks (bench report).
4. **If local: mitigate the gap.** Better retrieval, constrained decoding, simpler tool schemas,
   task decomposition, a larger or better-quantised model.
5. **Security posture.** Local removes third-party data exposure but makes you responsible for
   patching, isolation, and supply chain.

Fill in thresholds once `bench/reports/` has real numbers.
