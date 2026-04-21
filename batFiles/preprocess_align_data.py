import argparse
import re
from pathlib import Path

import pandas as pd


CLIENT_COLUMNS = ["Time_ms", "RTT_ms", "Jitter_ms", "LocX", "LocY", "LocZ"]
SERVER_COLUMNS = ["Time_ms", "LocX", "LocY", "LocZ"]
PERF_COLUMNS = ["Time_ms", "CPU_Percent", "Memory_MB"]


def infer_scenario(stem_lower: str) -> str:
    if "base" in stem_lower:
        return "base"
    if "injected" in stem_lower:
        return "injected"
    return "load10"


def infer_client_id(stem_lower: str) -> str:
    m = re.search(r"client_(\d+)", stem_lower)
    if m:
        return m.group(1)
    if "client_base" in stem_lower:
        return "base"
    if "client_injected" in stem_lower:
        return "injected"
    return "unknown"


def classify_csv(stem_lower: str) -> str:
    if "backup" in stem_lower:
        return "ignore"

    if stem_lower.startswith("client") and "record" in stem_lower:
        return "client_record"

    if stem_lower.startswith("server") and "record" in stem_lower:
        return "server_record"

    if stem_lower.startswith("server"):
        return "server_perf"

    return "ignore"


def clean_frame(df: pd.DataFrame, numeric_columns):
    out = df.copy()
    for col in numeric_columns:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    out = out.dropna(subset=[c for c in numeric_columns if c in out.columns])
    return out


