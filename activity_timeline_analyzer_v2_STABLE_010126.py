import argparse
import json
import csv

def load_events(path):
    """Load raw access records from JSON file"""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

    data = json.load(f)

    if not isinstance(data, list):
        raise ValueError("Input JSON must be a list of events")

    return data

def sort_events_by_timestamp(events):
    """
    Return events sorted by timestamp
    """
    return sorted(events, key=lambda e: e["timestamp"])

def count_events_per_hour(events):
    """
    Return dict mapping 'YYYY-MM-DD HH -> event count'.
    """
    counts = {}

    for event in events:
        ts = event["timestamp"]
        hour_key = ts[:13]

        counts[hour_key] = counts.get(hour_key, 0) + 1

    return counts

def count_events_per_hour_per_user(events):
    """
    Return a nested dict:
    {
        'YYYY-MM-DD HH': {
            'user1: count,
            'user2: count
        }
    }
    """

    per_hour_user = {}

    for event in events:
        hour = event["timestamp"][:13].replace("T", " ")
        user =event["user"]

        if hour not in per_hour_user:
            per_hour_user[hour] = {}

        per_hour_user[hour][user] = per_hour_user[hour].get(user, 0) + 1

        if not is_valid_timestamp(event.get("timestamp")):
            continue

    return per_hour_user

def export_results(data, output_path, fmt):
    if fmt == "json":
        export_json(data, output_path)
    elif fmt == "csv":
        export_events_per_hour_csv(data, output_path)
    else:
        raise ValueError(f"Unsupported output format: {fmt}")

def export_json(data, path):
    with open(path, 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def export_events_per_hour_csv(hour_counts, output_path):
    with open(output_path, 'w', newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["hour", "count"])

        for hour, count in sorted(hour_counts.items()):
            writer.writerow([hour, count])

def parse_args():
    parser=argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        required=True,
        help="Path to target JSON file")

    parser.add_argument(
        "--mode",
        choices=["raw", "hour"],
        help="Select output mode"
    )

    parser.add_argument(
        "--output",
        help="Path to output file (CSV or JSON)"
    )

    parser.add_argument(
        "--format",
        choices=["json", "csv"],
        help="Output format"
    )

    return parser.parse_args()

def print_results(events, per_hour, per_hour_user, mode):
    if mode == "raw":
        print("\nRaw results:")
        for e in events:
            print(e)

    elif mode == "per-hour":
        print("\nEvents per hour:")
        for hour, count in per_hour.items():
            print(f"{hour}: {count}")

    elif mode == "per-hour-user":
        print("\nEvents per hour per user")
        for hour, users in per_hour_user.items():
            print(hour)
            for user, count in users.items():
                print(f"{user}: {count}")

def is_valid_timestamp(ts):
    return isinstance(ts, str) and len(ts) >= 13

def print_raw(events):
    print("\n[RAW EVENTS]")
    for event in events:
        print(event)

def print_events_per_hour(events):
    hour_counts = count_events_per_hour(events)

    print("\nEvents per hour:")
    for hour, count in hour_counts.items():
        print(f"{hour}: {count}")

def main():
    args = parse_args()

    events = load_events(args.input)

    if not events:
        print ("ERROR: No events found in input file")
        return

    valid_events = [
        e for e in events
        if isinstance(e, dict) and is_valid_timestamp(e.get("timestamp"))
    ]

    if not valid_events:
        print("ERROR: No valid events after timestamp validation")
        return

    events = sort_events_by_timestamp(valid_events)

    hour_counts = count_events_per_hour(events)
    if args.output:
        export_results(hour_counts, args.output, args.format)

    per_hour_user = count_events_per_hour_per_user(events)

    if args.output:
        export_results(
            {
                "events_per_hour": hour_counts,
                "events_per_hour_per_user": per_hour_user
            },
            args.output,
            args.format
        )
        return

    print_results(
        events,
        hour_counts,
        per_hour_user,
        args.mode,
    )


if __name__ == "__main__":
        main()