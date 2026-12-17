# Demo Test Inputs

Run `python main.py`, then follow these in order.

## 1. Register students (Student Management)

| ID | Name | Email | Department |
|----|------|-------|------------|
| S101 | Ali Khan | ali@uni.edu | Computer Science |
| S102 | Sara Ahmed | sara@uni.edu | Software Engineering |
| S103 | Usman Tariq | usman@uni.edu | Information Technology |

- Add S101 again. Expected: "Duplicate ID" error.
- Search S102. Expected: only Sara is shown.
- Delete S103. Expected: two students remain.

## 2. Submit requests (Submit Request)

| Student ID | Service | Description | Expected token |
|------------|---------|-------------|----------------|
| S101 | IT Support | Cannot log in to the student portal | T001 |
| S102 | Fee Department | Fee challan shows the wrong amount | T002 |

## 3. Serve the queue (Queue Management)

1. Click **Call Next Student**. Expected: T001 is being served.
2. Click **Complete Current**. Expected: T001 is completed.
3. T002 is now next in line.

## 4. Check results

- **Request History:** T001 is Completed and T002 is Waiting.
- **Admin Panel:** 2 students, 2 requests, 1 waiting, 1 completed.
