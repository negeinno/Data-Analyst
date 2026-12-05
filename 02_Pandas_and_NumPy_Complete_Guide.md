# 02. Pandas & NumPy Complete Guide (Hinglish)

Dono resume projects mein saara data loading, cleaning, filtering, feature engineering, aur aggregation **Pandas** aur **NumPy** se kiya gaya hai. Is guide mein har ek method jo Project 1 (`clean_and_prepare.py`) aur Project 2 (`clean_yt_data.py`) mein use hua hai, line-by-line Hinglish mein samjhaya gaya hai.

---

## Setup & Imports

```python
import pandas as pd
import numpy as np
```

---

## 1. Reading & Saving CSV Files (`read_csv`, `to_csv`)

**Concept:**
Data Analyst workflow ka pehla step raw CSV ko `DataFrame` (table format) mein load karna hota hai, aur aakhri step cleaned `DataFrame` ko naye CSV mein save karna hota hai.

- `pd.read_csv(path)`: CSV file ko Pandas DataFrame mein load karta hai.
- `df.to_csv(path, index=False)`: DataFrame ko CSV mein save karta hai. `index=False` isliye lagate hain taaki Pandas ke default row numbers (`0, 1, 2...`) extra column ban kar CSV mein save na hon (warna MySQL `LOAD DATA INFILE` mein column mismatch error aa jayega).

```python
import pandas as pd

# Sample DataFrame banana (jaise CSV se load kiya ho)
df = pd.DataFrame({
    "student_id": ["S01", "S02", "S03"],
    "city": ["Patna", "Gaya", "Hajipur"],
    "score_pct": [72.5, 38.0, 66.0]
})

# Save karte waqt index=False zaroori hai
# df.to_csv("data/cleaned/students_clean.csv", index=False)
print(df)
```

**Expected Output:**
```text
  student_id     city  score_pct
0        S01    Patna       72.5
1        S02     Gaya       38.0
2        S03  Hajipur       66.0
```

---

## 2. Inspecting Data (`head()`, `info()`, `describe()`, `isnull().sum()`, `duplicated().sum()`)

Jab hum raw data load karte hain, toh sabse pehle data ki health check karte hain: kitni rows hain, data types sahi hain ya nahi, missing values kitni hain, aur duplicates toh nahi hain.

```python
df = pd.DataFrame({
    "student_id": ["S01", "S02", "S02", "S03", "S04"],
    "city": ["Patna", "Gaya", "Gaya", None, "Hajipur"],
    "watch_minutes": [25.0, 40.5, 40.5, None, 15.0]
})

print("1. Top 3 rows:")
print(df.head(3))

print("\n2. Missing values per column:")
print(df.isnull().sum())

print("\n3. Exact duplicate rows count:", df.duplicated().sum())
print("Duplicate student_id count:", df.duplicated(subset=["student_id"]).sum())

print("\n4. Summary statistics:")
print(df.describe())
```

**Expected Output:**
```text
1. Top 3 rows:
  student_id   city  watch_minutes
0        S01  Patna           25.0
1        S02   Gaya           40.5
2        S02   Gaya           40.5

2. Missing values per column:
student_id       0
city             1
watch_minutes    1

3. Exact duplicate rows count: 1
Duplicate student_id count: 1

4. Summary statistics:
       watch_minutes
count       3.000000
mean       26.833333
std        12.848476
min        15.000000
25%        20.000000
50%        25.000000
75%        32.750000
max        40.500000
```

**`df.info()` kya batata hai?**
- Total rows aur columns.
- Har column ka data type (`int64`, `float64`, `object` matlab string).
- Non-null count (jisse turant pata chalta hai kis column mein nulls hain).

---

## 3. Cleaning Data

### 3A. Duplicate Rows Hatana (`drop_duplicates`)
Project 1 mein `40` duplicate `student_id` aur `35` duplicate `attempt_id` rows thin. Project 2 mein `25` duplicate `video_id` rows thin. Agar duplicate data rahega toh total count aur average galat aayega.

