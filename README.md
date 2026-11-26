# Time‑Series Anomaly Detector

A lightweight, pure‑Python command‑line tool that flags statistically unlikely rows in a numeric time‑series CSV file using rolling z‑scores.

## Features

- **Zero external dependencies** – only the Python 3.11+ standard library.
- **Simple CSV input** – any file that can be read by `csv.DictReader`.
- **Configurable window & threshold** – control the sensitivity of the detector.
- **Optional JSON report** – write a machine‑readable list of anomalies.
- **Readable console output** – a concise table of flagged rows.

## Installation

```bash
# Clone the repository
git clone https://github.com/yourname/time-series-anomaly-detector.git
cd time-series-anomaly-detector

# Run the tool directly
python -m time_series_anomaly_detector --input data.csv --column value
```

No packaging is required; the single module `time_series_anomaly_detector.py` can be copied into any project.

## Usage

```bash
python -m time_series_anomaly_detector \
    --input path/to/data.csv \
    --column value \
    --window 30 \
    --threshold 3.0 \
    --output report.json
```

| Argument | Description |
|----------|-------------|
| `--input` | Path to the CSV file. |
| `--column` | Name of the numeric column to analyze. |
| `--window` | Number of preceding rows to use for rolling statistics (default 30). |
| `--threshold` | Z‑score threshold for flagging anomalies (default 3.0). |
| `--output` | Optional path to write a JSON report. |

### Example

Given `data.csv`:

```csv
timestamp,value
2023-01-01T00:00:00,1.0
2023-01-01T00:01:00,1.0
...
2023-01-01T00:50:00,10.0
```

Running the detector:

```bash
python -m time_series_anomaly_detector \
    --input data.csv \
    --column value \
    --window 5 \
    --threshold 2.0
```

Output:

```
Row    Timestamp            Value   Z-Score
50     2023-01-01T00:50:00  10.000000  5.000000
```

The JSON report (if `--output` is supplied) will contain:

```json
[
  {
    "row_index": 50,
    "timestamp": "2023-01-01T00:50:00",
    "value": 10.0,
    "z_score": 5.0
  }
]
```

## Testing

The project includes a small test suite that can be run with:

```bash
python -m unittest discover -s tests -v
```

The tests create temporary CSV files, invoke the CLI directly, and verify both console output and JSON reports.

## License

This project is released under the MIT License. (License text omitted for brevity.)

## Contributing

Feel free to open issues or pull requests. The code is intentionally minimal and easy to extend.


## Installation

```bash
pip install git+https://github.com/ScobieWorks/time-series-anomaly-detector.git
```


## Command-line usage

```bash
time-series-anomaly-detector --help
```

## Limitations
<!-- generated-limitations:8e33b390cbe2c68b220a93bccbf103714e38898ecdd79309131f05e796748f99 -->
- The CLI parser in `time_series_anomaly_detector.py` requires an explicit `--input` argument.
- The CLI parser in `time_series_anomaly_detector.py` requires an explicit `--column` argument.
<!-- /generated-limitations -->
