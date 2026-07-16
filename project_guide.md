# Build Guide: CPU Scheduling Simulator

This is a build order, not a spec dump — do the steps in order, test each
one before moving to the next. Every source file already has a docstring
+ TODO describing exactly what it needs to do; this guide is about *why*,
and about the traps that are easy to fall into.

## Project structure

```
scheduling-simulator/
├── .gitignore
├── requirements.txt
├── PROJECT_GUIDE.md
├── src/
│   ├── process_generator.py   # Step 1
│   ├── metrics.py             # Step 2
│   ├── schedulers/
│   │   ├── fcfs.py            # Step 3
│   │   ├── round_robin.py     # Step 4
│   │   └── mlfq.py            # Step 5
│   └── visualize.py           # Step 6
├── tests/                     # write/run these as you go, not at the end
│   ├── test_process_generator.py
│   ├── test_schedulers.py
│   └── test_metrics.py
├── notebooks/
│   └── scheduling_simulation.ipynb   # Step 7 — ties it all together
├── data/       # generated process CSVs land here (gitignored)
└── results/    # generated plots/result CSVs land here (gitignored)
```

Why this shape: algorithm logic lives in `src/` as plain, testable
functions with no notebook/plotting dependencies — so you can unit test
scheduling logic in milliseconds without touching matplotlib. The
notebook only orchestrates: generate data → run schedulers → compute
metrics → plot. That separation is itself something recruiters notice —
it shows you didn't just write one big notebook script.

## Setup

```bash
python -m venv venv
source venv/bin/activate      #or
venv\Scripts\activate   #for windows
pip install -r requirements.txt
pytest                        
```

## Step 1 — `process_generator.py`

Get this right first; every other module depends on its output shape
(`pid`, `arrival_time`, `burst_time` columns).

**The one conceptual decision to make deliberately:** why Exponential
distribution for both fields? Inter-arrival times drawn from an
exponential distribution model a Poisson arrival process — the standard
queueing-theory assumption. Exponential burst times model a workload of
mostly-short jobs with occasional long outliers — which is exactly the
kind of workload where scheduling policy actually changes the outcome (if
every job were the same length, FCFS/RR/MLFQ would all look identical).
Write one sentence like that into your own report — it's the difference
between "I used exponential because the assignment said so" and
demonstrating you understand *why*.

**Trap:** an unclipped exponential can produce a burst time of 0 or of
200 when your target range is [1, 20]. Decide up front whether you clip,
reject-and-resample, or rescale — and be consistent.

Run `pytest tests/test_process_generator.py -v` before moving on.

## Step 2 — `metrics.py`

Small and mechanical, but get the formulas exactly right, because every
downstream number depends on them:

```
turnaround_time = completion_time - arrival_time
waiting_time     = turnaround_time - burst_time
```

Add the assertions from the test file as actual runtime sanity checks
too if you want — `waiting_time` going negative is the single most common
bug signal in a scheduler implementation, and it's much easier to catch
here than by staring at a Gantt chart later.

## Step 3 — `fcfs.py`

The simplest scheduler — build this first so you have a known-good
baseline to compare the harder ones against. Non-preemptive: sort by
arrival time, run each process start-to-finish, `start = max(cpu_free_time,
arrival_time)`.

Once this passes its tests, you have your reference point: RR and MLFQ
results should differ from FCFS, and you should be able to explain *why*
in words before you even build them (hint: it's about what happens when a
short job arrives right behind a long one).

## Step 4 — `round_robin.py`

This is where most implementation bugs live. Build it in this order:

1. First get it working with **only** processes that all arrive at time
   0 — no arrival-queue logic yet, just a ready queue and a quantum.
   Verify by hand on paper with 3–4 processes.
2. Then add arrivals: a process shouldn't be schedulable before its
   `arrival_time`, and if the ready queue empties out with processes still
   waiting to arrive, the CPU must idle forward to the next arrival — not
   deadlock.
3. Then handle the ordering question explicitly: when a process is
   preempted at the same instant another one arrives, which goes to the
   back of the queue first? Pick one, and be ready to explain your choice
   — there isn't a single universally "correct" answer, but there is a
   *consistent* one.

**Trap:** forgetting that `response_time` for RR is the time of the
**first** slice a process gets, not its last. Track it separately from
completion time.

## Step 5 — `mlfq.py`

Don't attempt aging until plain demotion (no promotion) works and passes
tests. Build order:

1. 3 queues, all new arrivals enter queue 0, no demotion yet — this is
   just Round Robin with one queue. Confirm it matches your RR results
   when you use the same quantum.
2. Add demotion: a process that doesn't finish its slice moves to the
   next queue down (clamped at the lowest level).
3. Add aging last: track how long each process has waited in queues 1/2,
   and promote it back to queue 0 if it crosses your threshold. Without
   this, a steady stream of short new arrivals can starve a long job
   forever — that's the actual real-world bug MLFQ+aging exists to fix,
   so it's worth deliberately testing (e.g. generate a workload with one
   long process and many short ones, and check the long process still
   completes in a reasonable time).

## Step 6 — `visualize.py`

Gantt chart: one horizontal bar per `(start, end)` timeline entry, y-axis
= process. Sort pids numerically (`P10` should not sort before `P2`).
Comparison bar chart: AWT/ATT/response time grouped by algorithm — this
is the chart that makes your README's results table credible at a
glance.

## Step 7 — the notebook

Only once all of the above pass their tests: generate one process set,
run all three schedulers on the *same* data, compute metrics, plot Gantt
charts, plot the comparison, and write a short discussion section
covering:
- Which algorithm won on AWT/ATT, and why (tie it back to preemption
  overhead / long-job blocking).
- Which won on response time, and why that matters for interactive
  systems even when it costs some AWT/ATT.
- Why makespan should come out identical across all three (single CPU,
  same total work, no unnecessary idling — if yours *don't* match, that's
  a bug worth chasing before you write up results).

## Before you push to GitHub

- Delete `data/` and `results/` contents (or trust the `.gitignore`) —
  commit the *code that generates* results, not one run's output.
- Make sure `pytest` passes clean from a fresh `venv`.
- Rewrite the README's results table with your own actual numbers, not
  placeholder ones — copying numbers from someone else's run defeats the
  point of building it yourself.