- `subset=["student_id"]`: Sirf `student_id` column check karo — agar ID repeat hui toh duplicate maano.
- `keep="first"`: Pehli occurrence rakho, baaki hata do.
- `.copy()`: Memory warning (`SettingWithCopyWarning`) avoid karne ke liye hamesha clean slice ke baad `.copy()` lagana best practice hai.

```python
df = pd.DataFrame({
    "video_id": ["V1", "V2", "V2", "V3"],
    "views": [1000, 2500, 2500, 800]
})

df_clean = df.drop_duplicates(subset=["video_id"], keep="first").copy()
print("Before:", len(df), "| After:", len(df_clean))
print(df_clean)
```

**Expected Output:**
```text
Before: 4 | After: 3
  video_id  views
0       V1   1000
1       V2   2500
3       V3    800
```

### 3B. Missing Values Fill Karna (`fillna` & Median Imputation)
Project 1 mein `city` ke `64` missing values ko `"Unknown"` se fill kiya aur `video_logs` ke `226` missing `watch_minutes` ko **median (`24.6` mins)** se impute kiya.

**Important Interview Question:** Watch time mein Mean ki jagah Median kyun use kiya?
- Kyunki watch time skewed hota hai — kuch outliers (jaise kisi ne 300 min video chala kar chhod diya) mean ko upar khinch lete hain, jabki **median outliers se affect nahi hota** aur typical student behavior dikhata hai.

```python
video_logs = pd.DataFrame({
    "log_id": ["L1", "L2", "L3", "L4", "L5"],
    "watch_minutes": [20.0, 24.6, None, 28.0, 180.0]  # 180.0 ek outlier hai
})

median_mins = round(float(video_logs["watch_minutes"].median()), 1)
print("Median:", median_mins, "| Mean:", round(video_logs["watch_minutes"].mean(), 1))

video_logs["watch_minutes"] = video_logs["watch_minutes"].fillna(median_mins)
print(video_logs)
```

**Expected Output:**
```text
Median: 26.3 | Mean: 63.2
  log_id  watch_minutes
0     L1           20.0
1     L2           24.6
2     L3           26.3
3     L4           28.0
4     L5          180.0
```

### 3C. String Cleaning & Type Casting (`.str.strip()`, `.str.title()`, `.str.replace()`, `.astype(float)`)
Raw exports mein strings messy hoti hain:
- `"  patna "` aur `"PATNA"` SQL mein 2 alag cities ban jaati hain agar clean na karein.
- `"6.45%"` string hoti hai, uspe `AVG()` ya arithmetic operations nahi chal sakte jab tak `%` hata kar `float` na banayein.

```python
# City normalization (Project 1)
cities = pd.Series(["  patna ", "MUZAFFARPUR", None, "  "])
clean_cities = (
    cities.fillna("Unknown")
    .astype(str)
    .str.strip()
    .replace("", "Unknown")
    .str.title()
)
print("Clean Cities:\n", clean_cities.tolist())

# CTR string to float conversion (Project 2)
ctr_raw = pd.Series(["6.45%", " 8.10% ", "5.5%"])
ctr_pct = ctr_raw.astype(str).str.replace("%", "", regex=False).str.strip().astype(float).round(2)
print("Clean CTRs:", ctr_pct.tolist())
```

**Expected Output:**
```text
Clean Cities:
 ['Patna', 'Muzaffarpur', 'Unknown', 'Unknown']
Clean CTRs: [6.45, 8.1, 5.5]
```

---

## 4. Filtering Rows (`between()`, Boolean Indexing)

**Concept:**
Corrupt ya impossible rows ko hatane ke liye boolean masks use karte hain. Jaise:
- Exam score `0` se `100` ke beech hona chahiye (`between(0, 100)`).
- Duration / time taken positive (`> 0`) hona chahiye (jaise `df[df["time_taken_min"] > 0]` ya Project 1 mein `df["duration_minutes"] > 0` aur Project 2 mein `df["avg_view_duration_sec"] > 0`).

