# Detailed Analysis Report: Metaverse Synchronization Experiment

## 1. Objectives and Research Questions
This report consolidates generated outputs and addresses three primary questions defined by the project proposal and experiment plan:

1. Edge vs Core: how strongly does server placement (local edge vs remote core cloud) affect synchronization quality?
2. Perturbation and concurrency: how do injected network impairments and client concurrency change performance?
3. Mitigation strategy effectiveness: when is Exponential smoothing beneficial, and what trade-offs does it introduce?

The analysis follows a stratified comparison design:
- Disable vs Exponential under identical deployment/scenario.
- Base vs Injected under identical policy/deployment.
- Edge vs Core under identical policy/scenario.
- Single-client scenarios and Load10 are analyzed separately.

---

## 2. Data Sources and Statistical Scope

### 2.1 Input and intermediate artifacts
- Aligned dataset: [analysis_output/processed/aligned_client_server_perf.csv](analysis_output/processed/aligned_client_server_perf.csv)
- Experiment index: [analysis_output/processed/experiment_index.csv](analysis_output/processed/experiment_index.csv)

### 2.2 Aggregated outputs used for interpretation
- Per-experiment metrics: [analysis_output/metrics/metrics_per_experiment.csv](analysis_output/metrics/metrics_per_experiment.csv)
- Disable vs Exponential: [analysis_output/report/report_disable_vs_exponential.csv](analysis_output/report/report_disable_vs_exponential.csv)
- Base vs Injected: [analysis_output/report/report_base_vs_injected.csv](analysis_output/report/report_base_vs_injected.csv)
- Base vs Load10: [analysis_output/report/report_base_vs_load10.csv](analysis_output/report/report_base_vs_load10.csv)
- Edge vs Core: [analysis_output/report/report_edge_vs_core.csv](analysis_output/report/report_edge_vs_core.csv)
- Load10 server focus: [analysis_output/report/report_load10_server_performance.csv](analysis_output/report/report_load10_server_performance.csv)

### 2.3 Statistical window
To reduce startup/shutdown contamination, all core metrics were computed in the steady-state interval (Elapsed 20-110 s).

---

## 3. Result I: Edge vs Core (Local vs Remote)

Primary evidence: [analysis_output/report/report_edge_vs_core.csv](analysis_output/report/report_edge_vs_core.csv)

### 3.1 RTT
- Base scenario: 33 ms (local) vs 367 ms (remote), about +1012% on remote.
- Injected scenario:
  - Disable: 134 -> 433 ms (+223%)
  - Exponential: 139 -> 365 ms (+163%)
- Load10 scenario:
  - Disable: 99 -> 426 ms (+330%)
  - Exponential: 98.1 -> 430.9 ms (+339%)

Interpretation: deployment location is the strongest first-order factor for RTT. Across all policies and scenarios, remote deployment remains substantially slower.

Supporting figures:
- [analysis_output/figures/cdf_rtt_jitter_base.png](analysis_output/figures/cdf_rtt_jitter_base.png)
- [analysis_output/figures/cdf_rtt_jitter_injected.png](analysis_output/figures/cdf_rtt_jitter_injected.png)
- [analysis_output/figures/cdf_rtt_jitter_load10.png](analysis_output/figures/cdf_rtt_jitter_load10.png)

### 3.2 Jitter
- Base: 2 ms (local) vs 33 ms (remote), +1550%.
- Injected: gap narrows to around 33-35 ms.
- Load10: both environments converge near 100 ms.

Interpretation:
- Under low load, edge deployment provides a major jitter advantage.
- Under load and perturbation, jitter becomes dominated by queueing and burst dynamics, reducing edge advantage.

### 3.3 Server resource behavior
- Remote CPU p95 is systematically lower than local by roughly 23%-29%.
- Remote memory p95 is also lower by around 8%-13%.

Interpretation: this is a network-bound regime. Lower remote CPU does not indicate better user experience; it reflects throttled packet/update throughput due to the slower path.

---

## 4. Result II: Network Perturbation (Base vs Injected)

Primary evidence: [analysis_output/report/report_base_vs_injected.csv](analysis_output/report/report_base_vs_injected.csv)

### 4.1 RTT and jitter response
- Local injected (50 ms lag + 20% drop):
  - RTT p95 rises from 33 ms to 134/139 ms.
  - Jitter p95 rises from 2 ms to 33 ms.
- Remote injected (20% drop only):
  - Disable RTT p95 rises 367 -> 433 ms.
  - Exponential RTT p95 is nearly flat/slightly lower 367 -> 365 ms.
  - Jitter p95 increases slightly (33 -> 34/35 ms).

Interpretation:
- Local injected behavior is expected due to explicit added lag.
- Remote injected has no extra lag term, so RTT changes are not guaranteed to be monotonic.
- Packet-drop conditions can produce a successful-sample bias, where only returned samples are counted.

### 4.2 MTP_est behavior
- Disable-local: 31 -> 30 (minimal change)
- Exponential-local: 19 -> 77 (strong increase)
- Disable-remote: 68 -> 18 (decrease)
- Exponential-remote: 39 -> 45 (increase)

