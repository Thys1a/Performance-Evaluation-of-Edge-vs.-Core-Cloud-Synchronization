import argparse
from pathlib import Path

import numpy as np
import pandas as pd


CORE_METRICS = [
    "RTT_p95",
    "Jitter_p95",
    "MTP_est_p95",
    "PositionError_p95",
    "CPU_p95",
    "Memory_p95",
]


def relative_change(old_val, new_val):
    if pd.isna(old_val) or pd.isna(new_val) or old_val == 0:
        return np.nan
    return (new_val - old_val) / old_val * 100.0


def disable_vs_exponential(exp_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (deploy, scenario), g in exp_df.groupby(["deploy", "scenario"], dropna=False):
        d = g[g["policy"] == "Disable"]
        e = g[g["policy"] == "Exponential"]
        if d.empty or e.empty:
            continue
        d_row = d.iloc[0]
        e_row = e.iloc[0]
        for m in CORE_METRICS:
            d_val = d_row.get(m, np.nan)
            e_val = e_row.get(m, np.nan)
            rows.append(
                {
                    "deploy": deploy,
                    "scenario": scenario,
                    "metric": m,
                    "Disable": d_val,
                    "Exponential": e_val,
                    "Exponential_vs_Disable_change_pct": relative_change(d_val, e_val),
                }
            )
    return pd.DataFrame(rows)


def base_vs_injected(exp_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (policy, deploy), g in exp_df.groupby(["policy", "deploy"], dropna=False):
        b = g[g["scenario"] == "base"]
        i = g[g["scenario"] == "injected"]
        if b.empty or i.empty:
            continue
        b_row = b.iloc[0]
        i_row = i.iloc[0]
        for m in CORE_METRICS:
            b_val = b_row.get(m, np.nan)
            i_val = i_row.get(m, np.nan)
            rows.append(
                {
                    "policy": policy,
                    "deploy": deploy,
                    "metric": m,
                    "base": b_val,
                    "injected": i_val,
                    "injected_vs_base_change_pct": relative_change(b_val, i_val),
                }
            )
    return pd.DataFrame(rows)


def single_vs_load10(exp_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (policy, deploy), g in exp_df.groupby(["policy", "deploy"], dropna=False):
        b = g[g["scenario"] == "base"]
        l = g[g["scenario"] == "load10"]
        if b.empty or l.empty:
            continue
        b_row = b.iloc[0]
        l_row = l.iloc[0]
        for m in CORE_METRICS:
            b_val = b_row.get(m, np.nan)
            l_val = l_row.get(m, np.nan)
            rows.append(
                {
                    "policy": policy,
                    "deploy": deploy,
                    "metric": m,
                    "base": b_val,
                    "load10": l_val,
                    "load10_vs_base_change_pct": relative_change(b_val, l_val),
                }
            )
    return pd.DataFrame(rows)


def edge_vs_core(exp_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (policy, scenario), g in exp_df.groupby(["policy", "scenario"], dropna=False):
        local = g[g["deploy"] == "local"]
        remote = g[g["deploy"] == "remote"]
        if local.empty or remote.empty:
            continue
        l_row = local.iloc[0]
        r_row = remote.iloc[0]
        for m in CORE_METRICS:
            l_val = l_row.get(m, np.nan)
            r_val = r_row.get(m, np.nan)
            rows.append(
                {
                    "policy": policy,
                    "scenario": scenario,
                    "metric": m,
                    "local_edge": l_val,
                    "remote_core": r_val,
                    "remote_vs_local_change_pct": relative_change(l_val, r_val),
                }
            )
    return pd.DataFrame(rows)


def load10_server_perf_focus(exp_df: pd.DataFrame) -> pd.DataFrame:
    cols = ["policy", "deploy", "scenario", "CPU_mean", "CPU_p95", "CPU_max", "Memory_mean", "Memory_p95", "Memory_max"]
    keep = [c for c in cols if c in exp_df.columns]
    out = exp_df[exp_df["scenario"] == "load10"][keep].copy()
    return out.sort_values(["deploy", "policy"]).reset_index(drop=True)


def to_md_table(df: pd.DataFrame, max_rows: int = 100) -> str:
    if df.empty:
        return "(no data)"
    part = df.head(max_rows).copy()
    for col in part.columns:
        if pd.api.types.is_float_dtype(part[col]):
            part[col] = part[col].map(lambda x: f"{x:.3f}" if pd.notna(x) else "")
    return part.to_markdown(index=False)


def write_markdown_report(
    out_path: Path,
    d2e: pd.DataFrame,
    b2i: pd.DataFrame,
    s2l: pd.DataFrame,
    e2c: pd.DataFrame,
    load10_perf: pd.DataFrame,
):
    lines = []
    lines.append("# Experiment Metric Report")
    lines.append("")
    lines.append("## Grouping Strategy")
    lines.append("- Main comparison: Disable vs Exponential under same deploy and scenario")
    lines.append("- In-policy comparison: base vs injected under same policy and deploy")
    lines.append("- Layered comparison: single-client (base/injected) and load10 are reported separately")
    lines.append("")

    lines.append("## Disable vs Exponential (same scenario)")
    lines.append(to_md_table(d2e, max_rows=200))
    lines.append("")

    lines.append("## Base vs Injected (same policy)")
    lines.append(to_md_table(b2i, max_rows=200))
    lines.append("")

    lines.append("## Base vs Load10 (same policy)")
    lines.append(to_md_table(s2l, max_rows=200))
    lines.append("")

    lines.append("## Edge vs Core (local vs remote, same policy/scenario)")
    lines.append(to_md_table(e2c, max_rows=200))
    lines.append("")

    lines.append("## Load10 Server Performance Focus")
    lines.append(to_md_table(load10_perf, max_rows=50))
    lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Export report-ready grouped comparison tables and markdown summary.")
    parser.add_argument(
        "--metrics-dir",
        default=str(Path(__file__).resolve().parents[1] / "analysis_output" / "metrics"),
        help="Directory containing metrics_per_experiment.csv",
    )
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).resolve().parents[1] / "analysis_output" / "report"),
        help="Directory to save report-ready outputs",
    )
    args = parser.parse_args()

    metrics_dir = Path(args.metrics_dir).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    exp_path = metrics_dir / "metrics_per_experiment.csv"
    if not exp_path.exists():
        raise SystemExit(f"Missing file: {exp_path}")

    exp_df = pd.read_csv(exp_path)

    d2e = disable_vs_exponential(exp_df)
    b2i = base_vs_injected(exp_df)
    s2l = single_vs_load10(exp_df)
    e2c = edge_vs_core(exp_df)
    load10_perf = load10_server_perf_focus(exp_df)

    d2e.to_csv(output_dir / "report_disable_vs_exponential.csv", index=False)
    b2i.to_csv(output_dir / "report_base_vs_injected.csv", index=False)
    s2l.to_csv(output_dir / "report_base_vs_load10.csv", index=False)
    e2c.to_csv(output_dir / "report_edge_vs_core.csv", index=False)
    load10_perf.to_csv(output_dir / "report_load10_server_performance.csv", index=False)
    write_markdown_report(output_dir / "report_summary.md", d2e, b2i, s2l, e2c, load10_perf)

    print(f"Saved: {output_dir / 'report_disable_vs_exponential.csv'} ({len(d2e)} rows)")
    print(f"Saved: {output_dir / 'report_base_vs_injected.csv'} ({len(b2i)} rows)")
    print(f"Saved: {output_dir / 'report_base_vs_load10.csv'} ({len(s2l)} rows)")
    print(f"Saved: {output_dir / 'report_edge_vs_core.csv'} ({len(e2c)} rows)")
    print(f"Saved: {output_dir / 'report_load10_server_performance.csv'} ({len(load10_perf)} rows)")
    print(f"Saved: {output_dir / 'report_summary.md'}")


if __name__ == "__main__":
    main()
