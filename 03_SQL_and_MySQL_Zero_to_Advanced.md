# 03. SQL & MySQL: Zero to Advanced (Hinglish Guide)

Data Analyst interviews mein sabse zyada weightage **SQL** ka hota hai — lagbhag 50% technical questions SQL se aate hain. Dono resume projects mein **MySQL 8.0+** use hua hai (schemas, bulk CSV load, Joins, Conditional Aggregation, CTEs, aur Window Functions). Is guide mein har concept step-by-step table examples aur expected output ke saath cover kiya gaya hai.

---

## 1. Database & Table Creation (`CREATE DATABASE`, `CREATE TABLE`)

**Concept:**
Cleaned CSV ko Python se nikalne ke baad hum MySQL mein database aur structured tables banate hain taaki fast analytical queries chala sakein.

**Common MySQL Data Types:**
- `VARCHAR(n)`: Variable-length text (jaise `student_id VARCHAR(16)`, `city VARCHAR(64)`).
- `INT`: Whole numbers (jaise `mock_number`, `views`).
- `DECIMAL(p, s)`: Exact decimal numbers (`p` = total digits, `s` = decimal ke baad digits). Jaise `DECIMAL(5, 2)` mein `100.00` ya `47.95` store hota hai.
- `DATE`: `YYYY-MM-DD` format mein date (`2026-08-15`).
- `TINYINT(1)`: Boolean flag (`0` ya `1`, jaise `completed`).

```sql
CREATE DATABASE IF NOT EXISTS edtech_dropoff;
USE edtech_dropoff;

CREATE TABLE students (
    student_id VARCHAR(16) PRIMARY KEY,
    city VARCHAR(64) NOT NULL,
    exam_track VARCHAR(64) NOT NULL,
    signup_date DATE NOT NULL
);

CREATE TABLE mock_attempts (
    attempt_id VARCHAR(16) PRIMARY KEY,
    student_id VARCHAR(16) NOT NULL,
    mock_number INT NOT NULL,
    topic VARCHAR(64) NOT NULL,
    score_pct DECIMAL(5, 2) NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);
```

**Expected Output:**
```text
Query OK, 0 rows affected
```
*Note: `PRIMARY KEY` ensure karta hai ki ID unique aur non-null ho, aur `FOREIGN KEY` ensure karta hai ki `mock_attempts` mein sirf valid registered `student_id` hi aaye.*

---

## 2. Core Querying (`SELECT`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`, `LIMIT`)

**SQL Execution Order (Interview Favourite!):**
Hum likhte `SELECT` pehle hain, lekin MySQL run is order mein karta hai:
`FROM` -> `JOIN` -> `WHERE` -> `GROUP BY` -> `HAVING` -> `SELECT` -> `ORDER BY` -> `LIMIT`

Isiliye `WHERE` mein aggregate functions (`AVG(score_pct) > 60`) kaam nahi karte — kyunki `WHERE` grouping se pehle chalta hai! Group banne ke baad filter karne ke liye `HAVING` use hota hai.

```sql
-- Un topics ko dikhao jahan kam se kam 2 attempts hue hain aur avg score < 60 hai
SELECT
    topic,
    COUNT(*) AS total_attempts,
    ROUND(AVG(score_pct), 2) AS avg_score_pct
FROM mock_attempts
WHERE mock_number >= 1
GROUP BY topic
HAVING COUNT(*) >= 2 AND AVG(score_pct) < 60
ORDER BY avg_score_pct ASC
LIMIT 5;
```

**Expected Output:**
```text
+---------------------------+----------------+---------------+
| topic                     | total_attempts | avg_score_pct |
+---------------------------+----------------+---------------+
| Automata Theory (NFA/DFA) |           1750 |         47.95 |
| Art of Teaching           |           1760 |         50.60 |
+---------------------------+----------------+---------------+
```

---

## 3. Joins (`INNER JOIN` vs `LEFT JOIN`)

**Concept:**
Jab data alag-alag tables mein hota hai (jaise `students` aur `mock_attempts`), tab unhe common column (`student_id`) par jodna padta hai.

Suppose humare paas ye 2 chhote tables hain:

**Table: `students`**
| student_id | exam_track |
| :--- | :--- |
| S01 | Bihar STET - CS |
| S02 | BPSC TRE |
| S03 | Bihar STET - CS |

**Table: `mock_attempts`**
| attempt_id | student_id | mock_number |
| :--- | :--- | :---: |
| A1 | S01 | 1 |
| A2 | S01 | 2 |
| A3 | S02 | 1 |

Notice karo: `S03` ne register kiya hai lekin **0 mocks** diye hain!

### 3A. `INNER JOIN` (Sirf matching rows)
```sql
SELECT s.student_id, s.exam_track, m.mock_number
FROM students s
INNER JOIN mock_attempts m
    ON s.student_id = m.student_id;
```

