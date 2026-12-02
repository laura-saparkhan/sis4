# AI Appendix (Level 1: Allowed, with Disclosure)

**Tool:** Claude Code (Claude Opus 5.5), used inside VS Code.

## Prompts Used

1. "Help me understand this assignment" (Week 12 / SIS 4 handout attached).
2. "What exactly am I expected to do for this assignment?"
3. "Can you explain the requirements and what the final deliverables should include?"
4. "Can you verify the calculations and check whether the reported percentages are correct?"
5. "Can you cross-check the results against the raw Locust CSV files?"
6. "Which generated files should be committed, and which should be excluded through `.gitignore`?"
7. "What should I personally review before submitting?"

## How AI Was Used

Claude Code was used primarily as a supporting tool for understanding the assignment, reviewing implementation details, and checking calculations.

Its contributions included:
- Suggestions and modifications to `target.py`, including worker configuration, endpoint response behaviour, and search delays.
- Assistance with the Locust workload configuration in `locustfile.py`.
- Drafting supporting documentation, including `PREDICTION.md`, `README.md`, and `REPORT.md`.
- Creating helper scripts for running and summarizing the tests (`run_all.py` and `summarize.py`).

The prediction document was created before the first test execution. All performance measurements were collected locally using Locust, and the reported values were generated from the raw CSV files rather than manually entered.

## My Verification and Corrections

I reviewed the generated results against the original CSV files and identified several issues that required correction.

- Rechecked the reported performance metrics against the raw Locust statistics.
- Reviewed the p99 latency interpretation at 300 concurrent users. The initial explanations were unsupported, so I revised the report to present the possible non-FIFO semaphore behaviour as a hypothesis rather than a confirmed cause.
- Changed the Little's Law explanation to clarify that it was a consistency check using measured throughput, not an independent prediction.
- Corrected minor arithmetic discrepancies, including overhead, per-user throughput, and percentage differences.
- Unified inconsistent utilisation figures to approximately 90%.
- Reviewed the generated files and the assignment's Git submission requirements.

## Personal Contribution

I was responsible for understanding the assignment requirements, reviewing the implementation, evaluating the performance results, checking the calculations, and deciding which corrections were necessary.

AI-generated explanations and report content were treated as drafts and were not accepted without verification. In particular, I checked the numerical results against the raw data and corrected interpretations that were not supported by the measurements.

The final submission reflects the reviewed and corrected results.