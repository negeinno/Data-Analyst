# 07. Project 2 End-to-End Walkthrough: YouTube CTR, Retention & Upload Strategy Analysis (Hinglish)

Yeh guide mere second resume project (**YouTube Channel CTR, Retention & Upload Strategy Analysis**) ka complete Hinglish breakdown hai — `1,225` raw logs ki cleaning se lekar 4-quadrant matrix, 30-second hook correlation (`r = 0.805`), aur `RANK()` upload window SQL query tak.

Repo Link: https://github.com/negeinno/youtube-content-retention-analysis

---

## 1. Business Problem & Motivation

YouTube par aksar creators sirf **Views** ya **CTR (Click-Through Rate)** dekh kar khush ho jaate hain. Lekin asli channel growth tab hoti hai jab log video par click karne ke baad usse **end tak dekhein (Retention)** aur **Subscribe** karein.

Is project mein humne YouTube Studio logs ko analyze karke 4 questions solve kiye:
1. Kya high CTR wale *Clickbait* videos sach mein channel ko subscribers dete hain, ya *Evergreen* high-retention videos zyada convert karte hain?
2. Video ke pehle **30 seconds (Hook)** ka full-video retention aur subscriber conversion par kitna asar padta hai?
3. Har video format (*Long-Form*, *Mid-Form*, *Shorts*) ke liye kaunsa **Upload Window** sabse best perform karta hai?
4. Kaunsi content category sabse zyada watch time aur subscribers per 1K views generate karti hai?

---

## 2. Dataset Schema & Cleaning Pipeline (`1,225 -> 1,170` Clean Records)

Raw CSV (`data/raw/youtube_studio_raw.csv`) mein **1,225 rows** aur 13 columns the (`video_id`, `publish_date`, `category`, `video_format`, `upload_window`, `duration_sec`, `impressions`, `ctr_raw`, `views`, `hook_30s_retention_pct`, `avg_view_duration_sec`, `watch_time_hours`, `subscribers_gained`).

`scripts/clean_yt_data.py` mein 4 cleaning & feature engineering steps lagaye gaye:

### Step 2A: Deduplication (`-25 rows`)
```python
df = df.drop_duplicates(subset=["video_id"], keep="first").copy()
```
Overlapping YouTube Studio export pulls ki wajah se `25` duplicate `video_id` rows thin — unhe hataya (`1,225 -> 1,200`).

### Step 2B: Category Normalization (`36` Missing Values)
```python
df["category"] = df["category"].fillna("Uncategorized").astype(str).str.strip().str.title()
```
`36` missing categories (`~3%`) ko `"Uncategorized"` se fill kiya aur casing/whitespace bugs fix kiye (jaise `"exam & career updates "` -> `"Exam & Career Updates"`).

### Step 2C: CTR Parsing & Anomaly Filtering (`-30 rows`)
Raw export mein CTR `"6.45%"` string format mein tha, aur kuch rows mein corrupt values thin (`ctr_pct > 100`, `ctr_pct <= 0`, ya `avg_view_duration_sec <= 0`):
```python
df["ctr_pct"] = (
    df["ctr_raw"]
    .astype(str)
    .str.replace("%", "", regex=False)
    .str.strip()
    .astype(float)
    .round(2)
)

valid_mask = (df["ctr_pct"] > 0) & (df["ctr_pct"] <= 100) & (df["avg_view_duration_sec"] > 0)
df = df.loc[valid_mask].drop(columns=["ctr_raw"]).copy()
```
Isse `30` invalid rows drop huin aur final clean dataset bana **`1,170` videos** ka!

### Step 2D: KPI Feature Engineering
```python
df["avg_retention_pct"] = ((df["avg_view_duration_sec"] / df["duration_sec"]) * 100.0).round(2)
df["subs_per_1k_views"] = ((df["subscribers_gained"] / df["views"]) * 1000.0).round(2)
df["views_per_1k_impressions"] = (df["ctr_pct"] * 10.0).round(2)
```
**`subs_per_1k_views` kyun engineer kiya?**
Kyunki ek video par `500` views hain aur dusre par `5,000` views — raw `subscribers_gained` compare karna unfair hoga. `subs_per_1k_views` views ke scale ko normalize karta hai!

**Clean Dataset Totals (`1,170` videos):**
- Total Views: **2,181,468** | Total Watch Hours: **59,285.42** | Total Subscribers: **13,949**
- Overall Averages: **7.55% CTR**, **61.26% 30s Hook**, **47.52% Retention**, **8.00 Subs / 1K Views**

