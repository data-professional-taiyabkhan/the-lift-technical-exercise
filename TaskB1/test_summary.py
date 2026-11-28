"""Tests for summarise_week.

Output shape these tests expect (an assumption, the spec doesn't fix one):
    summary[child_id] == {"count": int, "mean": float, "trend": str | None,
                          "insufficient_data": bool}
    rejected == [(record, reason_string), ...]

Window assumption: "the seven days up to and including reference_date" means
the calendar dates reference_date - 6 days through reference_date.
"""
from datetime import date

import pytest

from TaskB1.summary import summarise_week

REF = date(2026, 11, 27)  # window = 21 Nov .. 27 Nov inclusive


def ci(child_id, day, mood, hour=9):
    """Build one check-in on 2026-11-<day>."""
    return {
        "child_id": child_id,
        "created_at": f"2026-11-{day:02d}T{hour:02d}:00:00",
        "mood_score": mood,
    }


# --- The four cases the brief asks for --------------------------------------

def test_empty_input():
    summary, rejected = summarise_week([], REF)
    assert summary == {}
    assert rejected == []


def test_single_check_in_has_count_and_mean_but_no_trend():
    summary, rejected = summarise_week([ci("a", 27, 4)], REF)
    assert summary["a"]["count"] == 1
    assert summary["a"]["mean"] == 4.0
    assert summary["a"]["trend"] is None
    assert summary["a"]["insufficient_data"] is True
    assert rejected == []


def test_check_in_on_the_seven_day_boundary_is_counted():
    # 21 Nov is exactly 6 days before 27 Nov, so it's the first day in the window
    summary, _ = summarise_week([ci("a", 21, 3)], REF)
    assert summary["a"]["count"] == 1


def test_check_in_just_outside_the_window_is_ignored():
    # 20 Nov is the eighth day back, so it falls outside the window
    summary, _ = summarise_week([ci("a", 20, 3)], REF)
    assert "a" not in summary


def test_check_in_after_reference_date_is_ignored():
    summary, _ = summarise_week([ci("a", 28, 3)], REF)
    assert "a" not in summary


def test_rejected_record_is_returned_with_a_reason():
    bad = {"child_id": "a", "created_at": "2026-11-27T09:00:00", "mood_score": 9}
    summary, rejected = summarise_week([bad], REF)
    assert summary == {}
    assert len(rejected) == 1
    record, reason = rejected[0]
    assert record == bad
    assert reason  # some non-empty explanation


# --- Bad input must be rejected, never crash ---------------------------------

@pytest.mark.parametrize(
    "bad",
    [
        {"created_at": "2026-11-27T09:00:00", "mood_score": 3},  # no child_id
        {"child_id": "a", "mood_score": 3},  # no created_at
        {"child_id": "a", "created_at": "2026-11-27T09:00:00"},  # no mood_score
        {"child_id": "a", "created_at": "not-a-date", "mood_score": 3},
        {"child_id": "a", "created_at": "2026-11-27T09:00:00", "mood_score": 0},
        {"child_id": "a", "created_at": "2026-11-27T09:00:00", "mood_score": 6},
        {"child_id": "a", "created_at": "2026-11-27T09:00:00", "mood_score": "3"},
        {"child_id": "a", "created_at": "2026-11-27T09:00:00", "mood_score": 3.5},
        {"child_id": "a", "created_at": "2026-11-27T09:00:00", "mood_score": True},
    ],
)
def test_bad_records_are_rejected_not_crashed(bad):
    summary, rejected = summarise_week([bad], REF)
    assert summary == {}
    assert len(rejected) == 1


def test_one_bad_record_does_not_stop_good_ones():
    data = [ci("a", 27, 4), {"child_id": "a", "mood_score": 3}]
    summary, rejected = summarise_week(data, REF)
    assert summary["a"]["count"] == 1
    assert len(rejected) == 1


# --- Mean and trend ----------------------------------------------------------

def test_mean_is_rounded_to_one_decimal_place():
    summary, _ = summarise_week([ci("a", 25, 3), ci("a", 26, 4), ci("a", 27, 4)], REF)
    assert summary["a"]["mean"] == 3.7


def test_trend_up():
    data = [ci("a", 22, 1), ci("a", 23, 1), ci("a", 26, 4), ci("a", 27, 4)]
    summary, _ = summarise_week(data, REF)
    assert summary["a"]["trend"] == "up"
    assert summary["a"]["insufficient_data"] is False


def test_trend_down():
    data = [ci("a", 22, 5), ci("a", 23, 5), ci("a", 26, 2), ci("a", 27, 2)]
    summary, _ = summarise_week(data, REF)
    assert summary["a"]["trend"] == "down"


def test_trend_steady_when_difference_is_exactly_half_a_point():
    # earlier mean 3.0, later mean 3.5: "more than 0.5" is not met, so steady
    data = [ci("a", 22, 3), ci("a", 23, 3), ci("a", 26, 3), ci("a", 27, 4)]
    summary, _ = summarise_week(data, REF)
    assert summary["a"]["trend"] == "steady"


def test_trend_uses_time_order_not_list_order():
    # same data as test_trend_up, but given newest-first
    data = [ci("a", 27, 4), ci("a", 26, 4), ci("a", 23, 1), ci("a", 22, 1)]
    summary, _ = summarise_week(data, REF)
    assert summary["a"]["trend"] == "up"


def test_two_check_ins_is_still_insufficient():
    summary, _ = summarise_week([ci("a", 26, 2), ci("a", 27, 5)], REF)
    assert summary["a"]["trend"] is None
    assert summary["a"]["insufficient_data"] is True


def test_children_are_summarised_separately():
    data = [ci("a", 27, 5), ci("b", 27, 1), ci("b", 26, 1)]
    summary, _ = summarise_week(data, REF)
    assert summary["a"]["count"] == 1
    assert summary["b"]["count"] == 2
    assert summary["b"]["mean"] == 1.0