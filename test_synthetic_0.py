"""Synthetic tests reproducing the regression in get_formatted_string error handling.

When an invalid output format is passed to get_formatted_string(), the library
should raise a ValueError with a descriptive message. This allows callers to
catch ValueError for invalid user input without needing to also handle KeyError.
"""

from __future__ import annotations

import pytest

from prettytable import PrettyTable


def _make_table() -> PrettyTable:
    """Create a small table for testing."""
    table = PrettyTable(["Name", "Value"])
    table.add_row(["alpha", 1])
    table.add_row(["beta", 2])
    return table


class TestInvalidFormatRaisesValueError:
    """Verify that invalid format strings in get_formatted_string raise ValueError."""

    def test_completely_invalid_format_raises_value_error(self) -> None:
        table = _make_table()
        with pytest.raises(ValueError):
            table.get_formatted_string("pdf")

    def test_misspelled_format_raises_value_error(self) -> None:
        table = _make_table()
        with pytest.raises(ValueError):
            table.get_formatted_string("ttext")

    def test_empty_format_raises_value_error(self) -> None:
        table = _make_table()
        with pytest.raises(ValueError):
            table.get_formatted_string("")

    def test_numeric_format_raises_value_error(self) -> None:
        table = _make_table()
        with pytest.raises(ValueError):
            table.get_formatted_string("123")

    def test_invalid_format_does_not_raise_key_error(self) -> None:
        """The exception must be ValueError, not KeyError."""
        table = _make_table()
        with pytest.raises(ValueError):
            table.get_formatted_string("xml")
        # Explicitly verify KeyError is NOT raised
        try:
            table.get_formatted_string("nonexistent")
        except ValueError:
            pass  # Expected
        except KeyError:
            pytest.fail(
                "get_formatted_string raised KeyError instead of ValueError "
                "for an invalid format"
            )

    def test_invalid_format_error_message_is_descriptive(self) -> None:
        """The ValueError message should mention the invalid format name."""
        table = _make_table()
        with pytest.raises(ValueError, match="pdf|invalid|format"):
            table.get_formatted_string("pdf")
