# Created and owned by Shoukhin.
"""Summarize iperf3 JSON without exporting network identifiers."""
import argparse
import json
import math
import statistics
import sys


def nonnegative(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError("Expected a finite nonnegative measurement")
    return value


def summarize(report):
    if not isinstance(report, dict) or report.get("error"):
        raise ValueError("Input is not a successful iperf3 JSON report")
    end = report.get("end")
    if not isinstance(end, dict):
        raise ValueError("Missing end summary")
    output = {}
    for key in ("sum_sent", "sum_received", "sum"):
        section = end.get(key)
        if not isinstance(section, dict) or "bits_per_second" not in section:
            continue
        result = {"mbps": round(nonnegative(section["bits_per_second"]) / 1_000_000, 3)}
        for metric in ("seconds", "bytes", "retransmits", "jitter_ms", "lost_packets", "packets", "lost_percent"):
            if metric in section:
                result[metric] = nonnegative(section[metric])
        output[key] = result
    if not output:
        raise ValueError("No recognized throughput summary")
    rates = []
    for interval in report.get("intervals", []):
        if not isinstance(interval, dict):
            continue
        section = interval.get("sum")
        if isinstance(section, dict) and not section.get("omitted", False) and "bits_per_second" in section:
            rates.append(nonnegative(section["bits_per_second"]) / 1_000_000)
    if rates:
        output["interval_mbps"] = {"count": len(rates), "min": round(min(rates), 3), "max": round(max(rates), 3), "median": round(statistics.median(rates), 3)}
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="iperf3 JSON file or - for standard input")
    args = parser.parse_args()
    try:
        if args.file == "-":
            report = json.load(sys.stdin)
        else:
            with open(args.file, encoding="utf-8") as source:
                report = json.load(source)
        print(json.dumps(summarize(report), indent=2, allow_nan=False))
    except (ValueError, OSError, TypeError) as exc:
        print("Cannot summarize input; check that it is valid iperf3 JSON.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