---

## 3. All 4 MySQL Queries Explained Line-by-Line (`yt_analysis.sql`)

### Query 1: Clickbait vs. Evergreen 4-Quadrant Matrix (`845` Non-Shorts Videos)
Shorts (`<60 sec`) ka CTR aur retention behavior Long/Mid-Form se bilkul alag hota hai, isliye matrix sirf **845 Long-Form & Mid-Form videos** par banaya gaya (benchmarks: **6.74% avg CTR**, **40.06% avg retention**):

```sql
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
        y.views,
        y.watch_time_hours,
        y.subs_per_1k_views,
        CASE
            WHEN y.ctr_pct >= b.avg_ctr AND y.avg_retention_pct >= b.avg_ret
                THEN 'Viral Winners (High CTR + High Retention)'
            WHEN y.ctr_pct >= b.avg_ctr AND y.avg_retention_pct < b.avg_ret
                THEN 'Clickbait Trap (High CTR + Low Retention)'
            WHEN y.ctr_pct < b.avg_ctr AND y.avg_retention_pct >= b.avg_ret
                THEN 'Hidden Gems (Low CTR + High Retention)'
            ELSE 'Underperformers (Low CTR + Low Retention)'
        END AS performance_quadrant
    FROM youtube_studio_clean y
    CROSS JOIN non_shorts_benchmarks b
    WHERE y.video_format <> 'Shorts (<60 sec)'
)
SELECT
    performance_quadrant,
    COUNT(*) AS video_count,
    ROUND(AVG(views), 2) AS avg_views,
    ROUND(AVG(watch_time_hours), 2) AS avg_watch_hours,
    ROUND(AVG(subs_per_1k_views), 2) AS avg_subs_per_1k_views
FROM classified_videos
GROUP BY performance_quadrant
ORDER BY avg_watch_hours DESC;
```

**Line-by-Line Hinglish Explanation:**
1. `non_shorts_benchmarks`: Non-Shorts ka overall `avg_ctr` (`6.74%`) aur `avg_ret` (`40.06%`) calculate karta hai.
2. `CROSS JOIN non_shorts_benchmarks b`: Kyunki `b` mein sirf 1 row hai, `CROSS JOIN` har video ke saath woh benchmark columns attach kar deta hai taaki `CASE WHEN` comparison ho sake.
3. `CASE WHEN`: 4 quadrants banata hai (*Viral Winners*, *Clickbait Trap*, *Hidden Gems*, *Underperformers*).

**Key Results:**
| Quadrant | Videos | Avg Views | Avg Watch Hours | Avg Subs / 1K Views |
| :--- | :---: | :---: | :---: | :---: |
| **Viral Winners** | 233 | 1,297.94 | **76.23** | 11.43 |
| **Clickbait Trap** | 209 | **1,332.81** | 60.22 | **7.35** |
| **Hidden Gems** | 185 | 863.28 | 54.58 | **12.15** |
| **Underperformers** | 218 | 924.60 | 43.63 | 7.69 |

**Insight:** *Clickbait Trap* videos par views sabse zyada (`1,332.81`) aate hain, lekin woh *Viral Winners* ke muqable **35.7% kam subscribers/1K views** (`7.35` vs `11.43`) convert karte hain! Wahin *Hidden Gems* (`185` videos) **12.15 subs/1K views** par peak karte hain — matlab bas inka thumbnail aur title improve karne se instant growth milegi!

---

### Query 2: First-30-Second Hook Impact
Correlation analysis mein `hook_30s_retention_pct` aur `avg_retention_pct` ke beech **r = 0.805** strong positive correlation mila (aur non-Shorts par subscriber conversion ke saath **r = 0.827**).

```sql
WITH hook_tiers AS (
    SELECT
        video_id,
        avg_retention_pct,
        watch_time_hours,
        subs_per_1k_views,
        CASE
            WHEN hook_30s_retention_pct >= 65 THEN 'Strong Hook (>=65%)'
            WHEN hook_30s_retention_pct >= 45 THEN 'Moderate Hook (45-64%)'
            ELSE 'Weak Hook (<45%)'
        END AS hook_tier
    FROM youtube_studio_clean
)
SELECT
    hook_tier,
    COUNT(*) AS video_count,
    ROUND(AVG(avg_retention_pct), 2) AS avg_retention_pct,
    ROUND(AVG(watch_time_hours), 2) AS avg_watch_hours,
    ROUND(AVG(subs_per_1k_views), 2) AS avg_subs_per_1k_views
FROM hook_tiers
GROUP BY hook_tier
ORDER BY avg_subs_per_1k_views DESC;
```

