# EduPro Data Model, ER Diagram & Integrity Audit

## Entity-Relationship Diagram

Primary analytical integration links **Users ↔ Transactions ↔ Courses** via `UserID` and `CourseID`. The workbook also ships a `Teachers` lookup table linked through `Transactions.TeacherID` (documented here for schema completeness).

```mermaid
erDiagram
    USERS ||--o{ TRANSACTIONS : "enrolls via"
    COURSES ||--o{ TRANSACTIONS : "enrolled in"
    TEACHERS ||--o{ TRANSACTIONS : "teaches"

    USERS {
        TEXT UserID PK "U00001..U03000 (unique)"
        TEXT UserName "Not null"
        INT Age "Range: 15-35 yrs (mean 24.97)"
        TEXT Gender "Female (1,520) / Male (1,480)"
        TEXT Email "Not analyzed (PII excluded)"
    }

    COURSES {
        TEXT CourseID PK "CR00001..CR00060 (unique)"
        TEXT CourseName "Not null"
        TEXT CourseCategory "12 categories (5 courses each)"
        TEXT CourseType "Free (38) / Paid (22)"
        TEXT CourseLevel "Beginner (21) / Intermediate (18) / Advanced (21)"
        FLOAT CoursePrice "Excluded (non-monetization scope)"
        FLOAT CourseDuration "Hours"
        FLOAT CourseRating "1-5 scale"
    }

    TRANSACTIONS {
        TEXT TransactionID PK "TT00001..TT10000 (unique)"
        TEXT UserID FK "References USERS.UserID"
        TEXT CourseID FK "References COURSES.CourseID"
        DATE TransactionDate "2025-01-01 to 2025-12-30"
        FLOAT Amount "Excluded (non-monetization scope)"
        TEXT PaymentMethod "PayPal / Credit Card / Bank Transfer"
        TEXT TeacherID FK "References TEACHERS.TeacherID"
    }

    TEACHERS {
        TEXT TeacherID PK "TC00001..TC00060 (unique)"
        TEXT TeacherName "Instructor name"
        INT Age "Instructor age"
        TEXT Gender "Female (27) / Male (33)"
        TEXT Expertise "Matches 12 categories"
        INT YearsOfExperience "1-24 yrs"
        FLOAT TeacherRating "1-5 scale"
    }
```

## Referential Integrity & Quality Audit

| Check | Result | Status |
| --- | --- | --- |
| `Users` rows / PK unique / nulls (core fields) | 3,000 / Yes / 0 | Pass |
| `Courses` rows / PK unique / nulls (core fields) | 60 / Yes / 0 | Pass |
| `Transactions` rows / PK unique / nulls (core fields) | 10,000 / Yes / 0 | Pass |
| `Teachers` rows | 60 | Verified |
| Duplicate full transaction rows | 0 | Pass |
| Repeat `(UserID, CourseID)` pairs | 0 | Pass |
| Orphan `Transactions.UserID` | 0 | Pass |
| Orphan `Transactions.CourseID` | 0 | Pass |
| Orphan `Transactions.TeacherID` | 0 | Pass |
| Learners with 0 enrollments | 0 | Pass |
| Courses with 0 enrollments | 0 | Pass |
| Date coverage | 2025-01-01 to 2025-12-30 | Complete |

## Metadata Anomalies Identified

Three catalog entries show a mismatch between the course title and the assigned `CourseLevel` label:

| CourseID | CourseName | Assigned `CourseLevel` | Recommended Action |
| --- | --- | --- | --- |
| `CR00004` | Advanced Python | `Beginner` | Re-tag to `Advanced` or clarify title |
| `CR00006` | Graphic Design Basics | `Advanced` | Re-tag to `Beginner` |
| `CR00053` | React for Beginners | `Advanced` | Re-tag to `Beginner` |
