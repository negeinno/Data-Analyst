# Data Analyst Study Material & Interview Prep (Hinglish Notes)

Yeh repository meri personal Data Analyst preparation aur interview revision guide hai. Isme Python, Pandas, NumPy, SQL (MySQL), Data Visualization (Matplotlib, Seaborn, Power BI), aur Excel ke saare core concepts beginner-friendly **Hinglish** mein cover kiye gaye hain — bilkul zero se lekar interview-ready level tak.

Har topic ko mere **2 end-to-end portfolio projects** ke real code, schemas, aur metrics ke saath connect kiya gaya hai taaki interview mein theory ke saath practical implementation bhi confidently explain kiya ja sake.

---

## Live Portfolio Projects Covered

1. **Project 1 — EdTech Competitive Exam Candidate Drop-Off & Retention Analysis**
   - Repo: https://github.com/negeinno/EdTech-Competitive-Exam-Candidate-Drop-off-Analysis
   - Stack: `Python (Pandas, NumPy)`, `MySQL (CTEs, LAG(), Conditional Aggregation)`, `Matplotlib`, `Seaborn`
   - Focus: `3,040` raw candidate records aur `15,900+` mock-test/video logs ko clean karke multi-stage retention funnel, early churn triggers, aur syllabus topic weakness nikalna.

2. **Project 2 — YouTube Channel CTR, Retention & Upload Strategy Analysis**
   - Repo: https://github.com/negeinno/youtube-content-retention-analysis
   - Stack: `Python (Pandas)`, `MySQL (CTEs, CASE WHEN, RANK())`, `Matplotlib`, `Seaborn`
   - Focus: `1,225` raw YouTube Studio logs ko `1,170` clean rows mein convert karke *Clickbait vs. Evergreen* 4-quadrant matrix, 30-second hook correlation (`r = 0.805`), aur best upload windows identify karna.

---

## Complete Study Index

| # | Study Guide / Script | Topics Covered |
| :--- | :--- | :--- |
| 01 | [01_Python_Basics_for_Data_Analysis.md](01_Python_Basics_for_Data_Analysis.md) | Variables, Data Types, Lists, Dictionaries, `for` Loops, `if-elif-else`, Functions (`def`), `lambda` with data-cleaning examples |
| 02 | [02_Pandas_and_NumPy_Complete_Guide.md](02_Pandas_and_NumPy_Complete_Guide.md) | `read_csv`, `to_csv`, `info()`, `describe()`, `drop_duplicates`, `fillna` (median imputation), `.str` methods, boolean filtering, `np.where`, `groupby`, `agg`, `merge` |
| 03 | [03_SQL_and_MySQL_Zero_to_Advanced.md](03_SQL_and_MySQL_Zero_to_Advanced.md) | `CREATE DATABASE/TABLE`, `SELECT/WHERE/GROUP BY/HAVING`, `INNER` vs `LEFT JOIN`, `SUM(CASE WHEN ...)`, CTEs (`WITH`), Window Functions (`LAG`, `LEAD`, `RANK`, `DENSE_RANK`, `ROW_NUMBER`) |
| 04 | [04_Data_Visualization_Matplotlib_Seaborn_PowerBI.md](04_Data_Visualization_Matplotlib_Seaborn_PowerBI.md) | Chart selection rules, Matplotlib & Seaborn (`subplots`, `barplot`, `scatterplot`, `axvline/axhline`, `savefig`), Power BI CSV import, KPI Cards, Slicers, Basic DAX |
| 05 | [05_Excel_for_Data_Analysts.md](05_Excel_for_Data_Analysts.md) | `XLOOKUP`, `VLOOKUP`, `INDEX-MATCH`, `SUMIFS`, `COUNTIFS`, `IFERROR`, Pivot Tables, Conditional Formatting, Remove Duplicates |
| 06 | [06_Project1_EdTech_DropOff_EndToEnd_Walkthrough.md](06_Project1_EdTech_DropOff_EndToEnd_Walkthrough.md) | Project 1 complete walkthrough: schema, Python cleaning rules, engineered metrics (`accuracy_pct`, `skip_rate_pct`), all 4 MySQL queries line-by-line |
| 07 | [07_Project2_YouTube_Retention_EndToEnd_Walkthrough.md](07_Project2_YouTube_Retention_EndToEnd_Walkthrough.md) | Project 2 complete walkthrough: `1,225 -> 1,170` cleaning, 4-quadrant matrix across `845` non-Shorts, 30s hook impact, `RANK()` upload timing query |
| 08 | [08_Interview_Questions_and_Answers_Hinglish.md](08_Interview_Questions_and_Answers_Hinglish.md) | 25+ fresher Data Analyst interview Q&A (Hinglish logic + crisp English interview-ready answers) |
| P1 | [practice_scripts/python_pandas_practice.py](practice_scripts/python_pandas_practice.py) | Self-contained runnable Python + Pandas practice script (cleaning, filtering, feature engineering, groupby, merge) |
| P2 | [practice_scripts/mysql_queries_practice.sql](practice_scripts/mysql_queries_practice.sql) | Runnable MySQL 8.0+ practice script with sample tables, CTEs, `CASE WHEN`, `LAG()`, and `RANK()` |

