from pathlib import Path
import csv
import json
import argparse
import sys
from decimal import Decimal
import statistics


def read_and_clean(csv_path: Path, column_name: str):
    cleaned = []
    with csv_path.open(newline='') as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            value_str = row.get(column_name)
            if value_str is None or value_str.strip() == '':
                continue
            try:
                value = Decimal(value_str)
            except Exception:
                continue
            timestamp = row.get('timestamp') or row.get('date')
            cleaned.append((idx, value, timestamp))
    return cleaned


def rolling_stats(values, window: int):
    stats = []
    for i in range(window, len(values)):
        window_slice = [v for _, v, _ in values[i-window:i]]
        mean = statistics.mean(window_slice)
        stdev = statistics.stdev(window_slice)
        stats.append((mean, stdev))
    return stats


def detect_anomalies(values, stats, threshold: Decimal, window: int):
    anomalies = []
    for i, ((mean, stdev), (idx, value, timestamp)) in enumerate(zip(stats, values[window:])):
        if stdev == 0:
            # If all previous values are identical, any deviation is an anomaly
            if value != mean:
                anomalies.append({
                    'row_index': idx,
                    'timestamp': timestamp,
                    'value': float(value),
                    'z_score': float('inf')
                })
            continue
        z = (value - mean) / stdev
        if abs(z) > threshold:
            anomalies.append({
                'row_index': idx,
                'timestamp': timestamp,
                'value': float(value),
                'z_score': float(z)
            })
    return anomalies


def write_report(result_path, report):
    with open(result_path, 'w', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Detect anomalies in a numeric time‑series CSV.')
    parser.add_argument('--input', required=True, help='Path to input CSV file')
    parser.add_argument('--column', required=True, help='Name of numeric column to analyze')
    parser.add_argument('--window', type=int, default=30, help='Rolling window size')
    parser.add_argument('--threshold', type=float, default=3.0, help='Z‑score threshold')
    parser.add_argument('--output', help='Path to write JSON report')
    args = parser.parse_args(argv)

    csv_path = Path(args.input)
    cleaned = read_and_clean(csv_path, args.column)
    if len(cleaned) < args.window:
        print('Not enough data for the specified window.')
        return

    stats = rolling_stats(cleaned, args.window)
    threshold_dec = Decimal(str(args.threshold))
    anomalies = detect_anomalies(cleaned, stats, threshold_dec, args.window)

    print('Row\tTimestamp\tValue\tZ-Score')
    for a in anomalies:
        ts = a['timestamp'] if a['timestamp'] is not None else ''
        print(f"{a['row_index']}\t{ts}\t{a['value']:.6f}\t{a['z_score']:.6f}")

    if args.output:
        write_report(args.output, anomalies)

if __name__ == '__main__':
    main()
