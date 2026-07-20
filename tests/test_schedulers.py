import pandas as pd
import pytest

from src.process_generator import generate_processes
from src.metrics import compute_metrics
from src.schedulers.fcfs import fcfs
from src.schedulers.round_robin import round_robin
from src.schedulers.mlfq import mlfq

IMPLEMENTED_SCHEDULERS = [
("FCFS", lambda df: fcfs(df)),
("Round Robin", lambda df: round_robin(df, quantum=4)),
("MLFQ", lambda df: mlfq(df))
]

@pytest.fixture
def sample_processes():
    return generate_processes(n=25, seed=42)


@pytest.mark.parametrize("name,scheduler", IMPLEMENTED_SCHEDULERS)
def test_no_negative_waiting_time(name, scheduler, sample_processes):
    results, _ = scheduler(sample_processes)
    results = compute_metrics(results)
    assert (results["waiting_time"] >= 0).all(), f"{name} produced negative waiting time"


@pytest.mark.parametrize("name,scheduler", IMPLEMENTED_SCHEDULERS)
def test_completion_not_before_minimum_possible(name, scheduler, sample_processes):
    results, _ = scheduler(sample_processes)
    assert (results["completion_time"] >= results["arrival_time"] + results["burst_time"]).all(), (
        f"{name} finished a process before arrival_time + burst_time"
    )


@pytest.mark.parametrize("name,scheduler", IMPLEMENTED_SCHEDULERS)
def test_every_process_accounted_for(name, scheduler, sample_processes):
    results, _ = scheduler(sample_processes)
    assert set(results["pid"]) == set(sample_processes["pid"])


@pytest.mark.parametrize("name,scheduler", IMPLEMENTED_SCHEDULERS)
def test_response_time_not_negative(name, scheduler, sample_processes):
    results, _ = scheduler(sample_processes)
    assert (results["response_time"] >= 0).all()


def test_makespan_equal_across_algorithms(sample_processes):
    if len(IMPLEMENTED_SCHEDULERS) < 2:
        pytest.skip("implement at least two schedulers to run this check")
    makespans = []
    for name, scheduler in IMPLEMENTED_SCHEDULERS:
        results, _ = scheduler(sample_processes)
        makespans.append(results["completion_time"].max())
    assert len(set(makespans)) == 1, f"makespans differ: {dict(zip([n for n,_ in IMPLEMENTED_SCHEDULERS], makespans))}"
