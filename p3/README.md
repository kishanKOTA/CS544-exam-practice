# P3 (3% of grade): Performance Optimization

## Overview

In this project, we'll give you a correct, but slow, solution.  You
need to use what we learned in class to optimize.  Implement a cache,
use threads, disable the GIL, and take advantage of Parquet's
column-oriented layout.

## Learning Objectives

- Implement a cache
- Correctly use threads
- Read select columns from parquet files
- Benchmark performance for different parameters

Before starting, review general project directions from class.

## Corrections/Clarifications

- Oct 14: autobadger 2.4.0 is released for P3. See the Tester section.

## AI Usage

Feel free to use opencode with Gemini (as in P2), or whatever other AI
tooling you prefer.  Make sure you understand all your code, asking
followup questions to your model if anything doesn't make sense
(otherwise you won't learn much!).

LLMs tend to overcomplicate things (be assertive, and don't let
them!).

## Setup

Copy the starter files from the `p3` directory in the main repo to
your project repo.  You'll do your work in `analyze.py`, which starts
as a copy of `starter.py`:

```bash
cp Dockerfile requirements.txt starter.py bench.py <PROJECT REPO>
cd <PROJECT REPO>
cp starter.py analyze.py
git add Dockerfile requirements.txt starter.py analyze.py bench.py
git commit -m 'starter code'
```

Download the 2021 HMDA loan data into a `data` directory:

```bash
mkdir -p data
wget https://pages.cs.wisc.edu/~harter/cs544/data/2021_public_lar.parquet -O data/2021_public_lar.parquet
```

Do NOT "git add" or "git commit" the `data` directory.

### Python Environment

We'll use a free-threaded build of Python 3.14 (which can run without
the GIL).  Install it on your VM, then create a venv and install the
packages in `requirements.txt`:

```bash
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt-get update
sudo apt-get install -y python3.14-nogil python3.14-venv
python3.14-nogil -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Don't commit `venv` either.  Run `source venv/bin/activate` again
whenever you start a new terminal.

### Running

Run `analyze.py` on the first 10 batches:

```bash
python3 analyze.py --batches=10 data/2021_public_lar.parquet
```

You should see a line for each batch, followed by the contents of
`output.csv` (the total remaining balance, in billions, for each
month).

### Running with Docker

We'll also run `analyze.py` in a container, with a memory limit.  The
`data` directory is mounted (read-only) at `/data`, and the program
writes `output.csv` to `/out`, which we mount from an `out` directory:

```bash
mkdir -p out
docker build -t p3 .
docker run --rm --memory=4g \
  -v ./data:/data:ro -v ./out:/out \
  p3 python3.14-nogil -u /app/analyze.py /data/2021_public_lar.parquet --batches=10
```

The command after `p3` is what runs in the container.  You need to
rebuild the image each time you change your code.  Don't commit `out`.

## Part 1: Amortization Cache

Many loans have the same amount, rate, and term, but `analyze.py`
calls `amortize` for every loan, recomputing the same schedules over
and over.  Add a cache to `analyze.py` so that each amount/rate/term
combination is only amortized once (or rarely, if it gets evicted).

You decide how big the cache should be, and what to do when it is full
(for example, evict the oldest entry, evict the least recently used
entry, or stop adding entries).

Time a run before and after adding your cache:

```bash
time python3 analyze.py --batches=10 data/2021_public_lar.parquet
```

How much faster is your version?

## Part 2: Threads

Remove the `assert` that requires `--threads` to be 1, and use the
specified number of threads to process each batch.  You decide whether
to start new threads for each batch or reuse the same threads for all
batches.

Use locking correctly: any time a thread accesses a value or data
structure that other threads also use (for example, your cache from
Part 1 or the remaining balance totals), it must hold a lock.

Our Python is a free-threaded build, so it runs without the GIL by
default.  You can choose with the `PYTHON_GIL` environment variable:

```bash
time PYTHON_GIL=1 python3 analyze.py --batches=3 --threads=4 data/2021_public_lar.parquet  # with GIL
time PYTHON_GIL=0 python3 analyze.py --batches=3 --threads=4 data/2021_public_lar.parquet  # without GIL
```

## Part 3: Column Pruning

The Parquet file has 99 columns, but `analyze.py` only uses a few of
them.  Parquet is a column-oriented format: the values for each column
are stored together, so a reader can skip the columns it doesn't need
entirely.  Right now, `analyze.py` reads all 99.

Adapt the pyarrow code in `analyze.py` so that it only reads the
columns that are actually needed from the Parquet file.

Use `--load-only` to time just the loading, before and after your
change:

```bash
time python3 analyze.py --batches=100 --load-only data/2021_public_lar.parquet
```

## Part 4: Benchmarking

Finish the starter code in `bench.py`:

* `run` should time `analyze.py` with 1, 2, 4, and 8 threads, each
  with and without the GIL, and write the results to `threads.csv`
  with columns `threads`, `gil`, and `nogil` (seconds).
* `plot` should read that CSV and write a line plot to `threads.svg`
  (x-axis: threads, y-axis: seconds, one line per GIL mode).

The GIL can only be chosen when Python starts, so `run` should start
each measurement as a separate process with `subprocess.run`.

Use 10 batches for each run:

```bash
python3 bench.py run data/2021_public_lar.parquet --batches=10
python3 bench.py plot threads.csv
```

Or in a container (the files end up in `out`):

```bash
docker run --rm --memory=4g -v ./data:/data:ro -v ./out:/out \
  p3 python3.14-nogil -u /app/bench.py run /data/2021_public_lar.parquet --batches=10
docker run --rm -v ./out:/out p3 python3.14-nogil -u /app/bench.py plot threads.csv
cp out/threads.csv out/threads.svg .
```

Your measurements may vary, but the plot should look something like this:

<img src="threads.svg" width=300>

## Fun

Our version takes 180 seconds:

```
time docker run --rm --memory=4g   -v ../solution/data:/data:ro -v ./out:/out   p3 python3.14-nogil -u /app/analyze.py /data/2021_public_lar.parquet --threads=4
```

Can you think of any further optimizations to beat that?

## Submission

Read the directions [here](../projects.md) about how to create the
repo.

Your submission repo should contain the following files:

```
Dockerfile
requirements.txt
starter.py
analyze.py
bench.py
threads.csv
threads.svg
```

You must be able to clone your repo to a fresh directory, then build
and run it like this:

```bash
docker build -t p3 .
docker run --rm --memory=4g \
  -v ./data:/data:ro -v ./out:/out \
  p3 python3.14-nogil -u /app/analyze.py /data/2021_public_lar.parquet --batches=10 --threads=4
```

## Tester

Oct 14: autobadger 2.4.0 is released! Try `autobadger --project p3 --verbose` on your VM to debug.
