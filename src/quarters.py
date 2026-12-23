# split year and quarter
def parse_quarter(label):
    year, q = label.lower().split("q")
    if len(year) != 4 or not year.isdigit() or q not in {"1", "2", "3", "4"}:
        raise ValueError(f"Bad quarter label: {label}")
    return int(year), int(q)

# define range of years included in analysis
def quarter_range(start, end):
    year, q = parse_quarter(start)
    end_year, end_q = parse_quarter(end)

    if (year, q) > (end_year, end_q):
        raise ValueError(f"Start {start} is after end {end}")

    quarters = []
    while (year, q) <= (end_year, end_q):
        quarters.append(f"{year}q{q}")
        q += 1
        if q == 5:      # after Q4, go to Q1 of the next year
            q = 1
            year += 1
    return quarters