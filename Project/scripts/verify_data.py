import argparse
from pymongo import MongoClient

# Get database connection details
parser = argparse.ArgumentParser()
parser.add_argument("--uri", default="mongodb://localhost:27018")
parser.add_argument("--database", default="riphah_university")
args = parser.parse_args()

# Connect to MongoDB
client = MongoClient(args.uri, serverSelectionTimeoutMS=10000)
client.admin.command("ping")

db = client[args.database]

# Count documents in each collection
collections = ["students", "enrollments", "courses", "faculty"]
total_documents = 0

for collection in collections:
    count = db[collection].count_documents({})
    total_documents += count

    print(f"{collection:15} {count:>10,}")

# Display total document count
print(f"{'TOTAL':15} {total_documents:>10,}")

# Verify database requirements
assert total_documents >= 200000, "Assignment minimum is 200,000 documents."

missing_student_ids = db.enrollments.count_documents({
    "studentId": {"$exists": False}
})

assert missing_student_ids == 0

print("DATA VERIFICATION PASSED")

# Close database connection
client.close()