```python
attempts = pd.DataFrame({
    "attempt_id": ["A1", "A2", "A3", "A4"],
    "score_pct": [65.0, -10.0, 105.0, 48.5],
    "time_taken_min": [45, 30, 50, -5]
})

# Method 1: between() + boolean indexing
valid_df = attempts[
    attempts["score_pct"].between(0, 100) & (attempts["time_taken_min"] > 0)
].copy()

print("Clean Attempts:")
print(valid_df)
```

**Expected Output:**
```text
Clean Attempts:
  attempt_id  score_pct  time_taken_min
0         A1       65.0              45
```

**OR (`|`) aur NOT (`~`) operator:**
Project 1 mein humne pehle invalid mask banaya, count print kiya, phir `~` (NOT) se unhe drop kiya:
```python
invalid_mask = (attempts["score_pct"] < 0) | (attempts["score_pct"] > 100) | (attempts["time_taken_min"] <= 0)
print("Invalid rows count:", int(invalid_mask.sum()))
clean_df = attempts[~invalid_mask].copy()
```

**Expected Output:**
```text
Invalid rows count: 3
```

---

## 5. Feature Engineering (`np.where()`, Derived KPIs)

**Concept:**
Raw columns se naye meaningful business metrics (KPIs) banana feature engineering kehlata hai.

### 5A. `np.where(condition, value_if_true, value_if_false)`
NumPy ka `np.where()` Excel ke `IF()` formula jaisa kaam karta hai — vectorized aur bahut fast hota hai.

```python
df = pd.DataFrame({
    "student_id": ["S01", "S02", "S03"],
    "mock_1_score": [34.0, 55.0, 72.0],
    "revision_mins": [45.0, 10.0, 35.0]
})

df["risk_flag"] = np.where(df["mock_1_score"] < 40, "High Risk", "Normal")
df["revision_cohort"] = np.where(df["revision_mins"] >= 30, "30+ mins", "<30 mins")
print(df)
```

**Expected Output:**
```text
  student_id  mock_1_score  revision_mins  risk_flag revision_cohort
0        S01          34.0           45.0  High Risk        30+ mins
1        S02          55.0           10.0     Normal         <30 mins
2        S03          72.0           35.0     Normal        30+ mins
```

### 5B. Project 1 & Project 2 ke Engineered KPIs

**Project 1 (EdTech):**
- `accuracy_pct`: Sirf attempted questions (`correct + wrong`) mein se kitne sahi hue (skipped questions exclude karke).
- `skip_rate_pct`: Total questions mein se kitne percent questions student ne chhod diye.

```python
mock = pd.DataFrame({
    "total_questions": [100, 100],
    "correct_answers": [54, 0],
    "wrong_answers": [18, 0],
    "skipped_questions": [28, 100]
})

attempted_q = mock["correct_answers"] + mock["wrong_answers"]
# replace(0, pd.NA) zero division se bachata hai
mock["accuracy_pct"] = ((mock["correct_answers"] / attempted_q.replace(0, pd.NA)) * 100.0).fillna(0.0).round(2)
mock["skip_rate_pct"] = ((mock["skipped_questions"] / mock["total_questions"]) * 100.0).round(2)

print(mock[["correct_answers", "wrong_answers", "skipped_questions", "accuracy_pct", "skip_rate_pct"]])
```

**Expected Output:**
```text
   correct_answers  wrong_answers  skipped_questions  accuracy_pct  skip_rate_pct
0               54             18                 28          75.0           28.0
1                0              0                100           0.0          100.0
```

**Project 2 (YouTube):**
- `avg_retention_pct`: Video kitne percent average dekha gaya = `(avg_view_duration_sec / duration_sec) * 100`
- `subs_per_1k_views`: Har 1,000 views par kitne subscribers aaye = `(subscribers_gained / views) * 1000` (Views alag-alag hone ki wajah se normalization ke liye zaroori KPI!)

