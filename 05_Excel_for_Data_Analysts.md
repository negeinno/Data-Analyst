# 05. Excel for Data Analysts (Hinglish Guide)

Indian fresher Data Analyst interviews (especially startups, mid-size analytics firms, aur operations roles) mein Excel ke formulas aur Pivot Tables par practical questions zaroor pooche jaate hain. Is guide mein har zaroori Excel skill table examples ke saath samjhayi gayi hai.

---

## Sample Sheet Data (Reference for Formulas)

Maan lo Excel sheet `MockData` mein yeh columns (`A` se `E`) hain:

| Row | A (`student_id`) | B (`city`) | C (`exam_track`) | D (`topic`) | E (`score_pct`) |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **1** | **student_id** | **city** | **exam_track** | **topic** | **score_pct** |
| **2** | S01 | Patna | Bihar STET - CS | Automata Theory | 45.0 |
| **3** | S02 | Gaya | BPSC TRE | DBMS & SQL | 72.5 |
| **4** | S03 | Patna | Bihar STET - CS | DBMS & SQL | 68.0 |
| **5** | S04 | Hajipur | BPSC TRE | Operating Systems | 58.0 |

Aur ek second table `LookupSheet` mein columns `A` aur `B` hain (`A1:B4`):
- `A2`: `S01`, `B2`: `Mobile`
- `A3`: `S02`, `B3`: `Laptop`
- `A4`: `S03`, `B4`: `Mobile`

---

## 1. Lookup Functions (`VLOOKUP`, `XLOOKUP`, `INDEX-MATCH`)

### 1A. `VLOOKUP` (Classic Vertical Lookup)
**Concept:** Left-most column mein value search karke right side ke kisi column se value laata hai.
**Limitation:** Sirf left-to-right search karta hai, aur column number (`col_index_num`) hardcode hota hai (agar beech mein naya column insert hua toh formula toot sakta hai).

**Syntax:** `=VLOOKUP(lookup_value, table_array, col_index_num, [range_lookup])`
- `0` ya `FALSE`: Exact match (Data Analysts 99% cases mein `0` / `FALSE` use karte hain).

```excel
=VLOOKUP(A2, LookupSheet!$A$2:$B$4, 2, FALSE)
```
**Expected Output (for `A2 = S01`):** `Mobile`

### 1B. `XLOOKUP` (Modern Replacement — Recommended!)
**Concept:** Excel 365 / 2021 ka modern formula jo `VLOOKUP` ki saari limitations khatam karta hai:
- Left ya Right kisi bhi direction mein search kar sakta hai.
- Column insert karne se nahi toot-ta kyunki alag `lookup_array` aur `return_array` leta hai.
- Built-in `[if_not_found]` parameter hota hai (`IFERROR` alag se nahi lagana padta).

**Syntax:** `=XLOOKUP(lookup_value, lookup_array, return_array, [if_not_found])`

```excel
=XLOOKUP(A5, LookupSheet!$A$2:$A$4, LookupSheet!$B$2:$B$4, "Not Found")
```
**Expected Output (for `A5 = S04`):** `Not Found`

### 1C. `INDEX-MATCH` (Classic Pro Alternative)
**Concept:** Purane Excel versions mein jab right-to-left lookup karna ho ya `VLOOKUP` fail ho, tab `INDEX` + `MATCH` combine karte hain:
- `MATCH`: Batata hai ki value kis **row number** par hai.
- `INDEX`: Us row number se target column ki value nikal kar deta hai.

```excel
=INDEX(LookupSheet!$B$2:$B$4, MATCH(A2, LookupSheet!$A$2:$A$4, 0))
```
**Expected Output (for `A2 = S01`):** `Mobile`

---

## 2. Conditional Aggregations (`SUMIFS`, `COUNTIFS`)

Interview mein aksar poochte hain: *"Patna ke Bihar STET - CS students ka count aur total score kaise nikaloge bina Pivot Table banaye?"*

### 2A. `COUNTIFS` (Multiple Conditions par Count)
**Syntax:** `=COUNTIFS(criteria_range1, criteria1, criteria_range2, criteria2, ...)`

```excel
=COUNTIFS(B2:B5, "Patna", C2:C5, "Bihar STET - CS")
```
**Expected Output:** `2` (Row 2 aur Row 4 dono match karte hain).

### 2B. `SUMIFS` (Multiple Conditions par Sum)
**Note:** `SUMIFS` mein `sum_range` **sabse pehle** aata hai (unlike `SUMIF` jahan `sum_range` end mein hota hai).
**Syntax:** `=SUMIFS(sum_range, criteria_range1, criteria1, ...)`

