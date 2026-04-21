import argparse
import csv
import re
from pathlib import Path


# Client lines include RTT and Jitter.
CLIENT_RECORD_RE = re.compile(
    r"ClientRecord---Time:\s*([\d,]+),\s*RTT:\s*(-?\d+(?:\.\d+)?),\s*Jitter:\s*(-?\d+(?:\.\d+)?),\s*Location:\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)"
)

# Server lines may be logged as "SeverRecord" in current project output.
SERVER_RECORD_RE = re.compile(
    r"(?:SeverRecord|ServerRecord)---Time:\s*([\d,]+),\s*Location:\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)"
)


def normalize_time(raw: str) -> str:
    return raw.replace(",", "")


def extract_client_records(log_path: Path):
    rows = []
    with log_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            m = CLIENT_RECORD_RE.search(line)
            if not m:
                continue
            rows.append([
                normalize_time(m.group(1)),
                m.group(2),
                m.group(3),
                m.group(4),
                m.group(5),
                m.group(6),
            ])
    return rows


def extract_server_records(log_path: Path):
    rows = []
    with log_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            m = SERVER_RECORD_RE.search(line)
            if not m:
                continue
            rows.append([
                normalize_time(m.group(1)),
                m.group(2),
                m.group(3),
                m.group(4),
            ])
    return rows


def write_csv(csv_path: Path, header, rows):
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def process_log(log_path: Path, output_dir: Path):
    name = log_path.name.lower()

    if name.startswith("client"):
        rows = extract_client_records(log_path)
        header = ["Time_ms", "RTT_ms", "Jitter_ms", "LocX", "LocY", "LocZ"]
    elif name.startswith("server"):
        rows = extract_server_records(log_path)
        header = ["Time_ms", "LocX", "LocY", "LocZ"]
    else:
        return False, 0, None

    csv_name = f"{log_path.stem}_record.csv"
    csv_path = output_dir / csv_name
    write_csv(csv_path, header, rows)
    return True, len(rows), csv_path


def main():
    parser = argparse.ArgumentParser(
        description="Extract ClientRecord/SeverRecord lines from TestLocalLogs to CSV."
    )
    parser.add_argument(
        "--logs-dir",
        default="TestLocalLogs",
        help="Path to log folder (default: TestLocalLogs)",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="CSV output folder (default: same as logs folder)",
    )
    args = parser.parse_args()

    logs_dir = Path(args.logs_dir).resolve()
    output_dir = Path(args.output_dir).resolve() if args.output_dir else logs_dir

    if not logs_dir.exists() or not logs_dir.is_dir():
        raise SystemExit(f"Logs folder not found: {logs_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)

    log_files = sorted(logs_dir.glob("*.log"))
    if not log_files:
        raise SystemExit(f"No .log files found in: {logs_dir}")

    handled_count = 0
    for log_path in log_files:
        handled, row_count, csv_path = process_log(log_path, output_dir)
        if not handled:
            continue
        handled_count += 1
        print(f"{log_path.name} -> {csv_path.name} ({row_count} rows)")

    if handled_count == 0:
        raise SystemExit("No client/server log files were processed.")


if __name__ == "__main__":
    main()
