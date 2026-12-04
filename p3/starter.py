import argparse
import csv

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

# rows per batch.  We process in batches so we don't bring too much
# data into memory at once (it wouldn't fit).
BATCH_SIZE = 50_000

# months past this are not tracked
YEARS = 30


class AmortizationTable:
    """Monthly schedule for one loan: element i of each list is for month i+1."""
    def __init__(self):
        self.principal_paid = []
        self.interest_paid = []
        self.remaining = []


def amortize(amount, rate, term):
    """Monthly schedule for a fixed-rate, fully amortizing loan.

    amount: dollars; rate: annual percent (e.g., 3.0); term: months.
    Returns an AmortizationTable.
    """
    r = rate / 100 / 12  # annual percent -> monthly fraction (e.g., 3.0 -> 0.0025)
    payment = amount * r / (1 - (1 + r) ** -term)
    balance = amount
    table = AmortizationTable()
    for _ in range(term):
        interest = balance * r
        principal = payment - interest
        balance = max(balance - principal, 0.0)
        table.principal_paid.append(principal)
        table.interest_paid.append(interest)
        table.remaining.append(balance)
    return table


class CohortSimulator:
    def __init__(self, path, num_batches=None, threads=1):
        """Simulates the first num_batches batches of the parquet file (None for all)."""
        assert threads == 1, "multi-threading not implemented yet"
        self.path = path
        self.num_batches = num_batches
        self.threads = threads
        self.remaining = None

    def batch_iter(self):
        """Yields batches of fixed-rate mortgages with float amount, float rate,
        and int term columns, skipping rows with missing or invalid values."""
        # approved (originated), conventional (not FHA/VA/USDA), first-lien,
        # fixed-rate (no intro rate period, so not an ARM), fully amortizing
        fixed_rate_mortgage = (
            (pc.field("action_taken") == 1) &
            (pc.field("loan_type") == 1) &
            (pc.field("lien_status") == 1) &
            (pc.field("intro_rate_period") == "NA") &
            (pc.field("open_end_line_of_credit") == 2) &
            (pc.field("reverse_mortgage") == 2) &
            (pc.field("balloon_payment") == 2) &
            (pc.field("interest_only_payment") == 2) &
            (pc.field("negative_amortization") == 2) &
            (pc.field("other_nonamortizing_features") == 2)
        )
        # rate and term are strings that may be "NA", "Exempt", etc.
        valid_numbers = (
            pc.match_substring_regex(pc.field("interest_rate"), r"^\d+(\.\d+)?$") &
            pc.match_substring_regex(pc.field("loan_term"), r"^\d+$")
        )

        f = pq.ParquetFile(self.path)
        for i, batch in enumerate(f.iter_batches(batch_size=BATCH_SIZE)):
            batch = batch.filter(fixed_rate_mortgage & valid_numbers)
            batch = pa.RecordBatch.from_arrays([
                pc.cast(batch["loan_amount"], "float64"),
                pc.cast(batch["interest_rate"], "float64"),
                pc.cast(batch["loan_term"], "int64"),
            ], names=["amount", "rate", "term"])
            yield batch.filter((pc.field("amount") > 0) &
                               (pc.field("rate") > 0) &
                               (pc.field("term") > 0)).to_pylist()
            if self.num_batches and self.num_batches == i+1:
                return

    def process_batch(self, batch):
        """Adds each loan's remaining balance to self.remaining[month]."""
        for loan_row in batch:
            amortization_tbl = amortize(loan_row["amount"], loan_row["rate"], loan_row["term"])

            # loop over months
            for month, balance in enumerate(amortization_tbl.remaining):
                if month >= len(self.remaining):
                    break
                self.remaining[month] += balance

    def clear_remaining(self, years):
        self.remaining = [0.0] * (years * 12)

    def run(self, load_only=False):
        self.clear_remaining(YEARS)
        for i, batch in enumerate(self.batch_iter()):
            print(f"batch {i}: {len(batch)} loans")
            if not load_only:
                self.process_batch(batch)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", help="HMDA parquet file")
    parser.add_argument("--batches", type=int, default=0,
                        help=f"batches of {BATCH_SIZE} rows to simulate (0 for all)")
    parser.add_argument("--threads", type=int, default=1, help="worker threads (only 1 supported for now)")
    parser.add_argument("--load-only", action="store_true", help="load batches without simulating them")
    args = parser.parse_args()
    assert args.batches >= 0, "batches must be >= 0"
    batches = args.batches if args.batches else None

    sim = CohortSimulator(args.path, batches, args.threads)
    sim.run(args.load_only)

    with open("output.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["month", "billions_remaining"])
        for month, remaining in enumerate(sim.remaining, start=1):
            writer.writerow([month, round(remaining / 1e9, 3)])

    print("wrote output.csv:")
    with open("output.csv") as f:
        print(f.read(), end="")


if __name__ == "__main__":
    main()
