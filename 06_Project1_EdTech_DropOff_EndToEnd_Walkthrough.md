# 06. Project 1 End-to-End Walkthrough: EdTech Candidate Drop-Off Analysis (Hinglish)

Yeh guide mere pehle resume project (**EdTech Competitive Exam Candidate Drop-Off & Retention Analysis**) ka complete Hinglish breakdown hai — business problem se lekar raw data cleaning, engineered metrics, aur chaaro MySQL queries line-by-line.

Repo Link: https://github.com/negeinno/EdTech-Competitive-Exam-Candidate-Drop-off-Analysis

---

## 1. Business Problem & Motivation

Online competitive exam platforms (jaise Bihar STET - CS aur BPSC TRE ke mock test portals) par ek common problem hoti hai: **registrations toh bahut hote hain, lekin zyada tar students 1 ya 2 mock tests dekar platform chhod dete hain.**

Product team ko 4 concrete questions ke answers chahiye the:
1. Retention funnel (`Registered -> Mock 1 -> Mock 3+ -> Mock 5+`) mein sabse bada drop-off kahan ho raha hai?
2. Kya Mock 1 mein kam score (`<40%`) aane se student turant quit kar deta hai?
3. Jo students do mocks ke beech kam se kam `30 minutes` revision videos dekhte hain, kya unka next mock score genuinely improve hota hai?
4. Kaunse syllabus topics sabse zyada tough ya frustrating hain (low score + high skip rate)?

---

## 2. Dataset Schema (3 Tables)

Data `scripts/generate_exam_data.py` (`random.seed(42)`) se realistic noise ke saath simulate kiya gaya aur `scripts/clean_and_prepare.py` se clean kiya gaya:

1. **`students`** (`3,040` raw -> `3,000` clean rows)
   - Columns: `student_id` (PK), `city`, `exam_track`, `signup_date`, `device_type`
   - Exam tracks: `Bihar STET - Computer Science` (1,354), `BPSC TRE` (1,032), `Bihar STET - General` (614)
2. **`mock_attempts`** (`10,816` raw -> `10,620` clean rows)
   - Columns: `attempt_id` (PK), `student_id` (FK), `mock_number`, `attempt_date`, `topic`, `total_questions`, `correct_answers`, `wrong_answers`, `skipped_questions`, `score_pct`, `duration_minutes`, `accuracy_pct`, `skip_rate_pct`
3. **`video_logs`** (`5,111` raw -> `5,111` clean rows)
   - Columns: `log_id` (PK), `student_id` (FK), `topic`, `watch_date`, `watch_minutes`, `completed`
   - *Note:* Raw `mock_attempts` (`10,816`) + `video_logs` (`5,111`) milakar **15,927 (15,900+) engagement logs** bante hain.

---

## 3. Step-by-Step Python Cleaning & Feature Engineering (`clean_and_prepare.py`)

### Step 3A: Cleaning `students` (`3,040 -> 3,000`)
- **Rule 1 (Deduplication):** `drop_duplicates(subset=["student_id"], keep="first")` se `40` duplicate registration entries hatayin.
- **Rule 2 (City Normalization):** `64` missing cities ko `"Unknown"` se fill kiya, `.str.strip()` se extra spaces hataye, aur `.str.title()` se `"  patna "` / `"PATNA"` ko `"Patna"` banaya.
- **Rule 3 (Date Standardization):** `pd.to_datetime(...).dt.strftime("%Y-%m-%d")` se consistent MySQL `DATE` format banaya.

```python
df = df.drop_duplicates(subset=["student_id"], keep="first").copy()
df["city"] = (
    df["city"]
    .fillna("Unknown")
    .astype(str)
    .str.strip()
    .replace("", "Unknown")
    .str.title()
)
```

