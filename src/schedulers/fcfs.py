import pandas as pd

def fcfs(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    sorted_df = df.sort_values(by=["arrival_time", "pid"]).reset_index(drop=True)

    results_data = []
    timeline = []
    
    current_time = 0

    for _, row in sorted_df.iterrows():
        pid = row["pid"]
        arrival = row["arrival_time"]
        burst = row["burst_time"]

        start_time = max(current_time, arrival)
        
        completion_time = start_time + burst
        
        response_time = start_time - arrival

        current_time = completion_time

        timeline.append({
            "pid": pid,
            "start": start_time,
            "end": completion_time
        })

        results_data.append({
            "pid": pid,
            "arrival_time": arrival,
            "burst_time": burst,
            "completion_time": completion_time,
            "response_time": response_time
        })

    results_df = pd.DataFrame(results_data)
    
    return results_df, timeline