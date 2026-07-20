import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd

def gantt_chart(timeline: list[dict], title: str, ax=None, colored_by_level: bool = False):
    if ax is None:
        fig, ax = plt.subplots(figsize=(12, 6))

    unique_pids = list(set([entry["pid"] for entry in timeline]))
    unique_pids.sort(key=lambda x: int(x[1:]) if x[1:].isdigit() else x, reverse=True)
    
    pid_to_y = {pid: idx for idx, pid in enumerate(unique_pids)}

    level_colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
    seen_levels = set()

    for entry in timeline:
        pid = entry["pid"]
        start = entry["start"]
        end = entry["end"]
        width = end - start
        y_pos = pid_to_y[pid]

        kwargs = {"edgecolor": "black", "height": 0.6}

        if colored_by_level and "level" in entry:
            level = entry["level"]
            seen_levels.add(level)
            kwargs["color"] = level_colors[level % len(level_colors)]
        else:
            kwargs["color"] = '#1f77b4'

        ax.barh(y_pos, width, left=start, **kwargs)

    ax.set_yticks(range(len(unique_pids)))
    ax.set_yticklabels(unique_pids)
    ax.set_xlabel("Time Units")
    ax.set_ylabel("Processes")
    ax.set_title(title, pad=15)
    ax.grid(axis='x', linestyle='--', alpha=0.5)

    if colored_by_level and seen_levels:
        legend_elements = [
            mpatches.Patch(color=level_colors[lvl % len(level_colors)], label=f'Queue Level {lvl}') 
            for lvl in sorted(seen_levels)
        ]
        ax.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(1.15, 1))

    return ax


def metrics_comparison_bar(summary_dict: dict, title: str = "Algorithm Comparison", ax=None):
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 6))

    df = pd.DataFrame(summary_dict)
    df.plot(kind='bar', ax=ax, width=0.8, edgecolor='black', zorder=3)

    ax.set_title(title, pad=15)
    ax.set_ylabel("Time Units")
    ax.set_xticklabels(ax.get_xticklabels(), rotation=15, ha='right')    
    ax.grid(axis='y', linestyle='--', alpha=0.7, zorder=0)
    ax.legend(title="Algorithms", loc='upper left', bbox_to_anchor=(1, 1))

    return ax