### Step 3B: Cleaning `mock_attempts` (`10,816 -> 10,620`) & Engineering KPIs
- **Rule 1 (Deduplication):** `35` duplicate `attempt_id` rows remove kin.
- **Rule 2 (Referential Integrity):** `df[df["student_id"].isin(valid_student_ids)]` se check kiya ki har attempt ka valid `student_id` `students` table mein ho.
- **Rule 3 (Buggy Score/Duration Filtering):** `161` corrupt rows hatayin jahan `score_pct < 0` ya `score_pct > 100` tha, ya `duration_minutes <= 0` tha.
- **Rule 4 (Engineered Metrics):**
  - `accuracy_pct`: Attempted questions (`correct + wrong`) par accuracy — skipped questions ko punish nahi karta:
    ```python
    attempted_q = df["correct_answers"] + df["wrong_answers"]
    df["accuracy_pct"] = (
        (df["correct_answers"] / attempted_q.replace(0, pd.NA)) * 100.0
    ).fillna(0.0).round(2)
    ```
  - `skip_rate_pct`: Kitne percent questions student ne attempt hi nahi kiye:
    ```python
    df["skip_rate_pct"] = ((df["skipped_questions"] / df["total_questions"]) * 100.0).round(2)
    ```

### Step 3C: Cleaning `video_logs` (`5,111 -> 5,111`)
- `226` missing `watch_minutes` values ko **drop karne ke bajay column median (`24.6` mins)** se impute kiya.
- *Why median?* Kyunki video watch duration right-skewed hota hai (kuch users video open chhod dete hain), toh median outliers se safe rehta hai aur valid watch events preserve rehte hain.

**Expected Console Summary:**
```text
[Students] Raw: 3,040 | Dupes removed: 40 | Missing cities filled: 64 | Clean: 3,000
[Attempts] Raw: 10,816 | Dupes removed: 35 | Invalid score/duration dropped: 161 | Clean: 10,620
[Video Logs] Raw: 5,111 | Missing watch_minutes imputed (median=24.6m): 226 | Clean: 5,111
```

---

## 4. All 4 MySQL Queries Explained Line-by-Line (`schema_and_analysis.sql`)

### Query 1: Multi-Stage Retention Funnel by Exam Track
```sql
WITH student_milestones AS (
    SELECT
        s.student_id,
        s.exam_track,
        MAX(CASE WHEN m.mock_number = 1 THEN 1 ELSE 0 END) AS reached_mock_1,
        MAX(CASE WHEN m.mock_number >= 3 THEN 1 ELSE 0 END) AS reached_mock_3,
        MAX(CASE WHEN m.mock_number >= 5 THEN 1 ELSE 0 END) AS reached_mock_5
    FROM students s
    LEFT JOIN mock_attempts m
        ON s.student_id = m.student_id
    GROUP BY s.student_id, s.exam_track
)
SELECT
    exam_track,
    COUNT(*) AS registered_candidates,
    SUM(reached_mock_1) AS mock_1_candidates,
    ROUND(SUM(reached_mock_1) * 100.0 / COUNT(*), 1) AS mock_1_pct,
    SUM(reached_mock_3) AS mock_3_plus_candidates,
    ROUND(SUM(reached_mock_3) * 100.0 / COUNT(*), 1) AS mock_3_plus_pct,
    SUM(reached_mock_5) AS mock_5_plus_candidates,
    ROUND(SUM(reached_mock_5) * 100.0 / COUNT(*), 1) AS mock_5_plus_pct
FROM student_milestones
GROUP BY exam_track
ORDER BY registered_candidates DESC;
```

**Line-by-Line Hinglish Explanation:**
1. `WITH student_milestones AS (...)`: Har student ke liye ek summary row banayi.
2. `LEFT JOIN mock_attempts`: **Bahut zaroori!** Agar `INNER JOIN` lagate toh woh `553` (`18.4%`) registered students jinhone 0 mocks diye, denominator se gayab ho jaate.
3. `MAX(CASE WHEN m.mock_number >= 3 THEN 1 ELSE 0 END)`: Agar kisi student ne Mock 1, 2, 3, 4 diya hai toh uske multiple rows honge. `MAX()` ensure karta hai ki student sirf **ek baar (`1`)** count ho agar woh Mock 3+ tak pahuncha hai.
4. Outer query mein `SUM(reached_mock_1) * 100.0 / COUNT(*)` se conversion percentage nikala.

