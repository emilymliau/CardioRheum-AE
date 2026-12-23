# load FAERS quarterly files into DuckDB

# import libraries
import re
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config import load_config
from src.quarters import quarter_range

# use the seven FAERS file types as table names
TABLES = ["demo", "drug", "reac", "outc", "rpsr", "ther", "indi"]

# match file type
FILE_PATTERN = re.compile(
    r"^(DEMO|DRUG|REAC|OUTC|RPSR|THER|INDI)(\d{2})Q(\d)(?:_new)?\.txt$",
    re.IGNORECASE,
)

# find files for specified quarters
def find_files(raw_dir, specified_quarters):
    found = {table: [] for table in TABLES}
    for path in sorted(raw_dir.rglob("*.txt")):
        match = FILE_PATTERN.match(path.name)
        if not match:
            continue
        table = match.group(1).lower()
        quarter = f"20{match.group(2)}q{match.group(3)}"
        if quarter in specified_quarters:
            found[table].append((quarter, path))
    return found


# SQL query to read one FAERS file and add 'quarter' column
def read_query(quarter, path, encoding="utf-8"):
    return f"""
        SELECT '{quarter}' AS quarter, *
        FROM read_csv('{path.as_posix()}',
                      delim='$',
                      header=true,
                      quote='', escape='',
                      all_varchar=true,
                      null_padding=true,
                      ignore_errors=true,
                      encoding='{encoding}')
    """


def load_table(con, table, files, clean_dir):
    """Load every quarter's file for one table."""
    con.execute(f"DROP TABLE IF EXISTS {table}")

    for i, (quarter, path) in enumerate(files):
        query = read_query(quarter, to_utf8(path, clean_dir))
        if i == 0:
            con.execute(f"CREATE TABLE {table} AS {query}")
        else:
            existing = {row[0].lower() for row in con.execute(f"DESCRIBE {table}").fetchall()}
            for row in con.execute(f"DESCRIBE {query}").fetchall():
                column = row[0]
                if column.lower() not in existing:
                    con.execute(f'ALTER TABLE {table} ADD COLUMN "{column}" VARCHAR')
            con.execute(f"INSERT INTO {table} BY NAME {query}")

        count = con.execute(
            f"SELECT COUNT(*) FROM {table} WHERE quarter = '{quarter}'"
        ).fetchone()[0]
        print(f"  {table} {quarter}: {count:,} rows")


# convert FAERS file to UTF-8 encoding
def to_utf8(path, clean_dir):
    clean_path = clean_dir / path.name
    if clean_path.exists():
        return clean_path

    raw_bytes = path.read_bytes()
    try:
        text = raw_bytes.decode('utf-8')
    except UnicodeDecodeError:
        text = raw_bytes.decode('latin-1')

    clean_path.write_text(text, encoding="utf-8")
    return clean_path

def main():
    config = load_config()
    raw_dir = config["paths"]["raw_dir"]
    db_path = config["paths"]["db_path"]
    db_path.parent.mkdir(parents=True, exist_ok=True)

    clean_dir = raw_dir.parent / "clean"
    clean_dir.mkdir(parents=True, exist_ok=True)

    wanted = set(quarter_range(config["start_quarter"], config["end_quarter"]))
    files = find_files(raw_dir, wanted)

    con = duckdb.connect(str(db_path))
    for table in TABLES:
        if files[table]:
            print(f"Loading {table}")
            load_table(con, table, files[table], clean_dir)
    con.close()
    print(f"\nSaved to {db_path}")


if __name__ == "__main__":
    main()