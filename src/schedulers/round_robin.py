import pandas as pd
from collections import deque

def round_robin(df: pd.DataFrame, quantum: int = 4) -> tuple[pd.DataFrame, list[dict]]:
    sorted_df = df.sort_values(by=["arrival_time", "pid"]).reset_index(drop=True)
    
    processes = []
    for _, row in sorted_df.iterrows():
        processes.append({
            "pid": row["pid"],
            "arrival_time": row["arrival_time"],
            "burst_time": row["burst_time"],
            "remaining_burst": row["burst_time"],
            "completion_time": 0,
            "response_time": -1 
        })
        
    unstarted = deque(processes) 
    ready_queue = deque()
    timeline = []
    completed_processes = []
    
    current_time = 0
    
    while unstarted or ready_queue:
        if not ready_queue and unstarted:
            if current_time < unstarted[0]["arrival_time"]:
                current_time = unstarted[0]["arrival_time"]
            
            while unstarted and unstarted[0]["arrival_time"] <= current_time:
                ready_queue.append(unstarted.popleft())
                
        current_proc = ready_queue.popleft()
        
        if current_proc["response_time"] == -1:
            current_proc["response_time"] = current_time - current_proc["arrival_time"]
            
        time_slice = min(quantum, current_proc["remaining_burst"])
        
        timeline.append({
            "pid": current_proc["pid"],
            "start": current_time,
            "end": current_time + time_slice
        })
        
        current_time += time_slice
        current_proc["remaining_burst"] -= time_slice
        
        while unstarted and unstarted[0]["arrival_time"] <= current_time:
            ready_queue.append(unstarted.popleft())
            
        if current_proc["remaining_burst"] > 0:
            ready_queue.append(current_proc)
        else:
            current_proc["completion_time"] = current_time
            completed_processes.append(current_proc)
            
    results_df = pd.DataFrame(completed_processes)
    results_df = results_df[["pid", "arrival_time", "burst_time", "completion_time", "response_time"]]
    
    return results_df, timeline