**Key Result:**
- Overall Funnel: `3,000` Registered -> `2,447` (**81.6%**) Mock 1 -> `1,481` (**49.4%**) Mock 3+ -> `1,143` (**38.1%**) Mock 5+.
- Track-wise Mock 5+ retention: `Bihar STET - CS` (**40.0%**) > `BPSC TRE` (**37.2%**) > `Bihar STET - General` (**35.5%**).

---

### Query 2: Early Failure Churn (Mock 1 Score Band vs Dropout)
```sql
WITH mock1_outcomes AS (
    SELECT
        m1.student_id,
        m1.score_pct AS mock_1_score,
        CASE
            WHEN m1.score_pct < 40 THEN '<40%'
            WHEN m1.score_pct <= 65 THEN '40-65%'
            ELSE '>65%'
        END AS score_band,
        MAX(m_all.mock_number) AS max_mock_attempted
    FROM mock_attempts m1
    JOIN mock_attempts m_all
        ON m1.student_id = m_all.student_id
    WHERE m1.mock_number = 1
    GROUP BY m1.student_id, m1.score_pct
)
SELECT
    score_band,
    COUNT(*) AS mock_1_takers,
    SUM(CASE WHEN max_mock_attempted = 1 THEN 1 ELSE 0 END) AS single_test_dropouts,
    ROUND(SUM(CASE WHEN max_mock_attempted = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS dropout_rate_pct
FROM mock1_outcomes
GROUP BY score_band
ORDER BY CASE score_band WHEN '<40%' THEN 1 WHEN '40-65%' THEN 2 ELSE 3 END;
```

**Line-by-Line Hinglish Explanation:**
1. Self-join kiya (`m1` aur `m_all`): `m1` sirf Mock 1 ka score aur band laata hai (`WHERE m1.mock_number = 1`), jabki `m_all` us student ke saare mocks dekh kar `MAX(m_all.mock_number)` nikalta hai.
2. Agar kisi student ka `max_mock_attempted = 1` hai, matlab woh Mock 1 ke baad kabhi wapas nahi aaya (**Single-test dropout**).
3. `ORDER BY CASE score_band ...`: Alphabetical sorting (`<40%`, `>65%`, `40-65%`) ki jagah logical order (`<40% -> 40-65% -> >65%`) set kiya.

**Key Result:**
- `<40%` (`n = 574`): **69.9%** single-test dropout rate!
- `40-65%` (`n = 1,149`): **21.9%** dropout rate.
- `>65%` (`n = 724`): sirf **12.2%** dropout rate.

---

### Query 3: Revision Video Impact (`LAG()` Window Function)
```sql
WITH attempt_lags AS (
    SELECT
        attempt_id,
        student_id,
        mock_number,
        attempt_date,
        score_pct,
        LAG(score_pct) OVER (PARTITION BY student_id ORDER BY mock_number) AS prev_score_pct,
        LAG(attempt_date) OVER (PARTITION BY student_id ORDER BY mock_number) AS prev_attempt_date
    FROM mock_attempts
),
revision_between_mocks AS (
    SELECT
        a.attempt_id,
        a.student_id,
        a.mock_number,
        (a.score_pct - a.prev_score_pct) AS score_gain_pct,
        COALESCE(SUM(v.watch_minutes), 0) AS revision_minutes
    FROM attempt_lags a
    LEFT JOIN video_logs v
        ON a.student_id = v.student_id
        AND v.watch_date > a.prev_attempt_date
        AND v.watch_date <= a.attempt_date
    WHERE a.prev_score_pct IS NOT NULL
    GROUP BY a.attempt_id, a.student_id, a.mock_number, a.score_pct, a.prev_score_pct
)
SELECT
    CASE
        WHEN revision_minutes >= 30 THEN '30+ mins revision'
        ELSE 'Low/no revision (<30 mins)'
    END AS revision_cohort,
    COUNT(*) AS mock_transitions,
    ROUND(AVG(score_gain_pct), 2) AS avg_score_gain_pct,
    ROUND(AVG(revision_minutes), 1) AS avg_watch_minutes
FROM revision_between_mocks
GROUP BY revision_cohort
ORDER BY avg_score_gain_pct DESC;
```

