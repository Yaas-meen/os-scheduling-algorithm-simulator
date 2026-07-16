from src.process_generator import generate_processes


def test_generates_requested_count():
    df = generate_processes(n=25, seed=1)
    assert len(df) == 25


def test_reproducible_with_same_seed():
    df1 = generate_processes(n=10, seed=7)
    df2 = generate_processes(n=10, seed=7)
    assert df1.equals(df2)


def test_burst_time_within_bounds():
    df = generate_processes(n=50, seed=1, low=1, high=20)
    assert df["burst_time"].min() >= 1
    assert df["burst_time"].max() <= 20


def test_sorted_by_arrival_time():
    df = generate_processes(n=25, seed=1)
    assert list(df["arrival_time"]) == sorted(df["arrival_time"])


def test_arrival_times_non_negative():
    df = generate_processes(n=25, seed=1)
    assert (df["arrival_time"] >= 0).all()
