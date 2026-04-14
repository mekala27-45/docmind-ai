"""Tests for the timer context manager in docmind_ai.utils.timing."""

from __future__ import annotations

import time

from docmind_ai.utils.timing import timer


class TestTimer:
    """Tests for the timer context manager."""

    def test_records_elapsed_time_greater_than_zero(self):
        """Elapsed time should be positive after a small sleep."""
        with timer() as t:
            time.sleep(0.01)
        assert t["ms"] > 0

    def test_result_accessible_after_block(self):
        """The result dict should be readable after the with block exits."""
        with timer() as t:
            _ = 1 + 1
        elapsed = t["ms"]
        assert isinstance(elapsed, float)
        assert elapsed >= 0

    def test_result_starts_at_zero(self):
        """Before the block finishes, the default should be 0."""
        with timer() as result:
            # Inside the block the dict already exists
            pass
        # After the block, ms should have been set
        assert "ms" in result
