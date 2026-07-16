import pandas as pd

def compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Given a DataFrame with at least: arrival_time, burst_time, completion_time,
    adds turnaround_time and waiting_time.
    """
    result_df = df.copy()
    
    result_df["turnaround_time"] = result_df["completion_time"] - result_df["arrival_time"]
    result_df["waiting_time"] = result_df["turnaround_time"] - result_df["burst_time"]

    assert (result_df["waiting_time"] >= 0).all(), "Bug: A process cannot have a negative waiting time."
    assert (result_df["completion_time"] >= result_df["arrival_time"] + result_df["burst_time"]).all(), \
        "Bug: Completion time is mathematically earlier than possible."

    return result_df

def summarize(df: pd.DataFrame) -> dict:
    """
    Return a dict of summary stats across all processes in df.
    """
    makespan = df["completion_time"].max() if not df.empty else 0
    
    throughput = len(df) / makespan if makespan > 0 else 0

    summary = {
        "AWT (Average Waiting Time)": df["waiting_time"].mean(),
        "ATT (Average Turnaround Time)": df["turnaround_time"].mean(),
        "Makespan": makespan,
        "Throughput": throughput
    }

    if "response_time" in df.columns:
        summary["Average Response Time"] = df["response_time"].mean()

    return summary