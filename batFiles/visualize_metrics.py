import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def build_group_label(df: pd.DataFrame) -> pd.Series:
    return df["policy"].astype(str) + "-" + df["deploy"].astype(str) + "-" + df["scenario"].astype(str)


def build_short_label(df: pd.DataFrame) -> pd.Series:
    return df["policy"].astype(str) + "-" + df["deploy"].astype(str)


def with_elapsed_seconds(df: pd.DataFrame, time_col: str) -> pd.DataFrame:
    if df.empty or time_col not in df.columns:
        return df
    out = df.copy()
    out[time_col] = pd.to_numeric(out[time_col], errors="coerce")
    out = out.dropna(subset=[time_col])
    out["Elapsed_s"] = out.groupby(["policy", "deploy", "scenario", "experiment_id"], dropna=False)[time_col].transform(
        lambda x: (x - x.min()) / 1000.0
    )
    return out


def filter_steady_window(df: pd.DataFrame, start_s: float, end_s: float) -> pd.DataFrame:
    if df.empty or "Elapsed_s" not in df.columns:
        return df
    return df[(df["Elapsed_s"] >= start_s) & (df["Elapsed_s"] <= end_s)].copy()


def plot_cdf(ax, series_dict, title, xlabel):
    for label, s in series_dict.items():
        values = pd.to_numeric(s, errors="coerce").dropna().values
        if len(values) == 0:
            continue
        values = np.sort(values)
        y = np.arange(1, len(values) + 1) / len(values)
        ax.plot(values, y, label=label)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("CDF")
    ax.grid(alpha=0.3)
    if series_dict:
        ax.legend(fontsize=8)


def save_rtt_jitter_cdf(aligned_df: pd.DataFrame, out_dir: Path):
    if aligned_df.empty:
        return

    for scenario in ["base", "injected", "load10"]:
        part = aligned_df[aligned_df["scenario"] == scenario].copy()
        if part.empty:
            continue

        part["group"] = build_short_label(part)
        groups = sorted(part["group"].dropna().unique())
        rtt_dict = {g: part.loc[part["group"] == g, "RTT_ms"] for g in groups}
        jit_dict = {g: part.loc[part["group"] == g, "Jitter_ms"] for g in groups}

        fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
        plot_cdf(axes[0], rtt_dict, f"RTT CDF ({scenario})", "RTT (ms)")
        plot_cdf(axes[1], jit_dict, f"Jitter CDF ({scenario})", "Jitter (ms)")
        fig.tight_layout()
        fig.savefig(out_dir / f"cdf_rtt_jitter_{scenario}.png", dpi=160)
        plt.close(fig)


def save_load10_boxplot(metrics_client: pd.DataFrame, metric_col: str, title: str, out_file: Path):
    if metrics_client.empty or metric_col not in metrics_client.columns:
        return

    df = metrics_client[metrics_client["scenario"] == "load10"].copy()
    if df.empty:
        return

    df["group"] = build_short_label(df)
    labels = sorted(df["group"].dropna().unique())
    data = [pd.to_numeric(df.loc[df["group"] == g, metric_col], errors="coerce").dropna().values for g in labels]
    data = [d for d in data if len(d) > 0]
    labels = [g for g in labels if len(pd.to_numeric(df.loc[df["group"] == g, metric_col], errors="coerce").dropna().values) > 0]

    if not data:
        return

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.boxplot(data, tick_labels=labels, showfliers=False)
    ax.set_title(title)
    ax.set_ylabel(metric_col)
    ax.tick_params(axis="x", rotation=20)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_file, dpi=160)
    plt.close(fig)


def save_single_client_bar(exp_metrics: pd.DataFrame, metric_col: str, scenario: str, out_file: Path):
    if exp_metrics.empty or metric_col not in exp_metrics.columns:
        return

    part = exp_metrics[exp_metrics["scenario"] == scenario].copy()
    if part.empty:
        return

    part["group"] = build_short_label(part)
    part = part.sort_values("group")

    x = np.arange(len(part))
    y = pd.to_numeric(part[metric_col], errors="coerce").values
    labels = part["group"].tolist()

    fig, ax = plt.subplots(figsize=(8, 4.8))
    bars = ax.bar(x, y, color="tab:blue", alpha=0.8)
    ax.set_title(f"{metric_col} ({scenario})")
    ax.set_ylabel(metric_col)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=20)
    ax.grid(axis="y", alpha=0.3)

    for bar, val in zip(bars, y):
        if np.isnan(val):
            continue
        ax.text(bar.get_x() + bar.get_width() / 2.0, val, f"{val:.1f}", ha="center", va="bottom", fontsize=8)

    fig.tight_layout()
    fig.savefig(out_file, dpi=160)
    plt.close(fig)


