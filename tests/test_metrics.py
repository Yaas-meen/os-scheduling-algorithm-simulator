import pandas as pd
from src.metrics import compute_metrics, summarize


def test_compute_metrics_basic():
    df = pd.DataFrame({
        "pid": ["P1", "P2"],
        "arrival_time": [0, 2],
        "burst_time": [5, 3],
        "completion_time": [5, 10],
    })
    result = compute_metrics(df)
    assert list(result["turnaround_time"]) == [5, 8]
    assert list(result["waiting_time"]) == [0, 5]


def test_summarize_returns_expected_keys():
    df = pd.DataFrame({
        "waiting_time": [1, 2, 3],
        "turnaround_time": [4, 5, 6],
        "response_time": [1, 1, 1],
        "completion_time": [10, 12, 15],
    })
    summary = summarize(df)
    assert "AWT (Average Waiting Time)" in summary
    assert "ATT (Average Turnaround Time)" in summary
    assert summary["AWT (Average Waiting Time)"] == 2
