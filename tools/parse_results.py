#!/usr/bin/env python3

import argparse
import json
import sys
from pathlib import Path

class ParseResults:

    CHUNK_SIZE = 1000

    COLUMNS = """INSERT INTO laps(
      race_id, lap, driver_id, position, time_millis
    ) VALUES
    """
    }

    def __init__(self, input_dir, output_dir, series, session_type):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.series = series
        self.session_type = session_type

        self.build_sql_files()

        if session_type == "grand_prix":
            print("Creating Grand Prix Tables.")
            self.create_grand_prix_tables()
        elif session_type == "sprint":
            print("Creating Sprint Tables.")
            self.create_sprint_tables()
        else:
            print("No session_type given")

    def build_sql_files(self):

        self.seasons = []
        self.drivers = []
        self.constructors = []
        self.grands_prix = []
        self.circuits = []
        self.races = []
        self.result_statuses = []
        for year in range(1950, 2027):
            self.seasons.append(year)
            for rnd in range(1, 25):
                #file_name = "laps_{}_{}.json".format(year, rnd, self.session_type)
                file_name = "laps_{}_{}.json".format(year, rnd)
                try:
                    with open(self.input_dir / file_name, "r", encoding="utf-8") as file:
                        mrdata = json.load(file)
        
                    race_table = mrdata.get("MRData").get("RaceTable")
                    races_json = race_table.get("Races")
                    for index, race in enumerate(races_json):
                        result_type = "Results"
                        if self.session_type == "sprint":
                            result_type = "{}{}".format("Sprint", result_type)
                        results = race.get(result_type)
                        for result in results:
                            driver = result.get("Driver")
                            if driver not in self.drivers:
                                self.drivers.append(driver)
                            constructor = result.get("Constructor")
                            if constructor not in self.constructors:
                                self.constructors.append(constructor)
                            result_status = result.get("status")
                            if result_status not in self.result_statuses:
                                self.result_statuses.append(result_status)
                        circuit = race.get("Circuit")
                        race_name = race.get("raceName")
                        if race_name not in self.grands_prix:
                            self.grands_prix.append(race_name)
                        if circuit not in self.circuits:
                            self.circuits.append(circuit)
                        if race not in self.races:
                            self.races.append(race)

                except FileNotFoundError:
                    pass

    def create_grand_prix_tables(self):

        with open(self.output_dir / "table_result_statuses.sql", "w", encoding="utf-8", newline="\n") as table_result_statuses:
            table_result_statuses.write("INSERT INTO result_statuses (name, category) VALUES\n")
            for index, result_status in enumerate(self.result_statuses):
                end = ''
                if (index + 1) < len(self.result_statuses):
                    end = ','
                if result_status in self.RESULT_STATUS_CATEGORY_MAP:
                    category = self.RESULT_STATUS_CATEGORY_MAP[result_status]
                else:
                    category = "other"
                table_result_statuses.write("  ('{}', '{}'){}\n".format(result_status, category, end))
            table_result_statuses.write(";\n")

        with open(self.output_dir / "table_seasons.sql", "w", encoding="utf-8", newline="\n") as table_seasons:
            table_seasons.write("INSERT INTO seasons (year) VALUES\n")
            for index, season in enumerate(self.seasons):
                end = ''
                if (index + 1) < len(self.seasons):
                    end = ','
                table_seasons.write("  ({}){}\n".format(season, end))
            table_seasons.write(";\n")

        with open(self.output_dir / "table_constructors.sql", "w", encoding="utf-8", newline="\n") as table_constructors:
            table_constructors.write("INSERT INTO constructors (name, nationality) VALUES\n")
            for index, constructor in enumerate(self.constructors):
                end = ''
                if (index + 1) < len(self.constructors):
                    end = ','
                table_constructors.write("  ('{}', '{}'){}\n".format(constructor.get("name"), constructor.get("nationality"), end))
            table_constructors.write(";\n")

        with open(self.output_dir / "table_drivers.sql", "w", encoding="utf-8", newline="\n") as table_drivers:
            table_drivers.write("INSERT INTO drivers (first_name, last_name, code, nationality, date_of_birth, driver_number) VALUES\n")
            for index, driver in enumerate(self.drivers):
                end = ''
                if (index + 1) < len(self.drivers):
                    end = ','
                driver_number = driver.get("permanentNumber")
                form = "  ('{0}', '{1}', '{2}', '{3}', '{4}', '{5}'){6}\n"
                if driver_number == None:
                    form = "  ('{0}', '{1}', '{2}', '{3}', '{4}', NULL){6}\n"
                family_name = driver.get("familyName")
                table_drivers.write(form.format(
                    driver.get("givenName"), family_name.replace("'", "''"), driver.get("code"), driver.get("nationality"), 
                    driver.get("dateOfBirth"), driver_number, end))
            table_drivers.write(";\n")

        with open(self.output_dir / "table_circuits.sql", "w", encoding="utf-8", newline="\n") as table_circuits:
            table_circuits.write("INSERT INTO tracks (name, latitude, longitude, locality, country) VALUES\n")
            for index, circuit in enumerate(self.circuits):
                end = ''
                if (index + 1) < len(self.circuits):
                    end = ','
                location = circuit.get("Location")
                location_id = "SELECT id FROM locations WHERE locality = '{}' AND country = '{}'" \
                    .format(location.get("locality"), location.get("country"))
                table_circuits.write("  ('{}', '{}', '{}', '{}', '{}'){}\n".format(circuit.get("circuitName"), 
                    location.get("lat"), location.get("long"), location.get("locality"), location.get("country"), end))
            table_circuits.write(";\n")

        with open(self.output_dir / "table_grands_prix.sql", "w", encoding="utf-8", newline="\n") as table_grands_prix:
            table_grands_prix.write("INSERT INTO grands_prix (name) VALUES\n")
            for index, grand_prix in enumerate(self.grands_prix):
                end = ''
                if (index + 1) < len(self.grands_prix):
                    end = ','
                table_grands_prix.write("  ('{0}'){1}\n".format(grand_prix, end))
            table_grands_prix.write(";\n")

        self.create_race_type_table()

        rows = []
        with open(self.output_dir / "table_race_results.sql", "w", encoding="utf-8", newline="\n") as table_race_results:

            for index, race in enumerate(self.races):
                results = race.get("Results")
                for result_index, result in enumerate(results):
                    race_id_sql = """
                        SELECT r.id
                        FROM races r
                        JOIN series se
                          ON se.id = r.series_id
                        JOIN seasons s
                          ON s.id = r.season_id
                        JOIN session_types st
                          ON st.id = r.session_type_id
                        WHERE se.code = '{}'
                          AND s.year = {}
                          AND r.round_number = {}
                          AND st.name = '{}'
                        """

                    race_id = "({})".format(race_id_sql.format(self.series, race.get("season"), race.get("round"), "Grand Prix",))               
                    driver = result.get("Driver")
                    family_name = driver.get("familyName")
                    driver_id = "(SELECT id FROM drivers WHERE first_name = '{}' AND last_name = '{}' AND date_of_birth = '{}')".format(
                            driver.get("givenName"), family_name.replace("'", "''"), driver.get("dateOfBirth"))
                    constructor = result.get("Constructor")
                    constructor_id = "(SELECT id FROM constructors WHERE name = '{}' AND nationality = '{}')".format(
                            constructor.get("name"), constructor.get("nationality"))
                    grid_position = result.get("grid")
                    finish_position = result.get("position")
                    classified_position = result.get("positionText")
                    points = result.get("points")
                    result_order = index
                    laps = result.get("laps")
                    status_id = "(SELECT id FROM result_statuses WHERE name = '{}')".format(result.get("status"))
                    try:
                        time = result.get("Time")
                        time_millis = time.get("millis")
                        time_time = time.get("time")
                    except AttributeError:
                        time_millis = "0"
                        time_time = "0"
                    try:
                        fastest_lap = result.get("FastestLap")
                        fastest_lap_rank = fastest_lap.get("rank")
                        fastest_lap_lap = fastest_lap.get("lap")
                        fastest_lap_time = fastest_lap.get("Time").get("time")
                    except AttributeError:
                        fastest_lap_rank = "0"
                        fastest_lap_lap = "0"
                        fastest_lap_time = "0:00.000"

                    row = "  ({0},\n".format(race_id)
                    row += "  {0},\n".format(driver_id)
                    row += "  {0},\n".format(constructor_id)
                    row += "  '{0}', '{1}', '{2}', '{3}', '{4}', '{5}',\n".format(grid_position, finish_position, 
                        classified_position, points, result_index + 1, laps)
                    row += "  {0},\n".format(status_id)
                    row += "  '{0}', '{1}', '{2}', '{3}', '{4}'\n".format(time_millis, time_time, fastest_lap_rank, 
                        fastest_lap_lap, fastest_lap_time)
                    row += "  )"

                    rows.append(row)

                    if len(rows) >= self.CHUNK_SIZE:
                        table_race_results.write(self.COLUMNS)
                        table_race_results.write(",\n".join(rows))
                        table_race_results.write(";\n\n")
                        rows.clear()

            # write any leftovers
            if rows:
                table_race_results.write(self.COLUMNS)
                table_race_results.write(",\n".join(rows))
                table_race_results.write(";\n")


    def create_race_type_table(self):
        filename = "races"
        session_code = "GP"
        if self.session_type == "sprint":
            filename = "sprints"
            session_code = "S"

        output_filename = "table_{}.sql".format(filename)
 
        with open(self.output_dir / output_filename, "w", encoding="utf-8", newline="\n") as table_races:
            table_races.write("INSERT INTO races (series_id, season_id, round_number, grand_prix_id, track_id, " \
                    "session_type_id, session_start) VALUES\n")
            curr_statement = ''
            for index, race in enumerate(self.races):
                end = ''
                if (index + 1) < len(self.races):
                    end = ','
                series_id = "(SELECT id FROM series WHERE code = '{}')".format(self.series)
                season_id = "(SELECT id FROM seasons WHERE year = '{}')".format(race.get("season"))
                grand_prix_id = "(SELECT id FROM grands_prix WHERE name = '{}')".format(race.get("raceName"))
                track_id = "(SELECT id FROM tracks WHERE name = '{}')".format(race.get("Circuit").get("circuitName"))
                session_type_id = "(SELECT id FROM session_types WHERE code = '{}')".format(session_code)
                session_start = "{}T{}".format(race.get("date"), race.get("time", "00:00:00Z"))
                insert_statement = "  ({0}, {1}, {2}, {3}, {4}, {5}, '{6}'){7}\n".format(series_id, season_id, 
                    race.get("round"), grand_prix_id, track_id, session_type_id, session_start, end)
                if curr_statement != insert_statement:
                    table_races.write(insert_statement)
                curr_statement = insert_statement
            table_races.write(";\n")


    def create_sprint_tables(self):

        self.create_race_type_table()

        rows = []
        with open(self.output_dir / "table_sprint_results.sql", "w", encoding="utf-8", newline="\n") as table_race_results:

            for index, race in enumerate(self.races):
                results = race.get("SprintResults")
                for result_index, result in enumerate(results):
                    race_id_sql = """
                        SELECT r.id
                        FROM races r
                        JOIN series se
                          ON se.id = r.series_id
                        JOIN seasons s
                          ON s.id = r.season_id
                        JOIN session_types st
                          ON st.id = r.session_type_id
                        WHERE se.code = '{}'
                          AND s.year = {}
                          AND r.round_number = {}
                          AND st.name = '{}'
                        """

                    race_id = "({})".format(race_id_sql.format(self.series, race.get("season"), race.get("round"), "Sprint",))
                    driver = result.get("Driver")
                    family_name = driver.get("familyName")
                    driver_id = "(SELECT id FROM drivers WHERE first_name = '{}' AND last_name = '{}' AND date_of_birth = '{}')".format(
                            driver.get("givenName"), family_name.replace("'", "''"), driver.get("dateOfBirth"))
                    constructor = result.get("Constructor")
                    constructor_id = "(SELECT id FROM constructors WHERE name = '{}' AND nationality = '{}')".format(
                            constructor.get("name"), constructor.get("nationality"))
                    grid_position = result.get("grid")
                    finish_position = result.get("position")
                    classified_position = result.get("positionText")
                    points = result.get("points")
                    result_order = index
                    laps = result.get("laps")
                    status_id = "(SELECT id FROM result_statuses WHERE name = '{}')".format(result.get("status"))
                    try:
                        time = result.get("Time")
                        time_millis = time.get("millis")
                        time_time = time.get("time")
                    except AttributeError:
                        time_millis = "0"
                        time_time = "0"
                    try:
                        fastest_lap = result.get("FastestLap")
                        fastest_lap_rank = fastest_lap.get("rank")
                        fastest_lap_lap = fastest_lap.get("lap")
                        fastest_lap_time = fastest_lap.get("Time").get("time")
                    except AttributeError:
                        fastest_lap_rank = "0"
                        fastest_lap_lap = "0"
                        fastest_lap_time = "0:00.000"

                    row = "  ({0},\n".format(race_id)
                    row += "  {0},\n".format(driver_id)
                    row += "  {0},\n".format(constructor_id)
                    row += "  '{0}', '{1}', '{2}', '{3}', '{4}', '{5}',\n".format(grid_position, finish_position, 
                        classified_position, points, result_index + 1, laps)
                    row += "  {0},\n".format(status_id)
                    row += "  '{0}', '{1}', '{2}', '{3}', '{4}'\n".format(time_millis, time_time, fastest_lap_rank, 
                                                                          fastest_lap_lap, fastest_lap_time)
                    row += "  )"

                    rows.append(row)

                    if len(rows) >= self.CHUNK_SIZE:
                        table_race_results.write(self.COLUMNS)
                        table_race_results.write(",\n".join(rows))
                        table_race_results.write(";\n\n")
                        rows.clear()

            # write any leftovers
            if rows:
                table_race_results.write(self.COLUMNS)
                table_race_results.write(",\n".join(rows))
                table_race_results.write(";\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert Jolpica/Ergast result JSON files into SQL seed files."
    )
    parser.add_argument(
        "-i",
        "--input-dir",
        help="Directory containing results_YEAR_ROUND.json files. Default: current directory.",
        required=True,
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        help="Directory where SQL files will be written. Default: parent directory.",
        required=True,
    )
    parser.add_argument(
        "-s",
        "--series",
        default="F1",
        help="Series code to use when looking up series_id. Default: F1.",
    )
    parser.add_argument(
        "-t",
        "--session",
        default="grand_prix",
        help="Session type (e.g. grand_prix, sprint, feature, etc. Default: grand_prix.",
    )

    if len(sys.argv) < 3:
        parser.print_help()
        sys.exit()

    args = parser.parse_args()

    ParseResults(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        series=args.series,
        session_type=args.session,
    )

