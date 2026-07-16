import numpy as np
import pandas as pd

def generate_processes(n: int = 25, seed: int = 42, low: int = 1, high: int = 20) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    inter_arrival_gaps = rng.exponential(scale=4.0, size=n)
    arrival_times = np.round(np.cumsum(inter_arrival_gaps)).astype(int)
    arrival_times -= arrival_times[0]
    raw_burst_times = rng.exponential(scale=8.0, size=n)
    burst_times = np.clip(np.round(raw_burst_times), low, high).astype(int)
    df = pd.DataFrame({
        'pid': [f"P{i+1}" for i in range(n)],
        'arrival_time': arrival_times,
        'burst_time': burst_times
    })
    df = df.sort_values(by='arrival_time').reset_index(drop=True)

    return df

