
import argparse
import csv
import random
import threading
import time
import uuid

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from pymongo import MongoClient, WriteConcern


# Calculate percentile
def calculate_percentile(values, percentile):
    if not values:
        return 0.0

    values = sorted(values)
    index = int(round((percentile / 100) * (len(values) - 1)))

    return values[min(index, len(values) - 1)]


def main():

    # Command line arguments
    parser = argparse.ArgumentParser()
    parser.add_argument("--uri", default="mongodb://localhost:27018")
    parser.add_argument("--database", default="riphah_university")
    parser.add_argument("--clients", nargs="+", type=int, default=[1, 4, 8, 16])
    parser.add_argument("--duration", type=int, default=60)
    parser.add_argument("--output", default="results/baseline.csv")

    args = parser.parse_args()

    # Connect to MongoDB
    client = MongoClient(args.uri, serverSelectionTimeoutMS=10000)
    client.admin.command("ping")

    db = client[args.database]

    # Check if database contains data
    if not db.students.count_documents({}) or not db.enrollments.count_documents({}):
        raise SystemExit("Database empty. Run generate_data.py first.")

    # Load required IDs
    student_ids = [
        x["studentId"] for x in db.students.find({}, {"studentId": 1})
    ]

    enrollment_ids = [
        x["_id"] for x in db.enrollments.find({}, {"_id": 1}).limit(50000)
    ]

    course_ids = [
        x["courseId"] for x in db.courses.find({}, {"courseId": 1})
    ]

    client.close()

    results = []

    # Run benchmark with different numbers of clients
    for number_of_clients in args.clients:

        end_time = time.monotonic() + args.duration

        all_latencies = []
        latency_lock = threading.Lock()

        totals = {"operations": 0, "errors": 0}
        totals_lock = threading.Lock()

        # Function executed by each client
        def worker(worker_id):

            client = MongoClient(args.uri, serverSelectionTimeoutMS=10000)
            db = client[args.database]

            enrollments = db.get_collection(
                "enrollments",
                write_concern=WriteConcern(w=1)
            )

            latencies = []
            operations = 0
            errors = 0

            while time.monotonic() < end_time:

                choice = random.random()
                start_time = time.perf_counter()

                try:

                    # 70% Read operations
                    if choice < 0.70:

                        student_id = random.choice(student_ids)

                        list(db.enrollments.find(
                            {"studentId": student_id},
                            {
                                "_id": 0,
                                "studentId": 1,
                                "courseId": 1,
                                "semester": 1,
                                "grade": 1
                            }
                        ).limit(30))

                    # 20% Insert operations
                    elif choice < 0.90:

                        student_id = random.choice(student_ids)
                        new_id = str(uuid.uuid4())

                        enrollments.insert_one({
                            "_id": new_id,
                            "enrollmentId": new_id,
                            "studentId": student_id,
                            "homeCampus": random.choice(
                                ["Main", "Lahore", "Faisalabad"]
                            ),
                            "courseId": random.choice(course_ids),
                            "semester": "Benchmark-Week14",
                            "grade": None,
                            "benchmarkGenerated": True
                        })

                    # 10% Update operations
                    else:

                        enrollment_id = random.choice(enrollment_ids)

                        db.enrollments.update_one(
                            {"_id": enrollment_id},
                            {
                                "$set": {
                                    "grade": random.choice(
                                        ["A", "B", "C", "D", "F"]
                                    ),
                                    "lastUpdatedByBenchmark": True
                                }
                            }
                        )

                    # Calculate operation time
                    latency = (time.perf_counter() - start_time) * 1000

                    latencies.append(latency)
                    operations += 1

                except Exception:
                    errors += 1

            client.close()

            # Store results safely between threads
            with latency_lock:
                all_latencies.extend(latencies)

            with totals_lock:
                totals["operations"] += operations
                totals["errors"] += errors

        # Start benchmark
        start_time = time.monotonic()

        with ThreadPoolExecutor(max_workers=number_of_clients) as executor:
            list(executor.map(worker, range(number_of_clients)))

        elapsed_time = max(time.monotonic() - start_time, 0.001)

        # Calculate benchmark results
        result = {
            "clients": number_of_clients,
            "duration_seconds": args.duration,
            "operations": totals["operations"],

            "throughput_ops_per_sec": round(
                totals["operations"] / elapsed_time, 2
            ),

            "average_latency_ms": round(
                mean(all_latencies), 3
            ) if all_latencies else 0,

            "p95_latency_ms": round(
                calculate_percentile(all_latencies, 95), 3
            ),

            "errors": totals["errors"]
        }

        results.append(result)
        print(result)

    # Save results to CSV file
    output_file = Path(args.output)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0])
        )

        writer.writeheader()
        writer.writerows(results)

    print("Saved:", output_file)


if __name__ == "__main__":
    main()