**Line-by-Line Hinglish Explanation:**
1. **`attempt_lags` CTE:** `LAG(...) OVER (PARTITION BY student_id ORDER BY mock_number)` har mock attempt ki row par **pichle mock ka score aur pichle mock ki date** laata hai.
2. **`revision_between_mocks` CTE:**
   - `WHERE a.prev_score_pct IS NOT NULL`: Mock 1 ko exclude kiya kyunki usse pehle koi previous mock nahi tha.
   - `LEFT JOIN video_logs v ON ... AND v.watch_date > a.prev_attempt_date AND v.watch_date <= a.attempt_date`: Sirf woh videos sum kiye jo **pichle mock ke baad aur current mock se pehle** dekhe gaye!
   - `COALESCE(SUM(v.watch_minutes), 0)`: Jin students ne koi video nahi dekha unke liye `NULL` ki jagah `0` rakha.
3. **Final `SELECT`:** Transitions ko 2 cohorts mein baanta (`>= 30 mins` vs `< 30 mins`).

**Key Result:**
- `30+ mins revision` (`1,895` transitions): **+4.11 percentage point** avg score gain.
- `Low/no revision (<30 mins)` (`6,278` transitions): **-0.13 percentage point** avg change.
- **Net Lift:** `4.11 - (-0.13) =` **+4.24 percentage points**!

---

### Query 4: Syllabus Topic Weakness Matrix
```sql
SELECT
    topic,
    COUNT(*) AS total_attempts,
    ROUND(AVG(score_pct), 2) AS avg_score_pct,
    ROUND(AVG(accuracy_pct), 2) AS avg_accuracy_pct,
    ROUND(AVG(skip_rate_pct), 2) AS avg_skip_rate_pct
FROM mock_attempts
GROUP BY topic
ORDER BY avg_score_pct ASC;
```

**Key Result:**
| Topic | Avg Score (%) | Avg Accuracy (%) | Avg Skip Rate (%) |
| :--- | :---: | :---: | :---: |
| **Automata Theory (NFA/DFA)** | **47.95%** | 64.86% | **26.65%** |
| **Art of Teaching & Pedagogy** | **50.60%** | 65.80% | **23.64%** |
| Operating Systems | 65.67% | 75.19% | 12.95% |
| Data Structures & Trees | 66.25% | 74.13% | 10.93% |
| Computer Networks | 67.67% | 76.50% | 11.81% |
| DBMS & SQL | 71.39% | 77.98% | 8.71% |

---

## 5. Business Recommendations (Interview Punchline)

1. **Sub-40% Diagnostic Intervention:** Mock 1 mein `<40%` score karne wale candidates ko turant ek easy-to-medium confidence-booster recap module dikhana chahiye kyunki wahan **69.9%** dropout ho raha hai.
2. **Nudge 30-Min Revision Between Mocks:** Mock submit karte hi next mock ke liye relevant revision video playlist recommend karne se **+4.24 pp net score lift** mil sakti hai.
3. **Topic-Level Content Overhaul:** *Automata Theory (NFA/DFA)* aur *Art of Teaching & Pedagogy* ke liye visual micro-lectures aur solved examples add karne chahiye jahan skip rate **23–27%** tak pahunch raha hai.
