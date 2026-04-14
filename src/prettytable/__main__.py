from __future__ import annotations

import argparse
import io
import sys
from typing import Any

from prettytable import PrettyTable, TableStyle, from_csv
from prettytable.colortable import ColorTable, Theme, Themes

FIELD_NAMES = ["City name", "Area", "Population", "Annual Rainfall"]
ROWS: list[list[Any]] = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
    ["Sydney", 2058, 4336374, 1214.8],
]

VALID_OUTPUT_FORMATS = ("text", "html", "json", "csv", "latex", "mediawiki", "rst")

STYLE_MAP = {s.name.lower(): s for s in TableStyle if s != TableStyle.RANDOM}


def build_demo_table() -> PrettyTable:
    """Build the demo Australian capital city data table."""
    table = PrettyTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)
    return table


def build_demo_colortable() -> ColorTable:
    """Build the demo ColorTable with Australian capital city data."""
    table = ColorTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)
    return table


def read_csv_table(input_stream: io.TextIOBase, **kwargs: Any) -> PrettyTable:
    """Read a CSV file from the given input stream and return a PrettyTable.

    Arguments:
        input_stream: A text stream containing CSV data.
        **kwargs: Additional keyword arguments passed to from_csv.

    Returns:
        A PrettyTable populated from the CSV data.
    """
    return from_csv(input_stream, **kwargs)


def compute_numeric_summary(table: PrettyTable) -> PrettyTable:
    """Compute summary statistics for numeric columns in the table.

    Returns a new PrettyTable with rows for count, sum, min, max, and mean
    for each numeric column. Non-numeric columns show 'N/A'.

    Arguments:
        table: The source PrettyTable to analyze.

    Returns:
        A PrettyTable containing one row per statistic.
    """
    field_names = table.field_names
    rows = table.rows

    summary = PrettyTable()
    summary.field_names = ["Statistic"] + field_names

    numeric_values: dict[str, list[float]] = {f: [] for f in field_names}
    for row in rows:
        for field, value in zip(field_names, row):
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                numeric_values[field].append(float(value))

    stat_funcs: list[tuple[str, Any]] = [
        ("Count", lambda vals: len(vals)),
        ("Sum", lambda vals: sum(vals)),
        ("Min", lambda vals: min(vals)),
        ("Max", lambda vals: max(vals)),
        ("Mean", lambda vals: sum(vals) / len(vals) if vals else 0),
    ]

    for stat_name, func in stat_funcs:
        stat_row: list[Any] = [stat_name]
        for field in field_names:
            vals = numeric_values[field]
            if vals:
                result = func(vals)
                stat_row.append(
                    round(result, 2) if isinstance(result, float) else result
                )
            else:
                stat_row.append("N/A")
        summary.add_row(stat_row)

    return summary


def run_demo() -> None:
    """Run the built-in demonstration showing all styles and themes."""
    table = build_demo_table()

    for style in TableStyle:
        print("PrettyTable style:", style.name)
        print()
        table.set_style(style)
        print(table)
        print()

    color_table = build_demo_colortable()

    for name, theme in vars(Themes).items():
        if isinstance(theme, Theme):
            print("ColorTable theme:", name)
            print()
            color_table.theme = theme
            print(color_table)
            print()


def create_parser() -> argparse.ArgumentParser:
    """Create and return the argument parser for the CLI."""
    parser = argparse.ArgumentParser(
        prog="prettytable",
        description="PrettyTable: Display tabular data in a visually appealing format.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run the built-in demo showing all styles and themes.",
    )
    parser.add_argument(
        "--csv",
        action="store_true",
        help="Read CSV data from stdin and display as a table.",
    )
    parser.add_argument(
        "--format",
        "-f",
        choices=VALID_OUTPUT_FORMATS,
        default="text",
        dest="output_format",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--style",
        "-s",
        choices=list(STYLE_MAP.keys()),
        default=None,
        help="Table style to apply.",
    )
    parser.add_argument(
        "--sort-by",
        default=None,
        metavar="COLUMN",
        help="Sort output by the specified column name.",
    )
    parser.add_argument(
        "--align",
        choices=("l", "c", "r"),
        default=None,
        help="Set alignment for all columns (l=left, c=center, r=right).",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Display summary statistics for numeric columns.",
    )
    parser.add_argument(
        "--no-header",
        action="store_true",
        help="Hide the header row.",
    )
    parser.add_argument(
        "--page-length",
        type=int,
        default=None,
        metavar="N",
        help="Paginate output with N rows per page.",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    """Main entry point for the PrettyTable CLI.

    Arguments:
        argv: Command-line arguments. If None, sys.argv[1:] is used.
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    if args.demo:
        run_demo()
        return

    if args.csv:
        table = read_csv_table(sys.stdin)
    else:
        table = build_demo_table()

    if args.style:
        table.set_style(STYLE_MAP[args.style])

    if args.align:
        table.align = args.align

    if args.sort_by:
        table.sortby = args.sort_by

    output_kwargs: dict[str, Any] = {}
    if args.no_header:
        output_kwargs["header"] = False

    if args.summary:
        summary = compute_numeric_summary(table)
        if args.style:
            summary.set_style(STYLE_MAP[args.style])
        print(summary.get_formatted_string(args.output_format, **output_kwargs))
        print()

    if args.page_length is not None:
        print(table.paginate(page_length=args.page_length, **output_kwargs))
    else:
        print(table.get_formatted_string(args.output_format, **output_kwargs))


if __name__ == "__main__":
    main()