**Key Results:**
- **Strong Hook (`>=65%`, n = 485):** **59.92%** avg retention | **53.18** watch hrs | **9.81** subs / 1K views
- **Moderate Hook (`45-64%`, n = 508):** **42.17%** avg retention | **49.71** watch hrs | **7.07** subs / 1K views
- **Weak Hook (`<45%`, n = 177):** **28.93%** avg retention | **46.56** watch hrs | **5.73** subs / 1K views
- **Conversion Lift:** Strong hooks weak hooks ke muqable **71.2% zyada subscribers** convert karte hain (`9.81` vs `5.73`)!

---

### Query 3: Upload Window Ranking per Format (`RANK()` Window Function)
```sql
WITH window_format_stats AS (
    SELECT
        video_format,
        upload_window,
        COUNT(*) AS uploads,
        ROUND(AVG(ctr_pct), 2) AS avg_ctr_pct,
        ROUND(AVG(views), 2) AS avg_views,
        ROUND(AVG(subs_per_1k_views), 2) AS avg_subs_per_1k_views
    FROM youtube_studio_clean
    GROUP BY video_format, upload_window
)
SELECT
    video_format,
    upload_window,
    uploads,
    avg_ctr_pct,
    avg_views,
    avg_subs_per_1k_views,
    RANK() OVER (PARTITION BY video_format ORDER BY avg_views DESC) AS views_rank_in_format
FROM window_format_stats
ORDER BY video_format, views_rank_in_format;
```

**Line-by-Line Hinglish Explanation:**
1. `window_format_stats` CTE: Pehle har `(video_format, upload_window)` combination ka average CTR, views, aur subs/1K calculate kiya.
2. `RANK() OVER (PARTITION BY video_format ORDER BY avg_views DESC)`: Har format (*Long-Form*, *Mid-Form*, *Shorts*) ke andar 4 upload windows ko `avg_views` ke basis par `1` se `4` tak rank kiya!

**Key Results:**
- Har format mein **Weekday Evening (6–9 PM)** aur **Weekend Morning (9–12 PM)** consistently **#1 aur #2** rank karte hain.
- *Long-Form:* Weekday Evening (`7.50%` CTR, `1,444.59` views) vs Late Night (`5.11%` CTR, `981.42` views).
- *Mid-Form:* Weekday Evening (`7.89%` CTR, `1,138.46` views) vs Late Night (`5.16%` CTR, `645.41` views).
- *Shorts:* Weekend Morning (`4,288.82` avg views, `10.57%` CTR) aur Weekday Evening (`3,904.35` views, `10.70%` CTR).

---

### Query 4: Category Efficiency Ranking
```sql
SELECT
    category,
    COUNT(*) AS total_videos,
    ROUND(SUM(watch_time_hours), 2) AS total_watch_hours,
    ROUND(AVG(avg_retention_pct), 2) AS avg_retention_pct,
    ROUND(AVG(subs_per_1k_views), 2) AS avg_subs_per_1k_views
FROM youtube_studio_clean
GROUP BY category
ORDER BY total_watch_hours DESC;
```

**Key Results:**
- **Tech & Coding Tutorials** #1 hai: **17,031.80 watch hours** aur **10.83 subs / 1K views** (**43.21%** retention).
- Uske baad **Exam & Career Updates** (**16,896.73 hours**, **8.43 subs/1K**) aur **Psychology & Mindset** (**15,883.73 hours**, **8.46 subs/1K**).

---

## 4. Business Recommendations (Interview Punchline)

1. **Refresh Hidden Gems First:** `185` *Hidden Gems* videos ka retention already high hai aur conversion **12.15 subs/1K views** hai — inke thumbnails/titles A/B test karna sabse high-ROI action hai.
2. **Optimize First 30 Seconds:** Intro mein fluff hata kar direct value hook lagane se retention (`r = 0.805`) aur subscriber conversion (`+71.2%`) dono jump karte hain.
3. **Upload Schedule & Format Funnel:** Long-Form (`10.41 subs/1K`) aur Mid-Form videos **Weekday Evening (6–9 PM)** par schedule karo, aur Shorts (`3,812.99` avg views, `3.82 subs/1K`) ko sirf top-of-funnel reach ke liye **Weekend Morning (9–12 PM)** par use karo.
