
import argparse
import random

from datetime import datetime, timedelta, timezone
from pymongo import MongoClient, ASCENDING


# University information
CAMPUSES = ["Main", "Lahore", "Faisalabad"]

PROGRAMS = ["BSCS", "BBA", "BSEE", "BSSE"]

DEPARTMENTS = ["Computing", "Management", "Engineering", "Software"]

SEMESTERS = ["Fall-2025", "Spring-2026", "Fall-2026"]


# Insert documents in batches
def batch_insert(collection, documents, batch_size=2000):

    batch = []

    for document in documents:

        batch.append(document)

        if len(batch) == batch_size:
            collection.insert_many(batch, ordered=False)
            batch.clear()

    if batch:
        collection.insert_many(batch, ordered=False)


def main():

    # Command line arguments
    parser = argparse.ArgumentParser()

    parser.add_argument("--uri", default="mongodb://localhost:27018")
    parser.add_argument("--database", default="riphah_university")
    parser.add_argument("--students", type=int, default=30000)
    parser.add_argument("--enrollments", type=int, default=240000)
    parser.add_argument("--courses", type=int, default=900)
    parser.add_argument("--faculty", type=int, default=1200)
    parser.add_argument("--drop-existing", action="store_true")

    args = parser.parse_args()

    # Set random seed for consistent data generation
    random.seed(57288)

    # Connect to MongoDB
    client = MongoClient(args.uri, serverSelectionTimeoutMS=15000)
    client.admin.command("ping")

    db = client[args.database]

    collections = ["students", "enrollments", "courses", "faculty"]

    # Delete existing collections if requested
    if args.drop_existing:
        for name in collections:
            db.drop_collection(name)

    # Generate student campus distribution
    student_campuses = (
        ["Main"] * (args.students // 2)
        + ["Lahore"] * (args.students // 3)
    )

    student_campuses += [
        "Faisalabad"
    ] * (args.students - len(student_campuses))

    random.shuffle(student_campuses)

    # Generate student records
    students = (
        {
            "_id": student_id,
            "studentId": student_id,
            "name": f"Student {student_id:05d}",
            "program": PROGRAMS[(student_id - 1) % 4],
            "campus": campus,
            "cgpa": round(random.uniform(1.5, 4.0), 2),
            "status": random.choice(
                ["Active", "Graduated", "Suspended"]
            )
        }
        for student_id, campus in enumerate(student_campuses, 1)
    )

    batch_insert(db.students, students)

    # Generate course campus distribution
    course_campuses = (
        ["Main"] * (args.courses // 2)
        + ["Lahore"] * (args.courses // 3)
    )

    course_campuses += [
        "Faisalabad"
    ] * (args.courses - len(course_campuses))

    random.shuffle(course_campuses)

    # Generate course records
    courses = (
        {
            "_id": course_id,
            "courseId": course_id,
            "title": f"Course {course_id:04d}",
            "credits": random.choice([2, 3, 4]),
            "department": DEPARTMENTS[(course_id - 1) % 4],
            "campus": campus
        }
        for course_id, campus in enumerate(course_campuses, 1)
    )

    batch_insert(db.courses, courses)

    # Group courses according to their campuses
    courses_by_campus = {
        campus: [
            course_id
            for course_id, course_campus in enumerate(course_campuses, 1)
            if course_campus == campus
        ]
        for campus in CAMPUSES
    }

    # Starting date for enrollment records
    start_date = datetime(2025, 9, 1, tzinfo=timezone.utc)

    # Generate enrollment records
    def generate_enrollments():

        for enrollment_id in range(1, args.enrollments + 1):

            student_id = random.randint(1, args.students)
            home_campus = student_campuses[student_id - 1]

            # Select campus for enrollment
            if random.random() < 0.05:
                target_campus = random.choice(
                    [campus for campus in CAMPUSES if campus != home_campus]
                )
            else:
                target_campus = home_campus

            available_courses = courses_by_campus[target_campus]

            if not available_courses:
                available_courses = list(range(1, args.courses + 1))

            yield {
                "_id": enrollment_id,
                "enrollmentId": enrollment_id,
                "studentId": student_id,
                "homeCampus": home_campus,
                "courseId": random.choice(available_courses),
                "semester": random.choice(SEMESTERS),
                "grade": random.choice(["A", "B", "C", "D", "F", None]),
                "createdAt": start_date + timedelta(
                    days=random.randint(0, 400)
                )
            }

    batch_insert(db.enrollments, generate_enrollments())

    # Generate faculty records
    faculty = (
        {
            "_id": faculty_id,
            "facultyId": faculty_id,
            "name": f"Faculty {faculty_id:04d}",
            "department": DEPARTMENTS[(faculty_id - 1) % 4],
            "campus": CAMPUSES[(faculty_id - 1) % 3],
            "email": f"faculty{faculty_id}@riphah.edu.pk"
        }
        for faculty_id in range(1, args.faculty + 1)
    )

    batch_insert(db.faculty, faculty)

    # Create database indexes
    db.students.create_index(
        [("studentId", ASCENDING)], unique=True
    )

    db.enrollments.create_index(
        [("studentId", ASCENDING)]
    )

    db.enrollments.create_index(
        [("courseId", ASCENDING)]
    )

    db.courses.create_index(
        [("courseId", ASCENDING)], unique=True
    )

    db.faculty.create_index(
        [("facultyId", ASCENDING)], unique=True
    )

    # Count total documents
    total_documents = sum(
        db[name].count_documents({})
        for name in collections
    )

    # Display generation results
    print("\nDATA GENERATION COMPLETE")

    for name in collections:
        count = db[name].count_documents({})
        print(f"{name}: {count:,}")

    print(
        f"TOTAL DOCUMENTS: {total_documents:,} "
        "(default expected: 272,100)"
    )

    # Close database connection
    client.close()


if __name__ == "__main__":
    main()