```excel
=SUMIFS(E2:E5, B2:B5, "Patna", D2:D5, "DBMS & SQL")
```
**Expected Output:** `68.0` (Sirf Row 4 match karta hai).

**Bonus (`AVERAGEIFS`):**
```excel
=AVERAGEIFS(E2:E5, C2:C5, "Bihar STET - CS")
```
**Expected Output:** `56.5` (`(45.0 + 68.0) / 2`).

---

## 3. Error Handling (`IFERROR`)

**Concept:**
Jab `VLOOKUP` ko match nahi milta (`#N/A`) ya division mein denominator `0` ho (`#DIV/0!`), toh sheet gandi dikhti hai aur aage ke `SUM()`/`AVERAGE()` formulas fail ho jaate hain. `IFERROR` error ki jagah clean fallback value dikhata hai.

**Syntax:** `=IFERROR(value, value_if_error)`

```excel
=IFERROR(VLOOKUP(A5, LookupSheet!$A$2:$B$4, 2, FALSE), "Unknown Device")
```
**Expected Output (for `A5 = S04`):** `Unknown Device`

```excel
=IFERROR(C2/D2, 0)
```
**Expected Output (if `D2 = 0`):** `0`

---

## 4. Pivot Tables (Fastest EDA Tool in Excel)

**Concept:**
SQL mein jo kaam `GROUP BY` aur `AGGREGATE` functions karte hain, Excel mein wahi kaam **Pivot Table** bina ek bhi formula likhe 10 seconds mein kar deta hai.

**Steps to Create:**
1. Data ke andar click karo -> **Insert -> PivotTable -> OK**.
2. PivotTable Fields mein drag & drop karo:
   - **Rows:** `exam_track` (aur niche `topic`)
   - **Columns:** `city` (optional cross-tab ke liye)
   - **Values:** `score_pct` (Value Field Settings mein `Sum` se badal kar **Average** karo) aur `student_id` (**Count** ke liye).
   - **Filters / Slicers:** `Insert -> Slicer` se interactive filter buttons add karo.

**Expected Pivot Output (Example):**
```text
Row Labels        | Count of student_id | Average of score_pct
------------------+---------------------+---------------------
Bihar STET - CS   |                   2 |                56.50
BPSC TRE          |                   2 |                65.25
Grand Total       |                   4 |                60.88
```

---

## 5. Conditional Formatting

**Concept:**
Numbers ko dekh kar turant patterns/anomalies spot karne ke liye cells ko rule ke hisaab se color karna.

**Common Use Cases:**
1. **Highlight High Dropout / Weak Scores:** `Home -> Conditional Formatting -> Highlight Cells Rules -> Less Than -> 40` (Red fill) — bilkul Mock 1 `<40%` risk band ki tarah.
2. **Duplicate Check:** `Home -> Conditional Formatting -> Highlight Cells Rules -> Duplicate Values` — turant duplicate IDs red mein highlight ho jaati hain.
3. **Data Bars / Color Scales:** Topic weakness table mein low scores red aur high scores green dikhane ke liye.

---

## 6. Removing Duplicates & Quick Data Cleaning

1. **Remove Duplicates:** `Data Tab -> Remove Duplicates` -> Sirf primary key column (`student_id` ya `video_id`) tick karo -> `OK`. Excel batata hai kitni duplicate rows remove huin aur kitni unique bachi hain.
2. **Text Cleaning Formulas:**
   - `=TRIM(A2)`: Extra leading/trailing spaces hatata hai (Pandas `.str.strip()` jaisa).
   - `=PROPER(TRIM(A2))`: Clean Title Case banata hai (jaise `"  patna "` -> `"Patna"`, Pandas `.str.title()` jaisa).

---

## Quick Interview Comparison Table

| Kaam | Excel | Pandas | SQL |
| :--- | :--- | :--- | :--- |
| Remove Duplicates | `Data -> Remove Duplicates` | `df.drop_duplicates()` | `DISTINCT` / `ROW_NUMBER()` |
| Join / Lookup | `XLOOKUP` / `VLOOKUP` | `pd.merge()` | `LEFT JOIN` / `INNER JOIN` |
| Group Summary | Pivot Table / `SUMIFS` | `df.groupby().agg()` | `GROUP BY` |
| Conditional Logic | `IF()` / `IFS()` | `np.where()` | `CASE WHEN` |
| Safe Division | `IFERROR(a/b, 0)` | `.replace(0, pd.NA).fillna(0)` | `NULLIF(b, 0)` / `COALESCE` |
