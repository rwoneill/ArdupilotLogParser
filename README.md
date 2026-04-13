# ArduPilot Log Parser

Parse ArduPilot `.bin` / `.log` files and export to CSV or XLSX for analysis — especially useful for feeding flight data into LLMs.

## Install

```bash
pip install -e .
```

## Usage

### List available message types

```bash
ardupilot-log-parser list flight.bin
```

### Show summary (message types + row counts)

```bash
ardupilot-log-parser summary flight.bin
```

### Export to CSV (one file per message type)

```bash
ardupilot-log-parser export flight.bin
ardupilot-log-parser export flight.bin -t ATT GPS BATT   # specific types only
ardupilot-log-parser export flight.bin -o my_output/      # custom output dir
```

### Export to XLSX (one workbook, one sheet per message type)

```bash
ardupilot-log-parser export flight.bin -f xlsx
```

### Export to single merged CSV (best for LLMs)

```bash
ardupilot-log-parser export flight.bin -f single-csv
```

This interleaves all message types chronologically with a `MsgType` column — ideal for pasting into ChatGPT, Claude, etc.

## Common Message Types

| Message | Data |
|---------|------|
| `ATT` | Attitude — roll, pitch, yaw |
| `GPS` | Position, speed, satellite count |
| `BATT` | Battery voltage, current, remaining % |
| `IMU` | Raw accelerometer + gyroscope |
| `RCIN` | RC transmitter inputs |
| `RCOU` | Servo/motor outputs |
| `MODE` | Flight mode changes |
| `ERR` | Error/failsafe events |
| `CTUN` | Control tuning |
| `NTUN` | Navigation tuning |

## Python API

```python
from ardupilot_log_parser.parser import parse_messages
from ardupilot_log_parser.export import export_xlsx

frames = parse_messages("flight.bin", msg_types=["ATT", "GPS"])
export_xlsx(frames, "flight_data.xlsx")

# Or work with DataFrames directly
att = frames["ATT"]
print(att[["TimeS", "Roll", "Pitch", "Yaw"]].describe())
```

## License

MIT