Interpretation: MTP_est is highly sensitive to alignment and policy interaction, and should be interpreted jointly with RTT and positional error rather than in isolation.

---

## 5. Result III: Concurrency Effect (Base vs Load10)

Primary evidence: [analysis_output/report/report_base_vs_load10.csv](analysis_output/report/report_base_vs_load10.csv)

### 5.1 Network metrics
- Local: RTT p95 increases by about +200%; jitter p95 increases by about +4800%.
- Remote: RTT p95 increases by about +16%-17%; jitter p95 increases by about +203%.

Interpretation: Load10 induces a strong jitter escalation and is a primary threat to synchronization stability.

### 5.2 Server-performance focus (required by experiment goals)
Primary evidence: [analysis_output/report/report_load10_server_performance.csv](analysis_output/report/report_load10_server_performance.csv)

- Local Load10:
  - Disable CPU p95 = 180.735, Memory p95 = 389.983
  - Exponential CPU p95 = 183.5, Memory p95 = 380.59
- Remote Load10:
  - Disable CPU p95 = 128.1, Memory p95 = 340.71
  - Exponential CPU p95 = 140.705, Memory p95 = 339.57

Interpretation: remote remains lighter on server resources while still exhibiting significantly worse RTT/Jitter, reinforcing that path delay dominates end-user synchronization quality.

Supporting figures:
- [analysis_output/figures/boxplot_load10_rtt_p95.png](analysis_output/figures/boxplot_load10_rtt_p95.png)
- [analysis_output/figures/boxplot_load10_jitter_p95.png](analysis_output/figures/boxplot_load10_jitter_p95.png)
- [analysis_output/figures/boxplot_load10_mtp_p95.png](analysis_output/figures/boxplot_load10_mtp_p95.png)
- [analysis_output/figures/boxplot_load10_position_error_p95.png](analysis_output/figures/boxplot_load10_position_error_p95.png)

---

## 6. Result IV: Disable vs Exponential (Same Scenario)

Primary evidence: [analysis_output/report/report_disable_vs_exponential.csv](analysis_output/report/report_disable_vs_exponential.csv)

### 6.1 RTT/Jitter
- Base: nearly identical between policies.
- Injected:
  - Local: Exponential slightly worse RTT (134 -> 139).
  - Remote: Exponential better RTT (433 -> 365).
- Load10:
  - Local: near parity (99 vs 98.1).
  - Remote: near parity (426.01 vs 430.9).

Interpretation: Exponential is scenario-dependent and not a universal win.

### 6.2 Resource overhead
- CPU p95 is typically slightly higher with Exponential (roughly 0%-10%).
- Memory differences are comparatively small and not directionally uniform.

Interpretation: Exponential has a mild but non-zero compute cost.

---

## 7. Reliability and Interpretation Boundaries

### 7.1 High-confidence metrics
RTT and jitter are the most reliable indicators in this dataset. Their trends are consistent across scenario and deployment dimensions, and CDF and p95 summaries agree.

### 7.2 Medium-confidence metrics
Server performance metrics are reasonably reliable after steady-state filtering, but should be validated with repeated runs.

### 7.3 Caution metrics
PositionError and MTP_est are alignment-sensitive and influenced by timestamp skew, trajectory phase, and merge policy. They are useful as auxiliary trends, not standalone headline metrics.

---

## 8. Alignment with Proposal Goals

### Goal A: Edge vs Core effect on delay and jitter
Supported. Remote deployment substantially worsens RTT and low-load jitter.

### Goal B: Impact of network condition and concurrency
Supported. Both Injected and Load10 degrade quality, with concurrency producing the strongest jitter escalation.

### Goal C: Mitigation strategy effectiveness
Partially supported. Exponential helps in selected high-latency injected cases but can introduce trade-offs in low-latency or alignment-sensitive settings.

---

## 9. Recommended Reporting Structure
1. Start with Edge vs Core as the primary finding using [analysis_output/report/report_edge_vs_core.csv](analysis_output/report/report_edge_vs_core.csv).
2. Follow with perturbation and concurrency using [analysis_output/report/report_base_vs_injected.csv](analysis_output/report/report_base_vs_injected.csv) and [analysis_output/report/report_base_vs_load10.csv](analysis_output/report/report_base_vs_load10.csv).
3. Then discuss policy trade-offs using [analysis_output/report/report_disable_vs_exponential.csv](analysis_output/report/report_disable_vs_exponential.csv) and resource plots.
4. Explicitly state limitations for PositionError and MTP_est.

---

## 10. Next Iteration Recommendations
1. Repeat each condition 3-5 times and report confidence intervals.
2. Extend concurrency to 2/5/10/15/20 clients.
3. Split injected cases into only-drop, only-lag, and lag+drop.
4. Improve positional alignment using phase correction or interpolation-based registration.
5. Keep RTT/Jitter as primary evaluation metrics; use MTP_est/PositionError as supporting evidence.