def read_csv_safe(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8", engine="python")


def load_all_tables(project_root: Path):
    client_rows = []
    server_rows = []
    perf_rows = []
    index_rows = []

    policies = ["Disable", "Exponential"]
    deploy_map = {
        "TestLocalLogs": "local",
        "TestRemoteLogs": "remote",
    }

    for policy in policies:
        base = project_root / policy / "Windows"
        if not base.exists():
            continue

        for folder_name, deploy in deploy_map.items():
            logs_dir = base / folder_name
            if not logs_dir.exists():
                continue

            for csv_file in sorted(logs_dir.glob("*.csv")):
                stem_lower = csv_file.stem.lower()
                table_type = classify_csv(stem_lower)
                if table_type == "ignore":
                    continue

                scenario = infer_scenario(stem_lower)
                client_id = infer_client_id(stem_lower) if table_type == "client_record" else "server"
                experiment_id = f"{policy}_{deploy}_{scenario}"

                index_rows.append(
                    {
                        "policy": policy,
                        "deploy": deploy,
                        "scenario": scenario,
                        "client_id": client_id,
                        "table_type": table_type,
                        "experiment_id": experiment_id,
                        "file_name": csv_file.name,
                        "file_path": str(csv_file),
                    }
                )

                df = read_csv_safe(csv_file)

                if table_type == "client_record":
                    missing = [c for c in CLIENT_COLUMNS if c not in df.columns]
                    if missing:
                        continue
                    df = clean_frame(df, CLIENT_COLUMNS)
                    df = df[CLIENT_COLUMNS].drop_duplicates().sort_values("Time_ms")
                    df["policy"] = policy
                    df["deploy"] = deploy
                    df["scenario"] = scenario
                    df["client_id"] = client_id
                    df["experiment_id"] = experiment_id
                    client_rows.append(df)

                elif table_type == "server_record":
                    missing = [c for c in SERVER_COLUMNS if c not in df.columns]
                    if missing:
                        continue
                    df = clean_frame(df, SERVER_COLUMNS)
                    df = df[SERVER_COLUMNS].drop_duplicates().sort_values("Time_ms")
                    df["policy"] = policy
                    df["deploy"] = deploy
                    df["scenario"] = scenario
                    df["experiment_id"] = experiment_id
                    server_rows.append(df)

                elif table_type == "server_perf":
                    if "AbsoluteTime_ms" in df.columns:
                        df = df.rename(columns={"AbsoluteTime_ms": "Time_ms"})
                    missing = [c for c in PERF_COLUMNS if c not in df.columns]
                    if missing:
                        continue
                    df = clean_frame(df, PERF_COLUMNS)
                    df = df[PERF_COLUMNS].drop_duplicates().sort_values("Time_ms")
                    df["policy"] = policy
                    df["deploy"] = deploy
                    df["scenario"] = scenario
                    df["experiment_id"] = experiment_id
                    perf_rows.append(df)

    index_df = pd.DataFrame(index_rows)
    client_df = pd.concat(client_rows, ignore_index=True) if client_rows else pd.DataFrame()
    server_df = pd.concat(server_rows, ignore_index=True) if server_rows else pd.DataFrame()
    perf_df = pd.concat(perf_rows, ignore_index=True) if perf_rows else pd.DataFrame()
    return index_df, client_df, server_df, perf_df


def align_tables(client_df: pd.DataFrame, server_df: pd.DataFrame, perf_df: pd.DataFrame) -> pd.DataFrame:
    if client_df.empty:
        return pd.DataFrame()

    aligned_parts = []
    key_cols = ["policy", "deploy", "scenario", "experiment_id"]

    for key, c_part in client_df.groupby(key_cols, dropna=False):
        key_dict = dict(zip(key_cols, key))

        s_part = server_df[
            (server_df["policy"] == key_dict["policy"])
            & (server_df["deploy"] == key_dict["deploy"])
            & (server_df["scenario"] == key_dict["scenario"])
        ].copy()

        p_part = perf_df[
            (perf_df["policy"] == key_dict["policy"])
            & (perf_df["deploy"] == key_dict["deploy"])
            & (perf_df["scenario"] == key_dict["scenario"])
        ].copy()

        part = c_part.sort_values("Time_ms").copy()
        part = part.rename(columns={
            "LocX": "ClientLocX",
            "LocY": "ClientLocY",
            "LocZ": "ClientLocZ",
        })

        if not s_part.empty:
            s_part = s_part.sort_values("Time_ms").rename(
                columns={
                    "Time_ms": "ServerTime_ms",
                    "LocX": "ServerLocX",
                    "LocY": "ServerLocY",
                    "LocZ": "ServerLocZ",
                }
            )
            part = pd.merge_asof(
                part,
                s_part[["ServerTime_ms", "ServerLocX", "ServerLocY", "ServerLocZ"]],
                left_on="Time_ms",
                right_on="ServerTime_ms",
                direction="backward",
                tolerance=250,
            )

        if not p_part.empty:
            p_part = p_part.sort_values("Time_ms").rename(columns={"Time_ms": "PerfTime_ms"})
            part = pd.merge_asof(
                part,
                p_part[["PerfTime_ms", "CPU_Percent", "Memory_MB"]],
                left_on="Time_ms",
                right_on="PerfTime_ms",
                direction="nearest",
                tolerance=2000,
            )

        if "ServerTime_ms" in part.columns:
            part["MTP_est_ms"] = part["Time_ms"] - part["ServerTime_ms"]
        else:
            part["MTP_est_ms"] = pd.NA

        aligned_parts.append(part)

    if not aligned_parts:
        return pd.DataFrame()

    aligned_df = pd.concat(aligned_parts, ignore_index=True)
    return aligned_df


def main():
    parser = argparse.ArgumentParser(description="Preprocess, clean, and align experiment CSV data.")
    parser.add_argument(
        "--project-root",
        default=str(Path(__file__).resolve().parents[1]),
        help="Project root containing Disable/ and Exponential/ folders.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).resolve().parents[1] / "analysis_output" / "processed"),
        help="Directory to save cleaned and aligned CSV files.",
    )
    args = parser.parse_args()

    project_root = Path(args.project_root).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    index_df, client_df, server_df, perf_df = load_all_tables(project_root)
    aligned_df = align_tables(client_df, server_df, perf_df)

    index_df.to_csv(output_dir / "experiment_index.csv", index=False)
    client_df.to_csv(output_dir / "client_records_clean.csv", index=False)
    server_df.to_csv(output_dir / "server_records_clean.csv", index=False)
    perf_df.to_csv(output_dir / "server_perf_clean.csv", index=False)
    aligned_df.to_csv(output_dir / "aligned_client_server_perf.csv", index=False)

    print(f"Saved: {output_dir / 'experiment_index.csv'} ({len(index_df)} rows)")
    print(f"Saved: {output_dir / 'client_records_clean.csv'} ({len(client_df)} rows)")
    print(f"Saved: {output_dir / 'server_records_clean.csv'} ({len(server_df)} rows)")
    print(f"Saved: {output_dir / 'server_perf_clean.csv'} ({len(perf_df)} rows)")
    print(f"Saved: {output_dir / 'aligned_client_server_perf.csv'} ({len(aligned_df)} rows)")


if __name__ == "__main__":
    main()
