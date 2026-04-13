"""CLI entry point for ardupilot-log-parser."""

from __future__ import annotations

import argparse
import sys
import pathlib

from ardupilot_log_parser.parser import list_message_types, parse_messages, get_summary
from ardupilot_log_parser.export import export_csv, export_xlsx, export_single_csv


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="ardupilot-log-parser",
        description="Parse ArduPilot .bin/.log files and export to CSV or XLSX.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # --- list ---
    p_list = sub.add_parser("list", help="List all message types in a log file.")
    p_list.add_argument("logfile", help="Path to .bin or .log file")

    # --- summary ---
    p_summary = sub.add_parser("summary", help="Show message type summary with row counts.")
    p_summary.add_argument("logfile", help="Path to .bin or .log file")

    # --- export ---
    p_export = sub.add_parser("export", help="Export log data to CSV or XLSX.")
    p_export.add_argument("logfile", help="Path to .bin or .log file")
    p_export.add_argument(
        "-f", "--format",
        choices=["csv", "xlsx", "single-csv"],
        default="csv",
        help="Output format (default: csv). "
             "'csv' = one file per message type, "
             "'xlsx' = one workbook with sheets, "
             "'single-csv' = one merged CSV (good for LLMs).",
    )
    p_export.add_argument(
        "-o", "--output",
        default=None,
        help="Output path. For 'csv': directory (default: ./output/). "
             "For 'xlsx'/'single-csv': file path (default: ./output/<logname>.xlsx or .csv).",
    )
    p_export.add_argument(
        "-t", "--types",
        nargs="+",
        default=None,
        help="Message types to export (e.g. ATT GPS BATT). Default: all.",
    )

    args = parser.parse_args(argv)

    if args.command == "list":
        types = list_message_types(args.logfile)
        print(f"Found {len(types)} message types:\n")
        for t in types:
            print(f"  {t}")

    elif args.command == "summary":
        frames = parse_messages(args.logfile)
        summary = get_summary(frames)
        print(summary.to_string(index=False))

    elif args.command == "export":
        log_path = pathlib.Path(args.logfile)
        stem = log_path.stem

        print(f"Parsing {log_path.name}...", end=" ", flush=True)
        frames = parse_messages(args.logfile, msg_types=args.types)
        total_rows = sum(len(df) for df in frames.values())
        print(f"done. {len(frames)} message types, {total_rows:,} rows total.")

        if args.format == "csv":
            out_dir = pathlib.Path(args.output) if args.output else pathlib.Path("output") / stem
            written = export_csv(frames, out_dir, prefix=f"{stem}_")
            print(f"Wrote {len(written)} CSV files to {out_dir}/")
            for p in written:
                print(f"  {p.name}")

        elif args.format == "xlsx":
            out_path = (
                pathlib.Path(args.output)
                if args.output
                else pathlib.Path("output") / f"{stem}.xlsx"
            )
            written = export_xlsx(frames, out_path)
            print(f"Wrote {written}")

        elif args.format == "single-csv":
            out_path = (
                pathlib.Path(args.output)
                if args.output
                else pathlib.Path("output") / f"{stem}_merged.csv"
            )
            written = export_single_csv(frames, out_path)
            print(f"Wrote {written}")


if __name__ == "__main__":
    main()
