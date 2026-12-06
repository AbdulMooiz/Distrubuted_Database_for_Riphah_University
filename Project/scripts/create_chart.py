
import argparse
import csv
from pathlib import Path
import matplotlib.pyplot as plt


# Get input and output file paths
parser = argparse.ArgumentParser()
parser.add_argument("--input", default="results/baseline.csv")
parser.add_argument("--output", default="charts/throughput_chart.png")

args = parser.parse_args()


# Read benchmark results from CSV file
with open(args.input, newline="", encoding="utf-8") as file:
    data = list(csv.DictReader(file))


# Check if benchmark results are available
if not data or not data[0].get("throughput_ops_per_sec"):
    raise SystemExit("Run benchmark.py first.")


# Get clients and throughput values
clients = [int(row["clients"]) for row in data]

throughput = [
    float(row["throughput_ops_per_sec"]) for row in data
]


# Create output directory if it does not exist
output_file = Path(args.output)
output_file.parent.mkdir(parents=True, exist_ok=True)


# Create throughput graph
plt.figure(figsize=(8, 5))

plt.plot(clients, throughput, marker="o")

plt.title("MongoDB Baseline Throughput — Riphah University")
plt.xlabel("Concurrent clients")
plt.ylabel("Throughput (operations/second)")

plt.xticks(clients)
plt.grid(True, alpha=0.3)

plt.tight_layout()

# Save graph as an image
plt.savefig(output_file, dpi=160)

print("Saved:", args.output)
