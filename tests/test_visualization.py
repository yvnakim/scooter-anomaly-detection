import pytest

from dashboard import admin_tab
from src.visualization import plot_incidents_by_location, plot_violation_distribution


INVALID_SCORES = [float("inf"), float("nan"), 150, -5, "invalid", 10**400]


@pytest.mark.parametrize("score", INVALID_SCORES)
def test_invalid_scores_are_not_charted_or_shown(score):
    fig = plot_violation_distribution([{"risk_score": score}])
    assert len(fig.data) == 0
    assert admin_tab.get_score({"risk_score": score}) == 0.0


def test_valid_scores_are_charted_unchanged():
    fig = plot_violation_distribution([{"risk_score": 80}, {"violation_score": "35.5"}, {"risk_score": 0}])
    assert list(fig.data[0].x) == [80.0, 35.5]


def test_events_without_location_are_counted_as_unknown():
    events = [
        {"prediction": "abnormal", "location": "정문"},
        {"prediction": "abnormal", "location": None},
        {"prediction": "abnormal", "location": ""},
        {"prediction": "abnormal"},
        {"prediction": "normal", "location": None},
    ]
    fig = plot_incidents_by_location(events)
    counts = dict(zip(fig.data[0].x, fig.data[0].y))
    assert counts == {"알 수 없음": 3, "정문": 1}
