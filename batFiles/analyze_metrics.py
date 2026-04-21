import argparse
from pathlib import Path

import numpy as np
import pandas as pd


GROUP_EXPERIMENT = ["policy", "deploy", "scenario", "experiment_id"]


def p95(series: pd.Series):
    s = pd.to_numeric(series, errors="coerce").dropna()
    return float(np.percentile(s, 95)) if len(s) else np.nan


def p99(series: pd.Series):
    s = pd.to_numeric(series, errors="coerce").dropna()
    return float(np.percentile(s, 99)) if len(s) else np.nan


def with_elapsed_seconds(df: pd.DataFrame, time_col: str) -> pd.DataFrame:
    if df.empty or time_col not in df.columns:
        return df
    out = df.copy()
    out[time_col] = pd.to_numeric(out[time_col], errors="coerce")
    out = out.dropna(subset=[time_col])
    out["Elapsed_s"] = out.groupby(GROUP_EXPERIMENT, dropna=False)[time_col].transform(lambda x: (x - x.min()) / 1000.0)
    return out


def filter_steady_window(df: pd.DataFrame, start_s: float, end_s: float) -> pd.DataFrame:
    if df.empty or "Elapsed_s" not in df.columns:
        return df
    return df[(df["Elapsed_s"] >= start_s) & (df["Elapsed_s"] <= end_s)].copy()


def build_client_metrics(aligned_df: pd.DataFrame) -> pd.DataFrame:
    if aligned_df.empty:
        return pd.DataFrame()

    df = aligned_df.copy()
    if {"ClientLocX", "ClientLocY", "ClientLocZ", "ServerLocX", "ServerLocY", "ServerLocZ"}.issubset(df.columns):
        diff_x = pd.to_numeric(df["ClientLocX"], errors="coerce") - pd.to_numeric(df["ServerLocX"], errors="coerce")
        diff_y = pd.to_numeric(df["ClientLocY"], errors="coerce") - pd.to_numeric(df["ServerLocY"], errors="coerce")
        diff_z = pd.to_numeric(df["ClientLocZ"], errors="coerce") - pd.to_numeric(df["ServerLocZ"], errors="coerce")
        df["PositionError"] = np.sqrt(diff_x * diff_x + diff_y * diff_y + diff_z * diff_z)
    else:
        df["PositionError"] = np.nan

    group_cols = ["policy", "deploy", "scenario", "experiment_id", "client_id"]
    rows = []

    for key, g in df.groupby(group_cols, dropna=False):
        row = dict(zip(group_cols, key))
        row["sample_count"] = len(g)

        rtt = pd.to_numeric(g.get("RTT_ms"), errors="coerce") if "RTT_ms" in g.columns else pd.Series(dtype=float)
        jitter = pd.to_numeric(g.get("Jitter_ms"), errors="coerce") if "Jitter_ms" in g.columns else pd.Series(dtype=float)
        mtp = pd.to_numeric(g.get("MTP_est_ms"), errors="coerce") if "MTP_est_ms" in g.columns else pd.Series(dtype=float)
        pos_err = pd.to_numeric(g.get("PositionError"), errors="coerce")

        row["RTT_mean"] = float(rtt.mean()) if len(rtt.dropna()) else np.nan
        row["RTT_p95"] = p95(rtt)
        row["RTT_p99"] = p99(rtt)
        row["RTT_max"] = float(rtt.max()) if len(rtt.dropna()) else np.nan

        row["Jitter_mean"] = float(jitter.mean()) if len(jitter.dropna()) else np.nan
        row["Jitter_p95"] = p95(jitter)
        row["Jitter_max"] = float(jitter.max()) if len(jitter.dropna()) else np.nan

        row["MTP_est_mean"] = float(mtp.mean()) if len(mtp.dropna()) else np.nan
        row["MTP_est_p95"] = p95(mtp)
        row["MTP_est_p99"] = p99(mtp)

        row["PositionError_mean"] = float(pos_err.mean()) if len(pos_err.dropna()) else np.nan
        row["PositionError_p95"] = p95(pos_err)
        row["PositionError_max"] = float(pos_err.max()) if len(pos_err.dropna()) else np.nan

        row["RTT_over_100ms_ratio"] = float((rtt > 100).mean()) if len(rtt.dropna()) else np.nan
        row["Jitter_over_30ms_ratio"] = float((jitter > 30).mean()) if len(jitter.dropna()) else np.nan
        rows.append(row)

    return pd.DataFrame(rows)


