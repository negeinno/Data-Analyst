# 04. Data Visualization: Matplotlib, Seaborn & Power BI (Hinglish Guide)

Analysis tabhi impactful hota hai jab stakeholder (PM, Manager, Creator) usse 5 second mein samajh sake. Is guide mein cover hai: kaunsa chart kab banana chahiye, Matplotlib & Seaborn ka code jo dono projects mein use hua, aur cleaned CSVs ko Power BI Desktop mein connect karke KPIs + DAX kaise banate hain.

---

## 1. Chart Selection Rules (Kaunsa Chart Kab Use Karein?)

Interview mein aksar poochte hain: *"Tumne yahan Scatter Plot kyun banaya, Bar Chart kyun nahi?"* Iska clear logic yaad rakho:

| Chart Type | Kab Use Karein? | Project Example |
| :--- | :--- | :--- |
| **Bar / Column Chart** | Categories compare karne ke liye (discrete groups) | Mock 1 Score Bands (`<40%`, `40-65%`, `>65%`) vs Dropout Rate; Hook Tiers vs Subs/1K Views; Upload Window performance |
| **Horizontal Bar / Funnel Chart** | Stage-by-stage drop-off ya lambi category labels dikhane ke liye | EdTech Retention Funnel (`Registered -> Mock 1 -> Mock 3+ -> Mock 5+`) |
| **Line Chart** | Time-series trend dikhane ke liye (daily/monthly growth) | Monthly views ya subscriber trend over `publish_date` |
| **Scatter Plot** | Do numeric variables ke beech correlation ya 4 quadrants dikhane ke liye | Project 1: `Avg Score` vs `Skip Rate`; Project 2: `CTR %` vs `Avg Retention %` (4 Quadrants) |
| **Heatmap** | Matrix/grid mein values ki intensity color se dikhane ke liye | Correlation matrix (`hook_30s_retention_pct` vs `avg_retention_pct`, `r = 0.805`) |

---

## 2. Matplotlib & Seaborn Essentials

**Difference:**
- `matplotlib.pyplot` (`plt`): Base plotting library — figure size, titles, axis limits, reference lines (`axvline`, `axhline`), annotations, aur image save (`plt.savefig`) control karta hai.
- `seaborn` (`sns`): Matplotlib ke upar bana hai — sundar themes (`sns.set_theme`), grouped barplots (`sns.barplot`), aur hue-colored scatter plots (`sns.scatterplot`) bahut kam code mein bana deta hai.

### 2A. Grouped Bar Chart (`sns.barplot`) — Project 2 Upload Window Example

```python
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

sns.set_theme(style="whitegrid")

df = pd.DataFrame({
    "upload_window": ["Weekday Evening", "Weekday Evening", "Late Night", "Late Night"],
    "video_format": ["Long-Form", "Mid-Form", "Long-Form", "Mid-Form"],
    "avg_views": [1444.59, 1138.46, 981.42, 645.41]
})

fig, ax = plt.subplots(figsize=(8, 4.5))
sns.barplot(data=df, x="upload_window", y="avg_views", hue="video_format", ax=ax)

ax.set_title("Average Views by Upload Window & Format", fontweight="bold")
ax.set_xlabel("Upload Window")
ax.set_ylabel("Avg Views per Video")

# Bars ke upar exact numbers dikhana
for container in ax.containers:
    ax.bar_label(container, fmt="%.0f", padding=2)

plt.tight_layout()
# plt.savefig("visuals/upload_window.png", dpi=300, bbox_inches="tight")
plt.show()
```

**Expected Output:**
- Ek crisp grouped bar chart banega jisme `Weekday Evening` par Long-Form (`1445`) aur Mid-Form (`1138`) ke bars `Late Night` (`981`, `645`) se明显 oonche dikhenge, aur har bar ke top par number label hoga.

### 2B. Scatter Plot with Quadrant Reference Lines (`sns.scatterplot`, `axvline`, `axhline`)

Project 1 (Topic Weakness Matrix) aur Project 2 (Clickbait vs. Evergreen Matrix) dono mein humne **average threshold lines** draw ki thin taaki chart 4 quadrants mein divide ho jaye:
- `ax.axvline(x_mean, linestyle="--")`: Vertical dashed line (X-axis ka average).
- `ax.axhline(y_mean, linestyle="--")`: Horizontal dashed line (Y-axis ka average).

```python
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

topics = pd.DataFrame({
    "topic": ["Automata Theory", "Art of Teaching", "Operating Systems", "DBMS & SQL"],
    "avg_score": [47.95, 50.60, 65.67, 71.39],
    "avg_skip": [26.65, 23.64, 12.95, 8.71],
    "zone": ["High-Friction", "High-Friction", "Healthy", "Healthy"]
})

fig, ax = plt.subplots(figsize=(7.5, 4.8))
sns.scatterplot(
    data=topics,
    x="avg_score",
    y="avg_skip",
    hue="zone",
    palette={"High-Friction": "#c94c4c", "Healthy": "#2b5c8f"},
    s=120,
    ax=ax
)

# Dataset average lines se 4 quadrants banana
ax.axvline(topics["avg_score"].mean(), color="#555555", linestyle="--", linewidth=1.2)
ax.axhline(topics["avg_skip"].mean(), color="#555555", linestyle="--", linewidth=1.2)

ax.set_title("Syllabus Topic Weakness Matrix")
ax.set_xlabel("Average Score (%)")
ax.set_ylabel("Average Skip Rate (%)")
plt.tight_layout()
# plt.savefig("visuals/topic_matrix.png", dpi=300)
plt.show()
```