**Expected Output:**
```text
+------------+-----------------+-------------+
| student_id | exam_track      | mock_number |
+------------+-----------------+-------------+
| S01        | Bihar STET - CS |           1 |
| S01        | Bihar STET - CS |           2 |
| S02        | BPSC TRE        |           1 |
+------------+-----------------+-------------+
```
*Problem:* `S03` gayab ho gaya! Agar hum funnel conversion (`Mock 1 % = Mock 1 / Registered`) nikalte waqt `INNER JOIN` lagayenge, toh denominator se `S03` hat jayega aur conversion 100% dikhne lagega (galat analysis!).

### 3B. `LEFT JOIN` (Left table ki SAARI rows + Right table ke matches)
```sql
SELECT s.student_id, s.exam_track, m.mock_number
FROM students s
LEFT JOIN mock_attempts m
    ON s.student_id = m.student_id;
```

**Expected Output:**
```text
+------------+-----------------+-------------+
| student_id | exam_track      | mock_number |
+------------+-----------------+-------------+
| S01        | Bihar STET - CS |           1 |
| S01        | Bihar STET - CS |           2 |
| S02        | BPSC TRE        |           1 |
| S03        | Bihar STET - CS |        NULL |
+------------+-----------------+-------------+
```
*Yahi reason hai ki Project 1 ke funnel query mein `LEFT JOIN` use kiya gaya — taaki woh `553` (`18.4%`) registered candidates jo 0 mocks par drop hue, denominator mein counted rahein!*

---

## 4. Conditional Aggregation (`SUM(CASE WHEN ... THEN 1 ELSE 0 END)`)

**Concept:**
Jab humein ek hi query mein alag-alag conditions ke counts nikalne hon (jaise ek hi table se kitne students ne Mock 1 diya, kitne Mock 3+ tak pahunche, aur kitne single-test dropouts hain), tab `CASE WHEN` ko `SUM()` ya `MAX()` ke andar daal dete hain.

```sql
SELECT
    exam_track,
    COUNT(*) AS total_students,
    SUM(CASE WHEN max_mock = 1 THEN 1 ELSE 0 END) AS single_test_dropouts,
    ROUND(
        SUM(CASE WHEN max_mock = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        1
    ) AS dropout_pct
FROM (
    SELECT s.student_id, s.exam_track, COALESCE(MAX(m.mock_number), 0) AS max_mock
    FROM students s
    LEFT JOIN mock_attempts m ON s.student_id = m.student_id
    GROUP BY s.student_id, s.exam_track
) t
GROUP BY exam_track;
```

**Expected Output (Sample):**
```text
+-----------------+----------------+----------------------+-------------+
| exam_track      | total_students | single_test_dropouts | dropout_pct |
+-----------------+----------------+----------------------+-------------+
| Bihar STET - CS |              2 |                    0 |         0.0 |
| BPSC TRE        |              1 |                    1 |       100.0 |
+-----------------+----------------+----------------------+-------------+
```

*Tip:* `100.0` (decimal) se multiply karna zaroori hai taaki integer division ki wajah se decimal truncate na ho.

---

## 5. Common Table Expressions — CTEs (`WITH cte_name AS (...)`)

**Concept:**
CTE ek temporary named result set hota hai jo sirf usi query ke dauran exist karta hai. Complex nested subqueries likhne ke bajay hum step-by-step CTEs banate hain.

**CTEs kyun use karte hain?**
1. Readability bahut clean ho jaati hai (top-to-bottom logic).
2. Ek hi CTE ko query mein multiple steps mein reuse kar sakte hain.
3. Debugging aasaan hoti hai — har CTE ko alag se `SELECT *` karke check kar sakte hain.

```sql
-- Project 2 Example: Step 1 mein average nikalna, Step 2 mein videos classify karna
WITH non_shorts_benchmarks AS (
    SELECT
        AVG(ctr_pct) AS avg_ctr,
        AVG(avg_retention_pct) AS avg_ret
    FROM youtube_studio_clean
    WHERE video_format <> 'Shorts (<60 sec)'
),
classified_videos AS (
    SELECT
        y.video_id,
        y.subs_per_1k_views,
        CASE
            WHEN y.ctr_pct >= b.avg_ctr AND y.avg_retention_pct >= b.avg_ret THEN 'Viral Winners'
            WHEN y.ctr_pct >= b.avg_ctr AND y.avg_retention_pct < b.avg_ret THEN 'Clickbait Trap'
            WHEN y.ctr_pct < b.avg_ctr AND y.avg_retention_pct >= b.avg_ret THEN 'Hidden Gems'
            ELSE 'Underperformers'
        END AS quadrant
    FROM youtube_studio_clean y
    CROSS JOIN non_shorts_benchmarks b
    WHERE y.video_format <> 'Shorts (<60 sec)'
)
SELECT quadrant, COUNT(*) AS videos, ROUND(AVG(subs_per_1k_views), 2) AS avg_subs_1k
FROM classified_videos
GROUP BY quadrant;
```

**Expected Output (Project 2 Actual Result):**
```text
+-----------------+--------+-------------+
| quadrant        | videos | avg_subs_1k |
+-----------------+--------+-------------+
| Viral Winners   |    233 |       11.43 |
| Clickbait Trap  |    209 |        7.35 |
| Hidden Gems     |    185 |       12.15 |
| Underperformers |    218 |        7.69 |
+-----------------+--------+-------------+
```

