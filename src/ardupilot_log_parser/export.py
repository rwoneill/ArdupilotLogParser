"""Export parsed log data to CSV and XLSX files."""

from __future__ import annotations

import pathlib

import pandas as pd


def export_csv(
    frames: dict[str, pd.DataFrame],
    output_dir: str | pathlib.Path,
    prefix: str = "",
) -> list[pathlib.Path]:
    """Export each message type as a separate CSV file.

    Returns list of paths written.
    """
    output_dir = pathlib.Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    written: list[pathlib.Path] = []
    for name, df in sorted(frames.items()):
        filename = f"{prefix}{name}.csv" if prefix else f"{name}.csv"
        path = output_dir / filename
        df.to_csv(path, index=False)
        written.append(path)

    return written


def export_xlsx(
    frames: dict[str, pd.DataFrame],
    output_path: str | pathlib.Path,
    include_summary: bool = True,
) -> pathlib.Path:
    """Export all message types into one XLSX workbook (one sheet per type).

    Sheet names are truncated to 31 chars (Excel limit).
    A _Summary sheet is added first with message counts.
    """
    output_path = pathlib.Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        if include_summary:
            summary_rows = [
                {"MessageType": name, "RowCount": len(df), "Columns": ", ".join(df.columns)}
                for name, df in sorted(frames.items())
            ]
            pd.DataFrame(summary_rows).to_excel(writer, sheet_name="_Summary", index=False)

        for name, df in sorted(frames.items()):
            sheet_name = name[:31]  # Excel 31-char limit
            df.to_excel(writer, sheet_name=sheet_name, index=False)

    return output_path


def export_single_csv(
    frames: dict[str, pd.DataFrame],
    output_path: str | pathlib.Path,
) -> pathlib.Path:
    """Merge all message types into one CSV with a MsgType column.

    Useful for feeding into LLMs as a single file. Messages are interleaved
    by TimeUS so the file reads chronologically.
    """
    output_path = pathlib.Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    all_rows: list[pd.DataFrame] = []
    for name, df in frames.items():
        tagged = df.copy()
        tagged.insert(0, "MsgType", name)
        all_rows.append(tagged)

    if not all_rows:
        pd.DataFrame().to_csv(output_path, index=False)
        return output_path

    merged = pd.concat(all_rows, ignore_index=True)
    if "TimeUS" in merged.columns:
        merged = merged.sort_values("TimeUS").reset_index(drop=True)

    merged.to_csv(output_path, index=False)
    return output_path
