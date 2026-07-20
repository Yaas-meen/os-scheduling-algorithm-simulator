import pandas as pd
from collections import deque

def mlfq(
    df: pd.DataFrame,
    quantums: tuple[int, int, int] = (4, 8, 16),
    aging_threshold: int = 20,
) -> tuple[pd.DataFrame, list[dict]]:
    
    sorted_df = df.sort_values(by=["arrival_time", "pid"]).reset_index(drop=True)
    
    processes = []
    for _, row in sorted_df.iterrows():
        processes.append({
            "pid": row["pid"],
            "arrival_time": row["arrival_time"],
            "burst_time": row["burst_time"],
            "remaining_burst": row["burst_time"],
            "completion_time": 0,
            "response_time": -1,
            "queue_level": 0,
            "last_added_to_queue": row["arrival_time"]
        })
        
    unstarted = deque(processes)
    queues = [deque(), deque(), deque()]
    timeline = []
    completed_processes = []
    
    current_time = 0
    
    # Master Loop
    while unstarted or any(queues):
        
        # 1. Idle CPU check: fast-forward time if no processes are ready yet
        if not any(queues) and unstarted:
            if current_time < unstarted[0]["arrival_time"]:
                current_time = unstarted[0]["arrival_time"]
                
        # 2. Arrival processing: pull arriving processes into the top-priority queue
        while unstarted and unstarted[0]["arrival_time"] <= current_time:
            p = unstarted.popleft()
            p["last_added_to_queue"] = current_time
            queues[0].append(p)
            
        # 3. Aging check: Prevent starvation in lower queues
        for level in [1, 2]:
            survivors = deque()
            while queues[level]:
                p = queues[level].popleft()
                # If it waited too long without getting CPU time, promote it back to Queue 0
                if current_time - p["last_added_to_queue"] >= aging_threshold:
                    p["queue_level"] = 0
                    p["last_added_to_queue"] = current_time
                    queues[0].append(p)
                else:
                    survivors.append(p)
            queues[level] = survivors
            
        # Safety check in case aging/arrivals didn't populate queues
        if not any(queues):
            continue
            
        # 4. Scheduling logic: strictly run the highest non-empty priority queue
        active_level = 0
        for i in range(3):
            if queues[i]:
                active_level = i
                break
                
        current_proc = queues[active_level].popleft()
        
        if current_proc["response_time"] == -1:
            current_proc["response_time"] = current_time - current_proc["arrival_time"]
            
        # 5. Run the process for its queue's specific quantum
        time_slice = min(quantums[active_level], current_proc["remaining_burst"])
        
        timeline.append({
            "pid": current_proc["pid"],
            "start": current_time,
            "end": current_time + time_slice,
            "level": active_level 
        })
        
        current_time += time_slice
        current_proc["remaining_burst"] -= time_slice
        
        # 6. Process new arrivals DURING this time slice (they must go to Queue 0)
        while unstarted and unstarted[0]["arrival_time"] <= current_time:
            p = unstarted.popleft()
            p["last_added_to_queue"] = current_time
            queues[0].append(p)
            
        # 7. Demotion or Completion
        if current_proc["remaining_burst"] > 0:
            # Process needs more time. Demote it one level down (clamp at queue 2)
            new_level = min(2, active_level + 1)
            current_proc["queue_level"] = new_level
            current_proc["last_added_to_queue"] = current_time
            queues[new_level].append(current_proc)
        else:
            # Process is finished(fully)
            current_proc["completion_time"] = current_time
            completed_processes.append(current_proc)
            
    results_df = pd.DataFrame(completed_processes)
    results_df = results_df[["pid", "arrival_time", "burst_time", "completion_time", "response_time"]]
    
    return results_df, timeline