**Expected Output:**
- Top-left quadrant (**Low Score + High Skip**) mein red dots (`Automata Theory`, `Art of Teaching`) dikhenge, aur bottom-right quadrant (**High Score + Low Skip**) mein blue dots (`Operating Systems`, `DBMS & SQL`).

### 2C. High-Resolution Saving (`plt.savefig`)
Portfolio aur README ke liye hamesha `dpi=300` aur `bbox_inches="tight"` use karein taaki image blurry na ho aur legends cut na hon:
```python
plt.savefig("visuals/01_chart.png", dpi=300, bbox_inches="tight")
plt.close(fig)  # Memory free karne ke liye important
```

---

## 3. Power BI Desktop Workflow (Connecting Cleaned CSVs)

Resume mein **Power BI (KPI Modeling, Basic DAX)** listed hai. Agar interview mein poochein ki Project 1 ya Project 2 ke cleaned CSVs ko Power BI mein kaise load aur model karoge, toh yeh exact 5 steps explain karo:

### Step 1: Get Data & Transform Data (Power Query)
1. Power BI Desktop open karo -> **Home -> Get Data -> Text/CSV**.
2. Cleaned CSVs load karo (jaise `students_clean.csv`, `mock_attempts_clean.csv`, `video_logs_clean.csv`).
3. **Transform Data** (Power Query Editor) mein verify karo ki har column ka data type sahi hai (`signup_date` = `Date`, `score_pct` = `Decimal Number`, `student_id` = `Text`).

### Step 2: Data Modeling (Star Schema Relationships)
1. **Model View** mein jao.
2. `students_clean[student_id]` (One / `1`) ko drag karke `mock_attempts_clean[student_id]` (Many / `*`) aur `video_logs_clean[student_id]` (`*`) se connect karo.
3. Relationship direction **Single** rakho (`students` -> filters -> `mock_attempts`). Isko **Star Schema** kehte hain (`students` = Dimension table, `mock_attempts` & `video_logs` = Fact tables).

### Step 3: Essential DAX Measures (`SUM`, `DIVIDE`, `CALCULATE`)

Power BI mein column formula (Calculated Column) ki jagah **Measures** banana best practice hota hai kyunki Measures filter context (Slicers) ke hisaab se dynamically update hote hain.

1. **Total Registered Candidates:**
```dax
Total Students = COUNTROWS(students_clean)
```

2. **Average Mock Score:**
```dax
Avg Score % = AVERAGE(mock_attempts_clean[score_pct])
```

3. **Safe Division (`DIVIDE`):**
Normal `/` operator se zero division par `Infinity` ya error aata hai; `DIVIDE(numerator, denominator, 0)` safe fallback `0` deta hai.
```dax
Mock 1 Conversion % = 
DIVIDE(
    CALCULATE(
        DISTINCTCOUNT(mock_attempts_clean[student_id]),
        mock_attempts_clean[mock_number] = 1
    ),
    [Total Students],
    0
)
```

4. **Project 2 KPI Measure (`Subs per 1K Views`):**
```dax
Subs Per 1K Views = 
DIVIDE(
    SUM(youtube_studio_clean[subscribers_gained]),
    SUM(youtube_studio_clean[views]),
    0
) * 1000
```

5. **`CALCULATE()` (Sabse Important DAX Function):**
`CALCULATE(expression, filter)` existing filter context ko modify karta hai — bilkul SQL ke `WHERE` clause jaisa.
```dax
Strong Hook Videos = 
CALCULATE(
    COUNTROWS(youtube_studio_clean),
    youtube_studio_clean[hook_30s_retention_pct] >= 65
)
```

### Step 4: Dashboard Layout (KPI Cards + Slicers + Visuals)
- **Top Row (KPI Cards):** Total Students (`3,000`), Mock 1 Conversion (`81.6%`), Mock 5+ Retention (`38.1%`), Avg Score.
- **Left/Top Slicers:** `exam_track`, `city`, `device_type` (taaki user filter karke Patna ya BPSC TRE ka alag view dekh sake).
- **Center Visuals:** Funnel Chart (Stages), Clustered Bar Chart (Mock 1 Score Band Dropout), Scatter Chart (Topic Avg Score vs Skip Rate).

---

## Quick Revision Checklist
1. **`plt.tight_layout()`** overlapping axis labels fix karta hai.
2. **`DIVIDE(a, b, 0)`** Power BI DAX mein `/` se better hai kyunki zero-division handle karta hai.
3. **`CALCULATE()`** DAX mein filter context change karne ke liye use hota hai.
4. **Star Schema:** Dimension table (`1` side, e.g., `students`) Fact table (`*` side, e.g., `mock_attempts`) ko filter karti hai.