---

## Study Roadmap (7-Day Interview Revision Plan)

Agar interview 1 week mein hai, toh is order mein revise karein:

1. **Day 1 — Python & Pandas Core (`01` + `02`)**
   - Variables, loops, dictionaries, lambda basics samjho.
   - `drop_duplicates`, `fillna`, `.str` cleaning, boolean filtering, aur `groupby().agg()` ko `practice_scripts/python_pandas_practice.py` run karke test karo.
2. **Day 2 — SQL Foundation to Window Functions (`03`)**
   - Execution order (`FROM -> JOIN -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY -> LIMIT`) yaad rakho.
   - `LEFT JOIN` vs `INNER JOIN`, `CASE WHEN` conditional aggregation, CTEs, aur `LAG()` / `RANK()` ke dry runs practice karo.
3. **Day 3 — Visualization & Excel (`04` + `05`)**
   - Kaunsa chart kab use hota hai (Bar vs Line vs Scatter vs Funnel) aur Power BI ke basic DAX (`SUM`, `DIVIDE`, `CALCULATE`) revise karo.
   - Excel mein `XLOOKUP`, `INDEX-MATCH`, `SUMIFS`, `COUNTIFS`, aur Pivot Tables ke syntax pakke karo.
4. **Day 4 — Project 1 Deep Dive (`06`)**
   - `3,040 -> 3,000` students, `81.6% -> 49.4% -> 38.1%` funnel, `69.9%` vs `12.2%` dropout, `+4.11 pp` (`+4.24 pp` net lift) aur *Automata Theory* / *Art of Teaching* numbers bilkul clear rakho.
5. **Day 5 — Project 2 Deep Dive (`07`)**
   - `1,225 -> 1,170` cleaning, `845` non-Shorts 4-quadrant numbers (*Clickbait Trap* `7.35` vs *Viral Winners* `11.43` vs *Hidden Gems* `12.15`), `r = 0.805` hook correlation, aur `RANK()` upload timing explain karna seekho.
6. **Day 6 & 7 — Mock Interview & Practice Scripts (`08` + `practice_scripts/`)**
   - `08_Interview_Questions_and_Answers_Hinglish.md` ke saare 25+ questions loud bol kar practice karo.
   - `practice_scripts/mysql_queries_practice.sql` ko MySQL Workbench ya CLI mein run karke output verify karo.

---

## How to Run Practice Scripts Locally

```bash
# Clone this repository
git clone https://github.com/negeinno/Data-Analyst.git
cd Data-Analyst

# Run Python & Pandas practice script
python practice_scripts/python_pandas_practice.py

# Run MySQL practice script (MySQL 8.0+)
mysql -u root -p < practice_scripts/mysql_queries_practice.sql
```