---

## 6. Window Functions (`LAG`, `LEAD`, `RANK`, `DENSE_RANK`, `ROW_NUMBER`)

**Concept:**
`GROUP BY` rows ko collapse karke ek summary row bana deta hai. Lekin **Window Functions** har row ko alag rakhte hue uske aas-paas ki rows (window) par calculation karte hain!

Syntax:
```sql
FUNCTION_NAME(...) OVER (PARTITION BY group_col ORDER BY sort_col)
```
- `PARTITION BY`: Data ko buckets mein todta hai (jaise har `student_id` ya har `video_format` ka alag group).
- `ORDER BY`: Har bucket ke andar rows ko kis order mein lagana hai (jaise `mock_number` ascending ya `avg_views` descending).

### 6A. `LAG()` aur `LEAD()` (Previous & Next Row Comparison)
- `LAG(col)`: Pichli row ki value laata hai (Project 1 mein `prev_score_pct` aur `prev_attempt_date` nikalne ke liye use hua).
- `LEAD(col)`: Agli row ki value laata hai.

**Step-by-Step Transformation Example (`LAG`):**

Input rows (`mock_attempts` for `S01` and `S02`):
| student_id | mock_number | score_pct |
| :--- | :---: | :---: |
| S01 | 1 | 45.0 |
| S01 | 2 | 52.0 |
| S01 | 3 | 58.0 |
| S02 | 1 | 60.0 |

Query:
```sql
SELECT
    student_id,
    mock_number,
    score_pct,
    LAG(score_pct) OVER (PARTITION BY student_id ORDER BY mock_number) AS prev_score,
    score_pct - LAG(score_pct) OVER (PARTITION BY student_id ORDER BY mock_number) AS score_gain
FROM mock_attempts;
```

**Expected Output:**
```text
+------------+-------------+-----------+------------+------------+
| student_id | mock_number | score_pct | prev_score | score_gain |
+------------+-------------+-----------+------------+------------+
| S01        |           1 |      45.0 |       NULL |       NULL |
| S01        |           2 |      52.0 |       45.0 |        7.0 |
| S01        |           3 |      58.0 |       52.0 |        6.0 |
| S02        |           1 |      60.0 |       NULL |       NULL |
+------------+-------------+-----------+------------+------------+
```
*Dekho:* `PARTITION BY student_id` ki wajah se `S02` ke Mock 1 ko `S01` ka score nahi mila — `S02` ka window naya start hua isliye `NULL` aaya!

### 6B. `ROW_NUMBER()` vs `RANK()` vs `DENSE_RANK()` (Interview Classic!)

Jab scores tie ho jayein (jaise do logon ke exact `80` marks aayein), tab ye teeno alag behave karte hain:
- `ROW_NUMBER()`: Ties ko ignore karke unique sequence deta hai (`1, 2, 3, 4`).
- `RANK()`: Tie par same rank deta hai, aur **agla number skip kar deta hai** (`1, 2, 2, 4`). Project 2 mein upload windows rank karne ke liye `RANK()` use hua.
- `DENSE_RANK()`: Tie par same rank deta hai, aur **agla number skip nahi karta** (`1, 2, 2, 3`).

```sql
SELECT
    video_format,
    upload_window,
    avg_views,
    ROW_NUMBER() OVER (PARTITION BY video_format ORDER BY avg_views DESC) AS row_num,
    RANK() OVER (PARTITION BY video_format ORDER BY avg_views DESC) AS rnk,
    DENSE_RANK() OVER (PARTITION BY video_format ORDER BY avg_views DESC) AS dense_rnk
FROM window_summary;
```

**Expected Output (with a tie at 1200 views):**
```text
+--------------+-------------------+-----------+---------+-----+-----------+
| video_format | upload_window     | avg_views | row_num | rnk | dense_rnk |
+--------------+-------------------+-----------+---------+-----+-----------+
| Long-Form    | Weekday Evening   |   1444.59 |       1 |   1 |         1 |
| Long-Form    | Weekend Morning   |   1200.00 |       2 |   2 |         2 |
| Long-Form    | Weekday Afternoon |   1200.00 |       3 |   2 |         2 |
| Long-Form    | Late Night        |    981.42 |       4 |   4 |         3 |
+--------------+-------------------+-----------+---------+-----+-----------+
```

---

## Quick Revision Rules
1. **Never use `INNER JOIN`** when counting drop-offs from registration — use `LEFT JOIN` to keep 0-activity users.
2. **`WHERE` filters rows BEFORE `GROUP BY`**, **`HAVING` filters groups AFTER `GROUP BY`**.
3. **Top-N per group** nikalne ke liye CTE mein `DENSE_RANK()` / `RANK()` lagao aur bahar `WHERE rnk <= N` filter karo.
4. **Consecutive events compare karne** ke liye `LAG() OVER (PARTITION BY user_id ORDER BY event_time)` use karo.
