#!/usr/bin/env python3

import argparse
import json
from copy import deepcopy
from pathlib import Path


def get_races(data: dict) -> list[dict]:
    return data.get("MRData", {}).get("RaceTable", {}).get("Races", [])


def race_key(race: dict) -> tuple[str, str]:
    season = race.get("season")
    round_number = race.get("round")

    if season is None or round_number is None:
        raise ValueError(f"Race is missing season or round: {race.get('raceName', 'Unknown race')}")

    return str(season), str(round_number)


def numeric_sort_key(value: object) -> tuple[int, int | str]:
    try:
        return 0, int(str(value))
    except (TypeError, ValueError):
        return 1, str(value)


def timing_key(timing: dict) -> tuple[object, object, object]:
    return timing.get("driverId"), timing.get("position"), timing.get("time")


def merge_timings(existing: list[dict], incoming: list[dict]) -> list[dict]:
    merged = deepcopy(existing)
    seen = {timing_key(timing) for timing in merged}

    for timing in incoming:
        key = timing_key(timing)

        if key not in seen:
            merged.append(deepcopy(timing))
            seen.add(key)

    merged.sort(key=lambda timing: numeric_sort_key(timing.get("position")))
    return merged


def merge_laps(existing: list[dict], incoming: list[dict]) -> list[dict]:
    laps_by_number = {str(lap.get("number")): deepcopy(lap) for lap in existing}

    for incoming_lap in incoming:
        lap_number = str(incoming_lap.get("number"))

        if lap_number not in laps_by_number:
            laps_by_number[lap_number] = deepcopy(incoming_lap)
            continue

        existing_lap = laps_by_number[lap_number]
        existing_lap["Timings"] = merge_timings(
            existing_lap.get("Timings", []),
            incoming_lap.get("Timings", []),
        )

    return sorted(laps_by_number.values(), key=lambda lap: numeric_sort_key(lap.get("number")))


def merge_race(existing: dict, incoming: dict) -> dict:
    merged = deepcopy(existing)
    merged["Laps"] = merge_laps(merged.get("Laps", []), incoming.get("Laps", []))
    return merged


def make_output_document(template: dict, race: dict) -> dict:
    output = deepcopy(template)
    mrdata = output.setdefault("MRData", {})
    race_table = mrdata.setdefault("RaceTable", {})

    season, round_number = race_key(race)
    race_table["season"] = season
    race_table["round"] = round_number
    race_table["Races"] = [race]

    total_timings = sum(len(lap.get("Timings", [])) for lap in race.get("Laps", []))
    mrdata["limit"] = str(total_timings)
    mrdata["offset"] = "0"
    mrdata["total"] = str(total_timings)

    return output


def zero_pad(value: str, width: int = 2) -> str:
    try:
        return f"{int(value):0{width}d}"
    except (TypeError, ValueError):
        return str(value)


def output_filename(season: str, round_number: str) -> str:
    return f"laps_{season}_{zero_pad(round_number)}.json"


def reorganize_files(input_dir: Path, output_dir: Path, pattern: str) -> None:
    input_files = sorted(input_dir.glob(pattern))

    if not input_files:
        raise FileNotFoundError(f"No files found matching {input_dir / pattern}")

    output_dir.mkdir(parents=True, exist_ok=True)

    races: dict[tuple[str, str], dict] = {}
    templates: dict[tuple[str, str], dict] = {}

    for path in input_files:
        with path.open("r", encoding="utf-8") as infile:
            data = json.load(infile)

        for race in get_races(data):
            key = race_key(race)

            if key not in races:
                races[key] = deepcopy(race)
                races[key]["Laps"] = merge_laps([], race.get("Laps", []))
                templates[key] = deepcopy(data)
            else:
                races[key] = merge_race(races[key], race)

    for key in sorted(races, key=lambda item: (numeric_sort_key(item[0]), numeric_sort_key(item[1]))):
        season, round_number = key
        race = races[key]
        output = make_output_document(templates[key], race)
        output_path = output_dir / output_filename(season, round_number)

        with output_path.open("w", encoding="utf-8") as outfile:
            json.dump(output, outfile, indent=2, ensure_ascii=False)
            outfile.write("\n")

        lap_count = len(race.get("Laps", []))
        timing_count = sum(len(lap.get("Timings", [])) for lap in race.get("Laps", []))
        print(f"Wrote {output_path} ({lap_count} laps, {timing_count} timing rows)")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Merge paginated Jolpica lap files into one JSON file per race.",
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=Path("."),
        help="Directory containing the paginated lap JSON files.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("reorganized_laps"),
        help="Directory where merged race files will be written.",
    )
    parser.add_argument(
        "--pattern",
        default="laps_*.json",
        help='Input filename glob. Default: "laps_*.json"',
    )

    args = parser.parse_args()
    reorganize_files(args.input_dir, args.output_dir, args.pattern)


if __name__ == "__main__":
    main()
