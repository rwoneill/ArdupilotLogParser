"""Core parser: reads ArduPilot .bin/.log files into pandas DataFrames."""

from __future__ import annotations

import pathlib
from typing import Optional

import pandas as pd
from pymavlink import mavutil


def list_message_types(log_path: str | pathlib.Path) -> list[str]:
    """Return sorted list of all message type names present in a log file."""
    mlog = mavutil.mavlink_connection(str(log_path), robust_parsing=True)
    types: set[str] = set()
    while True:
        msg = mlog.recv_match(blocking=False)
        if msg is None:
            break
        msg_type = msg.get_type()
        if msg_type != "BAD_DATA":
            types.add(msg_type)
    return sorted(types)


def parse_messages(
    log_path: str | pathlib.Path,
    msg_types: Optional[list[str]] = None,
) -> dict[str, pd.DataFrame]:
    """Parse a log file and return a dict of {message_type: DataFrame}.

    Args:
        log_path: Path to a .bin or .log file.
        msg_types: List of message types to extract (e.g. ["ATT", "GPS"]).
                   If None, extracts ALL message types.

    Returns:
        Dict mapping message type name to a DataFrame of all instances.
    """
    log_path = pathlib.Path(log_path)
    if not log_path.exists():
        raise FileNotFoundError(f"Log file not found: {log_path}")

    mlog = mavutil.mavlink_connection(str(log_path), robust_parsing=True)

    # Collect rows per message type
    data: dict[str, list[dict]] = {}

    while True:
        if msg_types:
            msg = mlog.recv_match(type=msg_types, blocking=False)
        else:
            msg = mlog.recv_match(blocking=False)
        if msg is None:
            break

        msg_type = msg.get_type()
        if msg_type in ("FMT", "FMTU", "MULT", "ISBD", "BAD_DATA"):
            continue

        row = msg.to_dict()
        row.pop("mavpackettype", None)

        # Convert timestamp microseconds to seconds for readability
        if "TimeUS" in row:
            row["TimeS"] = row["TimeUS"] / 1_000_000.0

        data.setdefault(msg_type, []).append(row)

    # Build DataFrames
    frames: dict[str, pd.DataFrame] = {}
    for name, rows in data.items():
        df = pd.DataFrame(rows)
        # Sort by time if available
        if "TimeUS" in df.columns:
            df = df.sort_values("TimeUS").reset_index(drop=True)
        frames[name] = df

    return frames


def get_summary(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Return a summary DataFrame listing each message type and its row count."""
    rows = [
        {"MessageType": name, "RowCount": len(df), "Columns": ", ".join(df.columns)}
        for name, df in sorted(frames.items())
    ]
    return pd.DataFrame(rows)