def build_server_perf_metrics(perf_df: pd.DataFrame) -> pd.DataFrame:
    if perf_df.empty:
        return pd.DataFrame()

    rows = []
    group_cols = ["policy", "deploy", "scenario", "experiment_id"]

    for key, g in perf_df.groupby(group_cols, dropna=False):
        row = dict(zip(group_cols, key))
        cpu = pd.to_numeric(g["CPU_Percent"], errors="coerce")
        mem = pd.to_numeric(g["Memory_MB"], errors="coerce")
        row["perf_sample_count"] = len(g)
        row["CPU_mean"] = float(cpu.mean())
        row["CPU_p95"] = p95(cpu)
        row["CPU_max"] = float(cpu.max())
        row["Memory_mean"] = float(mem.mean())
        row["Memory_p95"] = p95(mem)
        row["Memory_max"] = float(mem.max())
        rows.append(row)

    return pd.DataFrame(rows)


def build_experiment_summary(client_metrics: pd.DataFrame, perf_metrics: pd.DataFrame) -> pd.DataFrame:
    if client_metrics.empty:
        return pd.DataFrame()

    agg_cols = [
        "RTT_mean",
        "RTT_p95",
        "RTT_p99",
        "Jitter_mean",
        "Jitter_p95",
        "MTP_est_mean",
        "MTP_est_p95",
        "PositionError_mean",
        "PositionError_p95",
        "RTT_over_100ms_ratio",
        "Jitter_over_30ms_ratio",
    ]

    exp_summary = (
        client_metrics.groupby(["policy", "deploy", "scenario", "experiment_id"], dropna=False)[agg_cols]
        .mean()
        .reset_index()
    )

    if not perf_metrics.empty:
        exp_summary = exp_summary.merge(
            perf_metrics,
            on=["policy", "deploy", "scenario", "experiment_id"],
            how="left",
        )
    return exp_summary


def build_policy_comparison(exp_summary: pd.DataFrame) -> pd.DataFrame:
    if exp_summary.empty:
        return pd.DataFrame()

    metrics = [
        "RTT_p95",
        "Jitter_p95",
        "MTP_est_p95",
        "PositionError_p95",
        "CPU_p95",
        "Memory_p95",
    ]

    rows = []
    for (deploy, scenario), g in exp_summary.groupby(["deploy", "scenario"], dropna=False):
        d = g[g["policy"] == "Disable"]
        e = g[g["policy"] == "Exponential"]
        if d.empty or e.empty:
            continue
        d_row = d.iloc[0]
        e_row = e.iloc[0]
        for m in metrics:
            d_val = d_row.get(m, np.nan)
            e_val = e_row.get(m, np.nan)
            if pd.isna(d_val) or pd.isna(e_val):
                continue
            improve_pct = (d_val - e_val) / d_val * 100.0 if d_val != 0 else np.nan
            rows.append(
                {
                    "deploy": deploy,
                    "scenario": scenario,
                    "metric": m,
                    "Disable": d_val,
                    "Exponential": e_val,
                    "Exponential_vs_Disable_improve_pct": improve_pct,
                }
            )

    return pd.DataFrame(rows)


