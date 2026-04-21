# UE5 Metaverse Synchronization Study

## Overview
This repository contains a UE5.7 project and a reproducible analysis workflow for evaluating real-time avatar synchronization in metaverse-style environments.

The study focuses on three core questions:
1. Edge vs Core deployment impact (local edge node vs remote core cloud).
2. Impact of adverse network conditions and concurrency.
3. Effectiveness of client-side mitigation policy (Disable vs Exponential).

The original experiment plan is documented in [experiment setting.md](experiment%20setting.md).

## Project Objectives and Experimental Plan
The project aims to:
1. Measure and compare motion-to-photon-related synchronization behavior when the relay/synchronization server is hosted in:
   - a geographically distant core cloud region, and
   - a local/edge node.
2. Evaluate performance under different network conditions (delay, jitter, packet loss) and concurrent user load.
3. Evaluate the effectiveness of simple mitigation strategies (client-side interpolation / prediction) in both deployment modes.

The implementation follows a client-server architecture:
- Client: UE5.7 TopDown-based scene with multiple avatars and interaction.
- Network environments:
  - Core cloud: AWS Windows EC2 instance (high-latency path).
  - Edge: local/LAN node (low-latency path).

## Implementation Setting
This section formalizes the experiment setting used in the project.

1. Baseline project: UE5.7 TopDown template.
2. Server behavior: character moves on a circular trajectory; logs timestamp and location every 0.1 s.
3. Client behavior: logs timestamp, RTT, jitter, and location every 0.1 s.
4. Ping mechanism: a custom event triggered every 0.1 s from BeginPlay.
5. Packaged variants:
   - Disable: interpolation disabled.
   - Exponential: interpolation enabled.
6. Remote server: AWS Windows EC2 m3.small.
7. Experiment groups:
   - Local server group and remote server group.
   - Each group includes three scenarios:
     - Base: one client.
     - Load10: ten concurrent clients.
     - Injected: one client with clumsy perturbation.
       - Local injected: +50 ms lag and 20% drop.
       - Remote injected: 20% drop.

## Environment
- Engine: UE5.7 (see [test1.uproject](test1.uproject)).
- OS: Windows.
- Python: conda base or dedicated virtual environment.

Recommended Python packages:
- pandas
- numpy
- matplotlib
- scipy
- tabulate

Install command:

```powershell
python -m pip install pandas numpy matplotlib scipy tabulate
```

## Repository Structure
- [batFiles](batFiles): experiment launch scripts and analysis scripts.
- [Disable](Disable): packaged Disable build and logs.
- [Exponential](Exponential): packaged Exponential build and logs.
- [analysis_output](analysis_output): processed data, metrics, figures, and report assets.

## Running Experiments

Copy .bat files to Disable/Exponential folders and run.

### Local scenarios
- [batFiles/run_local_base.bat](batFiles/run_local_base.bat)
- [batFiles/run_local_injected.bat](batFiles/run_local_injected.bat)
- [batFiles/run_local.bat](batFiles/run_local.bat) (Load10)

### Remote scenarios

Remember to modify server ip before running.

- [batFiles/run_remote_base.bat](batFiles/run_remote_base.bat)
- [batFiles/run_remote_injected.bat](batFiles/run_remote_injected.bat)
- [batFiles/run_remote.bat](batFiles/run_remote.bat) (Load10)

### Server-only scripts
- [batFiles/run_server.bat](batFiles/run_server.bat)
- [batFiles/run_server_test.bat](batFiles/run_server_test.bat)

By default, scripts write logs under TestLocalLogs/TestRemoteLogs in the corresponding packaged folders.

## Data Pipeline

### 1) Extract record lines to CSV
Script: [batFiles/extract_record_to_csv.py](batFiles/extract_record_to_csv.py)

```powershell
python .\batFiles\extract_record_to_csv.py --logs-dir .\Disable\Windows\TestLocalLogs
python .\batFiles\extract_record_to_csv.py --logs-dir .\Exponential\Windows\TestRemoteLogs
```

### 2) Preprocess, clean, and align
Script: [batFiles/preprocess_align_data.py](batFiles/preprocess_align_data.py)

```powershell
python .\batFiles\preprocess_align_data.py
```

Output: [analysis_output/processed](analysis_output/processed)

### 3) Compute metrics (steady-state window)
Script: [batFiles/analyze_metrics.py](batFiles/analyze_metrics.py)

```powershell
python .\batFiles\analyze_metrics.py --steady-start-s 20 --steady-end-s 110
```

Output: [analysis_output/metrics](analysis_output/metrics)

### 4) Generate figures
Script: [batFiles/visualize_metrics.py](batFiles/visualize_metrics.py)

```powershell
python .\batFiles\visualize_metrics.py --steady-start-s 20 --steady-end-s 110
```

Output: [analysis_output/figures](analysis_output/figures)

Figure policy:
- Base/Injected: bar charts with value labels.
- Load10: boxplots (per-client distribution).
- RTT/Jitter: scenario-split CDF figures.

### 5) Export report-ready tables
Script: [batFiles/export_report_results.py](batFiles/export_report_results.py)

```powershell
python .\batFiles\export_report_results.py
```

Output: [analysis_output/report](analysis_output/report)

Key report assets:
- [analysis_output/report/report_summary.md](analysis_output/report/report_summary.md)
- [analysis_output/report/report_edge_vs_core.csv](analysis_output/report/report_edge_vs_core.csv)
- [analysis_output/report/report_disable_vs_exponential.csv](analysis_output/report/report_disable_vs_exponential.csv)
- [analysis_output/report/report_base_vs_injected.csv](analysis_output/report/report_base_vs_injected.csv)
- [analysis_output/report/report_base_vs_load10.csv](analysis_output/report/report_base_vs_load10.csv)

## Metric Definitions
- RTT_p95: 95th percentile round-trip time.
- Jitter_p95: 95th percentile jitter.
- MTP_est_p95: estimated motion-to-photon proxy (95th percentile).
- PositionError_p95: 95th percentile client-vs-server positional deviation.
- CPU_p95 / Memory_p95: 95th percentile server utilization metrics.

## Comparison Design
- Main comparison: Disable vs Exponential under same deployment and scenario.
- In-policy comparison: Base vs Injected under same deployment.
- Deployment comparison: Edge (local) vs Core (remote) under same policy/scenario.
- Stratification: single-client scenarios and Load10 are analyzed separately.