```python
yt = pd.DataFrame({
    "video_id": ["V101", "V102"],
    "duration_sec": [600, 45],
    "avg_view_duration_sec": [270, 31.5],
    "views": [1500, 4000],
    "subscribers_gained": [18, 16]
})

yt["avg_retention_pct"] = ((yt["avg_view_duration_sec"] / yt["duration_sec"]) * 100.0).round(2)
yt["subs_per_1k_views"] = ((yt["subscribers_gained"] / yt["views"]) * 1000.0).round(2)

print(yt[["video_id", "avg_retention_pct", "subs_per_1k_views"]])
```

**Expected Output:**
```text
  video_id  avg_retention_pct  subs_per_1k_views
0     V101               45.0               12.0
1     V102               70.0                4.0
```

---

## 6. Grouping, Aggregation & Merging (`groupby()`, `agg()`, `merge()`)

### 6A. `groupby()` & `agg()`
SQL ke `GROUP BY` ka Pandas version hai `groupby()`. Multiple summary metrics ek saath nikalne ke liye `.agg()` use karte hain.

```python
df = pd.DataFrame({
    "topic": ["Automata Theory", "Automata Theory", "DBMS & SQL", "DBMS & SQL"],
    "attempt_id": ["A1", "A2", "A3", "A4"],
    "score_pct": [45.0, 50.0, 70.0, 74.0],
    "skip_rate_pct": [28.0, 25.0, 8.0, 9.0]
})

topic_summary = (
    df.groupby("topic", as_index=False)
    .agg(
        total_attempts=("attempt_id", "count"),
        avg_score=("score_pct", "mean"),
        avg_skip=("skip_rate_pct", "mean")
    )
    .sort_values("avg_score")
)
print(topic_summary)
```

**Expected Output:**
```text
             topic  total_attempts  avg_score  avg_skip
0  Automata Theory               2       47.5      26.5
1       DBMS & SQL               2       72.0       8.5
```

### 6B. `pd.merge()` (Pandas ka JOIN)
Jab 2 tables ko common column (`student_id`) par jodna ho, toh `pd.merge()` use hota hai — bilkul SQL `JOIN` ki tarah.

```python
students = pd.DataFrame({
    "student_id": ["S01", "S02", "S03"],
    "exam_track": ["Bihar STET - CS", "BPSC TRE", "Bihar STET - CS"]
})

attempts = pd.DataFrame({
    "attempt_id": ["A1", "A2"],
    "student_id": ["S01", "S01"],
    "score_pct": [62.0, 70.0]
})

# how="left" taaki S02 aur S03 (jinone 0 mocks diye) drop na hon
merged = pd.merge(students, attempts, on="student_id", how="left")
print(merged)
```

**Expected Output:**
```text
  student_id       exam_track attempt_id  score_pct
0        S01  Bihar STET - CS         A1       62.0
1        S01  Bihar STET - CS         A2       70.0
2        S02         BPSC TRE        NaN        NaN
3        S03  Bihar STET - CS        NaN        NaN
```

---

## Quick Revision Cheat Sheet

| Task | Pandas / NumPy Code |
| :--- | :--- |
| Load CSV | `pd.read_csv("file.csv")` |
| Save CSV without index | `df.to_csv("clean.csv", index=False)` |
| Check missing / duplicates | `df.isnull().sum()`, `df.duplicated(subset=["id"]).sum()` |
| Drop duplicates | `df.drop_duplicates(subset=["id"], keep="first")` |
| Median imputation | `df["col"].fillna(df["col"].median())` |
| Clean strings | `df["col"].str.strip().str.title()` |
| Strip `%` and convert to float | `df["col"].str.replace("%", "", regex=False).astype(float)` |
| Range filter | `df[df["score"].between(0, 100)]` |
| Conditional column | `np.where(cond, "Yes", "No")` |
| Group & aggregate | `df.groupby("col", as_index=False).agg(new_col=("target", "mean"))` |
| Left Join tables | `pd.merge(df1, df2, on="key", how="left")` |
