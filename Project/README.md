
# Riphah-ADBMS_Project-baseline

## Advanced Database Systems — Semester Project

**Project:** Design, Build, and Break a Distributed Database  
**Deliverable:** Week 14 — Part A (Design and Baseline)  
**Semester:** 7th Semester  
**University:** Riphah International University

### Group Members

1. Sharaiz Ahmed — 57288
2. Abdul Moiz — 54482
3. Ahmed Raza — 54471
4. Murtaza Ali

---

## 1. Project Introduction

This project is based on a university database system for Riphah University. It represents three campuses: Main, Lahore, and Faisalabad.

The main purpose of Week 14 is to generate university data, store it in MongoDB, and measure the performance of a single-node database.

We are using MongoDB 7.0 with Docker Compose. Python is used to generate data, verify database records, run benchmark tests, and create performance charts.

This repository covers only Week 14 Part A. The distributed database implementation, including replica sets and sharding, will be completed in the next stages of the project.

## 2. Technologies Used

- Python 3
- MongoDB 7.0
- Docker Desktop
- Docker Compose
- PyMongo
- Matplotlib
- CSV

## 3. Project Structure

```text
Riphah-ADBMS_Project-baseline/
│
├── docker-compose.yml
├── requirements.txt
├── .gitignore
├── README.md
│
├── scripts/
│   ├── generate_data.py
│   ├── verify_data.py
│   ├── benchmark.py
│   └── create_chart.py
│
├── results/
│   └── baseline.csv
│
├── charts/
│   └── throughput_chart.png
│
├── documentation/
│   └── Design_Document.docx
│
└── presentation/
    └── Week14_PartA_Slides.pptx
```

## 4. Requirements

Before running the project, make sure the following software is installed:

- Python 3
- Docker Desktop
- Git
- Visual Studio Code (optional)

Make sure Docker Desktop is running before starting MongoDB.

## 5. Python Environment Setup

Open the project folder in VS Code and open the PowerShell terminal.

### Step 1: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 2: Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Upgrade pip

```powershell
python -m pip install --upgrade pip
```

### Step 4: Install required packages

```powershell
pip install -r requirements.txt
```

## 6. Start MongoDB

We are using a single-node MongoDB container for our Week 14 baseline.

Make sure Docker Desktop is running.

### Step 1: Start MongoDB

```powershell
docker compose up -d
```

### Step 2: Check container status

```powershell
docker compose ps
```

### Step 3: Test MongoDB connection

```powershell
docker exec -it riphah-week14-mongodb mongosh --quiet --eval "db.adminCommand('ping')"
```

If MongoDB is working correctly, the response should include:

```text
{ ok: 1 }
```

**MongoDB Connection URL:**

```text
mongodb://localhost:27018
```

## 7. Generate University Data

After starting MongoDB, run the following command:

```powershell
python scripts/generate_data.py --uri mongodb://localhost:27018 --drop-existing
```

This script generates four collections:

| Collection | Number of Documents |
|---|---:|
| Students | 30,000 |
| Enrollments | 240,000 |
| Courses | 900 |
| Faculty | 1,200 |
| **Total** | **272,100** |

The generator uses a fixed random seed to make the generated data reproducible.

The `--drop-existing` option removes existing collections before generating new records.

## 8. Verify Database Records

After generating the data, run:

```powershell
python scripts/verify_data.py --uri mongodb://localhost:27018
```

This script checks:

- Total number of documents.
- Whether all four collections contain data.
- Whether enrollment records contain the required `studentId` field.

The database should contain at least 200,000 documents.

A successful verification should display:

```text
DATA VERIFICATION PASSED
```

## 9. Run the Baseline Benchmark

Our benchmark uses three types of database operations:

| Operation | Percentage |
|---|---:|
| Read student enrollment records | 70% |
| Insert new enrollment records | 20% |
| Update enrollment grades | 10% |

The benchmark tests four different numbers of concurrent clients:

- 1 client
- 4 clients
- 8 clients
- 16 clients

Each test runs for 60 seconds.

Run the following command:

```powershell
python scripts/benchmark.py --uri mongodb://localhost:27018 --clients 1 4 8 16 --duration 60 --output results/baseline.csv
```

The benchmark measures the following:

- **Throughput:** Number of completed operations per second.
- **Average Latency:** Average time required to complete an operation.
- **P95 Latency:** Time within which 95% of successful operations are completed.
- **Errors:** Number of operations that fail during testing.

The benchmark results are automatically saved in:

```text
results/baseline.csv
```

## 10. Generate Throughput Chart

After the benchmark finishes, run:

```powershell
python scripts/create_chart.py
```

The chart will be saved in:

```text
charts/throughput_chart.png
```

The graph shows how database throughput changes when the number of concurrent clients increases.

## 11. Stop MongoDB

After completing the experiments, stop the MongoDB container using:

```powershell
docker compose stop
```

This stops MongoDB without deleting the stored database records.

**Important:** Avoid using the following command if you want to keep your generated database data:

```powershell
docker compose down -v
```

To start MongoDB again later, use:

```powershell
docker compose up -d
```

## 12. Week 14 Deliverables

The following items are included in our Week 14 submission:

- Docker Compose file for single-node MongoDB.
- Python data generator.
- Database verification script.
- Python benchmark script.
- Baseline benchmark results in CSV format.
- Throughput performance chart.
- Design document (maximum four pages).
- Presentation slides (maximum six slides).

The CSV results and chart must contain actual measurements from running the benchmark.

## 13. Future Work

In Week 15, we will implement the distributed MongoDB database using sharding and replica sets. We will also compare its performance with the single-node baseline.

In Week 16, we will perform failure testing, network partition testing, and data consistency checks.

## 14. Conclusion

In Week 14, our main focus is to prepare a university-based database, generate a large amount of data, and measure the performance of a single-node MongoDB server.

We have prepared a reproducible data generator and a benchmark workload to evaluate database performance.

The results from this stage will be used as a baseline for comparison with our distributed database in the next stages of the project.

---

**Project Status:** Week 14 — Design and Single-Node Baseline

**Course:** Advanced Database Systems  
**Semester:** 7th Semester  
**University:** Riphah International University
