import argparse


def run(args):
    # TODO: time analyze.py (run with subprocess) for different numbers
    # of threads, with and without the GIL, writing a CSV with columns:
    # threads, gil, nogil
    raise NotImplementedError


def plot(args):
    # TODO: read the CSV written by "run" and plot it
    raise NotImplementedError


def main():
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="benchmark analyze.py and write a CSV")
    run_parser.add_argument("path", help="HMDA parquet file")
    run_parser.add_argument("--batches", type=int, required=True, help="batches to simulate per measurement")
    run_parser.set_defaults(func=run)

    plot_parser = subparsers.add_parser("plot", help="plot a CSV written by run")
    plot_parser.add_argument("csv", help="CSV written by run")
    plot_parser.set_defaults(func=plot)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