def build_base_injected_comparison(exp_summary: pd.DataFrame) -> pd.DataFrame:
    if exp_summary.empty:
        return pd.DataFrame()

    metrics = [
        "RTT_p95",
        "Jitter_p95",
        "MTP_est_p95",
        "PositionError_p95",
        "CPU_p95",
        "Memory_p95",
    ]

    rows = []
    for (policy, deploy), g in exp_summary.groupby(["policy", "deploy"], dropna=False):
        base = g[g["scenario"] == "base"]
        injected = g[g["scenario"] == "injected"]
        if base.empty or injected.empty:
            continue
        b_row = base.iloc[0]
        i_row = injected.iloc[0]
        for m in metrics:
            b_val = b_row.get(m, np.nan)
            i_val = i_row.get(m, np.nan)
            if pd.isna(b_val) or pd.isna(i_val):
                continue
            delta_pct = (i_val - b_val) / b_val * 100.0 if b_val != 0 else np.nan
            rows.append(
                {
                    "policy": policy,
                    "deploy": deploy,
                    "metric": m,
                    "base": b_val,
                    "injected": i_val,
                    "injected_vs_base_change_pct": delta_pct,
                }
            )
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="Calculate metrics from aligned experiment data.")
    parser.add_argument(
        "--processed-dir",
        default=str(Path(__file__).resolve().parents[1] / "analysis_output" / "processed"),
        help="Directory generated by preprocess_align_data.py",
    )
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).resolve().parents[1] / "analysis_output" / "metrics"),
        help="Directory to write metrics CSV files.",
    )
    parser.add_argument(
        "--steady-start-s",
        type=float,
        default=20.0,
        help="Steady-state window start in elapsed seconds.",
    )
    parser.add_argument(
        "--steady-end-s",
        type=float,
        default=110.0,
        help="Steady-state window end in elapsed seconds.",
    )
    args = parser.parse_args()

    processed_dir = Path(args.processed_dir).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    aligned_path = processed_dir / "aligned_client_server_perf.csv"
    perf_path = processed_dir / "server_perf_clean.csv"

    aligned_df = pd.read_csv(aligned_path) if aligned_path.exists() else pd.DataFrame()
    perf_df = pd.read_csv(perf_path) if perf_path.exists() else pd.DataFrame()

    aligned_df = with_elapsed_seconds(aligned_df, "Time_ms")
    perf_df = with_elapsed_seconds(perf_df, "Time_ms")

    aligned_df = filter_steady_window(aligned_df, args.steady_start_s, args.steady_end_s)
    perf_df = filter_steady_window(perf_df, args.steady_start_s, args.steady_end_s)

    client_metrics = build_client_metrics(aligned_df)
    perf_metrics = build_server_perf_metrics(perf_df)
    exp_summary = build_experiment_summary(client_metrics, perf_metrics)
    policy_comparison = build_policy_comparison(exp_summary)
    base_injected_comparison = build_base_injected_comparison(exp_summary)

    client_metrics.to_csv(output_dir / "metrics_per_client.csv", index=False)
    perf_metrics.to_csv(output_dir / "metrics_server_perf.csv", index=False)
    exp_summary.to_csv(output_dir / "metrics_per_experiment.csv", index=False)
    policy_comparison.to_csv(output_dir / "comparison_disable_vs_exponential.csv", index=False)
    base_injected_comparison.to_csv(output_dir / "comparison_base_vs_injected.csv", index=False)

    print(f"Saved: {output_dir / 'metrics_per_client.csv'} ({len(client_metrics)} rows)")
    print(f"Saved: {output_dir / 'metrics_server_perf.csv'} ({len(perf_metrics)} rows)")
    print(f"Saved: {output_dir / 'metrics_per_experiment.csv'} ({len(exp_summary)} rows)")
    print(f"Saved: {output_dir / 'comparison_disable_vs_exponential.csv'} ({len(policy_comparison)} rows)")
    print(f"Saved: {output_dir / 'comparison_base_vs_injected.csv'} ({len(base_injected_comparison)} rows)")


if __name__ == "__main__":
    main()