def save_perf_trends(perf_df: pd.DataFrame, out_dir: Path):
    if perf_df.empty:
        return

    df = perf_df.copy()
    df["group"] = build_group_label(df)
    for group, g in df.groupby("group", dropna=False):
        g = g.sort_values("Time_ms")
        if g.empty:
            continue

        t0 = g["Time_ms"].iloc[0]
        x = (g["Time_ms"] - t0) / 1000.0

        fig, ax1 = plt.subplots(figsize=(10, 4.5))
        ax1.plot(x, g["CPU_Percent"], color="tab:red", label="CPU %")
        ax1.set_xlabel("Elapsed Time (s)")
        ax1.set_ylabel("CPU %", color="tab:red")
        ax1.tick_params(axis="y", labelcolor="tab:red")
        ax1.grid(alpha=0.3)

        ax2 = ax1.twinx()
        ax2.plot(x, g["Memory_MB"], color="tab:blue", label="Memory MB")
        ax2.set_ylabel("Memory (MB)", color="tab:blue")
        ax2.tick_params(axis="y", labelcolor="tab:blue")

        plt.title(f"Server Performance Trend: {group}")
        fig.tight_layout()
        safe_name = group.replace("/", "_").replace(" ", "_")
        fig.savefig(out_dir / f"perf_trend_{safe_name}.png", dpi=160)
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Generate visualization figures from metrics and processed data.")
    parser.add_argument(
        "--processed-dir",
        default=str(Path(__file__).resolve().parents[1] / "analysis_output" / "processed"),
        help="Directory generated by preprocess_align_data.py",
    )
    parser.add_argument(
        "--metrics-dir",
        default=str(Path(__file__).resolve().parents[1] / "analysis_output" / "metrics"),
        help="Directory generated by analyze_metrics.py",
    )
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).resolve().parents[1] / "analysis_output" / "figures"),
        help="Directory to save visualization images.",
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
    metrics_dir = Path(args.metrics_dir).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    aligned_path = processed_dir / "aligned_client_server_perf.csv"
    perf_path = processed_dir / "server_perf_clean.csv"
    metrics_client_path = metrics_dir / "metrics_per_client.csv"
    metrics_experiment_path = metrics_dir / "metrics_per_experiment.csv"

    aligned_df = pd.read_csv(aligned_path) if aligned_path.exists() else pd.DataFrame()
    perf_df = pd.read_csv(perf_path) if perf_path.exists() else pd.DataFrame()
    metrics_client = pd.read_csv(metrics_client_path) if metrics_client_path.exists() else pd.DataFrame()
    metrics_experiment = pd.read_csv(metrics_experiment_path) if metrics_experiment_path.exists() else pd.DataFrame()

    aligned_df = with_elapsed_seconds(aligned_df, "Time_ms")
    perf_df = with_elapsed_seconds(perf_df, "Time_ms")
    aligned_df = filter_steady_window(aligned_df, args.steady_start_s, args.steady_end_s)
    perf_df = filter_steady_window(perf_df, args.steady_start_s, args.steady_end_s)

    save_rtt_jitter_cdf(aligned_df, output_dir)
    save_single_client_bar(metrics_experiment, "RTT_p95", "base", output_dir / "bar_rtt_p95_base.png")
    save_single_client_bar(metrics_experiment, "RTT_p95", "injected", output_dir / "bar_rtt_p95_injected.png")
    save_single_client_bar(metrics_experiment, "Jitter_p95", "base", output_dir / "bar_jitter_p95_base.png")
    save_single_client_bar(metrics_experiment, "Jitter_p95", "injected", output_dir / "bar_jitter_p95_injected.png")
    save_single_client_bar(metrics_experiment, "MTP_est_p95", "base", output_dir / "bar_mtp_p95_base.png")
    save_single_client_bar(metrics_experiment, "MTP_est_p95", "injected", output_dir / "bar_mtp_p95_injected.png")
    save_single_client_bar(metrics_experiment, "CPU_p95", "base", output_dir / "bar_cpu_p95_base.png")
    save_single_client_bar(metrics_experiment, "CPU_p95", "injected", output_dir / "bar_cpu_p95_injected.png")
    save_single_client_bar(metrics_experiment, "Memory_p95", "base", output_dir / "bar_memory_p95_base.png")
    save_single_client_bar(metrics_experiment, "Memory_p95", "injected", output_dir / "bar_memory_p95_injected.png")

    save_load10_boxplot(metrics_client, "RTT_p95", "RTT p95 (load10)", output_dir / "boxplot_load10_rtt_p95.png")
    save_load10_boxplot(metrics_client, "Jitter_p95", "Jitter p95 (load10)", output_dir / "boxplot_load10_jitter_p95.png")
    save_load10_boxplot(metrics_client, "MTP_est_p95", "MTP p95 (load10)", output_dir / "boxplot_load10_mtp_p95.png")
    save_load10_boxplot(
        metrics_client,
        "PositionError_p95",
        "Position Error p95 (load10)",
        output_dir / "boxplot_load10_position_error_p95.png",
    )
    save_perf_trends(perf_df, output_dir)

    print(f"Figures saved to: {output_dir}")


if __name__ == "__main__":
    main()
