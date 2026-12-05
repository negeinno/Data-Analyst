# 01. Python Basics for Data Analysis (Hinglish Guide)

Data Analyst banne ke liye poori Software Engineering wali Python seekhna zaroori nahi hai. Humein sirf utni Python aani chahiye jitni **data load karne, clean karne, transform karne, aur logic likhne** mein use hoti hai. Is guide mein har concept simple Hinglish mein + real data-cleaning examples ke saath cover kiya gaya hai.

---

## 1. Variables & Data Types

**Concept:**
Variable ek container (dabba) hota hai jisme hum koi value store karte hain. Python mein humein type pehle se declare nahi karna padta (`int x = 10` likhne ki zaroorat nahi), Python khud value dekh kar type samajh leta hai.

Data Analysis mein 4 main basic data types sabse zyada use hote hain:
- `int` (Integer): Bina decimal wale numbers (jaise `total_questions = 100`, `views = 1500`).
- `float`: Decimal wale numbers (jaise `score_pct = 68.5`, `ctr_pct = 7.55`).
- `str` (String): Text data, quotes ke andar (jaise `city = "Patna"`, `video_id = "VID_001"`).
- `bool` (Boolean): Sirf `True` ya `False` (filtering aur flags ke liye use hota hai, jaise `completed = True`).

```python
student_id = "STU_001"        # str
mock_number = 1               # int
score_pct = 72.5              # float
attempted_mock = True         # bool

print(type(student_id))
print(type(mock_number))
print(type(score_pct))
print(type(attempted_mock))
```

**Expected Output:**
```text
<class 'str'>
<class 'int'>
<class 'float'>
<class 'bool'>
```

**Type Conversion (Type Casting):**
Raw CSV files mein kai baar numbers string ban kar aate hain (jaise `"6.45"`). Calculation karne ke liye unhe `int()` ya `float()` mein convert karna padta hai.

```python
ctr_text = "6.45"
ctr_num = float(ctr_text)
print(ctr_num * 10)  # views_per_1k_impressions logic
```

**Expected Output:**
```text
64.5
```

---

## 2. Lists (`[]`)

**Concept:**
List ek ordered collection hoti hai jisme multiple values ek saath store kar sakte hain. List mutable hoti hai (matlab isme values add, remove, ya change kar sakte hain). Data cleaning mein columns ki list, valid IDs, ya scores store karne ke liye use hoti hai.

```python
# Ek student ke 4 mock test scores
scores = [38.5, 52.0, 61.5, 68.0]

print("First mock score:", scores[0])     # Indexing 0 se start hoti hai
print("Last mock score:", scores[-1])     # -1 matlab aakhri element
print("Total mocks attempted:", len(scores))

# Naya mock score add karna
scores.append(74.0)
print("Updated scores:", scores)
print("Average score:", round(sum(scores) / len(scores), 2))
```

**Expected Output:**
```text
First mock score: 38.5
Last mock score: 68.0
Total mocks attempted: 4
Updated scores: [38.5, 52.0, 61.5, 68.0, 74.0]
Average score: 58.8
```

---

## 3. Dictionaries (`{}`)

**Concept:**
Dictionary `key: value` pairs store karti hai. Socho ek student ya video ka poora record ek dictionary hai, ya mapping table (jaise messy city names ko clean city names mein map karna). Fast lookup ke liye dictionary best hoti hai.

```python
video_record = {
    "video_id": "YT_104",
    "category": "Tech & Coding Tutorials",
    "views": 2500,
    "subscribers_gained": 28
}

print("Video ID:", video_record["video_id"])
print("Views:", video_record.get("views"))

# Naya calculated metric add karna
video_record["subs_per_1k_views"] = round((video_record["subscribers_gained"] / video_record["views"]) * 1000, 2)
print("Updated Record:", video_record)
```

**Expected Output:**
```text
Video ID: YT_104
Views: 2500
Updated Record: {'video_id': 'YT_104', 'category': 'Tech & Coding Tutorials', 'views': 2500, 'subscribers_gained': 28, 'subs_per_1k_views': 11.2}
```

**Data Cleaning Example with Dictionary (Mapping):**
Agar city names mein typos ya short forms hain, toh `.map()` ya dictionary lookup se standardize kar sakte hain:

```python
city_fix = {
    "patna ": "Patna",
    "PATNA": "Patna",
    "muz": "Muzaffarpur"
}
raw_city = "muz"
clean_city = city_fix.get(raw_city, raw_city)
print("Cleaned City:", clean_city)
```

**Expected Output:**
```text
Cleaned City: Muzaffarpur
```

---

## 4. Conditional Statements (`if - elif - else`)

**Concept:**
Jab humein kisi condition ke basis par decision lena ho — jaise student score band banana (`<40%`, `40-65%`, `>65%`) ya YouTube video ko quadrant mein classify karna — tab `if-elif-else` use hota hai.

```python
mock_1_score = 36.5

if mock_1_score < 40:
    score_band = "<40% (High Dropout Risk)"
elif mock_1_score <= 65:
    score_band = "40-65% (Mid Band)"
else:
    score_band = ">65% (Strong Start)"

print("Candidate Band:", score_band)
```

**Expected Output:**
```text
Candidate Band: <40% (High Dropout Risk)
```

**Multiple Conditions (`and` / `or`):**
Project 2 mein humne *Clickbait vs. Evergreen* quadrant classification aise hi kiya tha:

```python
ctr_pct = 8.2          # avg_ctr = 6.74
avg_retention = 32.0   # avg_ret = 40.06

if ctr_pct >= 6.74 and avg_retention >= 40.06:
    quadrant = "Viral Winners"
elif ctr_pct >= 6.74 and avg_retention < 40.06:
    quadrant = "Clickbait Trap"
elif ctr_pct < 6.74 and avg_retention >= 40.06:
    quadrant = "Hidden Gems"
else:
    quadrant = "Underperformers"

print("Quadrant:", quadrant)
```

**Expected Output:**
```text
Quadrant: Clickbait Trap
```

---

## 5. Loops (`for` Loop)

**Concept:**
Jab ek hi kaam har item (har row, har city, har file) par repeat karna ho, toh `for` loop use hota hai.

### Example 1: Messy City Names Clean Karna
Raw data mein aksar extra spaces aur galat capitalization hota hai (jaise `"  patna "`, `"HAJIPUR"`, `""`). Loop se har value clean kar sakte hain:

```python
raw_cities = ["  patna ", "HAJIPUR", "gaya  ", "", "Muzaffarpur"]
clean_cities = []

for c in raw_cities:
    c_clean = c.strip().title()   # Extra space hatao aur Title Case karo
    if c_clean == "":
        c_clean = "Unknown"
    clean_cities.append(c_clean)

print("Clean Cities:", clean_cities)
```

**Expected Output:**
```text
Clean Cities: ['Patna', 'Hajipur', 'Gaya', 'Unknown', 'Muzaffarpur']
```

### Example 2: Invalid Scores Filter Karna
Suppose raw dataset mein kuch buggy scores (`-5`, `108`) aa gaye:

```python
raw_scores = [45.0, -5.0, 78.5, 108.0, 62.0]
valid_scores = []

for s in raw_scores:
    if 0 <= s <= 100:
        valid_scores.append(s)

print("Valid Scores:", valid_scores)
```

**Expected Output:**
```text
Valid Scores: [45.0, 78.5, 62.0]
```

---

## 6. Functions (`def`)

**Concept:**
Function ek reusable code block hota hai. Data cleaning pipelines mein hum alag-alag kaam ke liye alag functions banate hain (jaise Project 1 mein `clean_students()`, `clean_mock_attempts()`, `clean_video_logs()`). Isse code clean, readable aur debug karne mein aasaan rehta hai.

```python
def calculate_accuracy(correct: int, wrong: int) -> float:
    """Attempted questions par accuracy percentage nikalta hai."""
    attempted = correct + wrong
    if attempted == 0:
        return 0.0   # ZeroDivisionError se bachne ke liye guard
    return round((correct / attempted) * 100, 2)

print("Student A Accuracy:", calculate_accuracy(45, 15))
print("Student B Accuracy (0 attempted):", calculate_accuracy(0, 0))
```

**Expected Output:**
```text
Student A Accuracy: 75.0
Student B Accuracy (0 attempted): 0.0
```

**String Cleaning Function (Project 2 CTR Parsing Example):**
```python
def parse_ctr(ctr_raw: str) -> float:
    """'6.45%' jaise text ko clean float 6.45 mein convert karta hai."""
    return round(float(str(ctr_raw).replace("%", "").strip()), 2)

print(parse_ctr(" 7.85% "))
```

**Expected Output:**
```text
7.85
```

---

## 7. Lambda Functions (`lambda`)

**Concept:**
`lambda` ek chhota one-line anonymous function hota hai jiska koi naam nahi hota. Syntax: `lambda arguments : expression`.
Pandas mein `.apply()` ke saath quick row-wise transformation ya sorting ke liye bahut use hota hai.

```python
# Normal function
def clean_pct(val):
    return float(str(val).replace("%", "").strip())

# Same cheez lambda mein
clean_pct_lambda = lambda val: float(str(val).replace("%", "").strip())

print(clean_pct_lambda(" 8.40% "))
```

**Expected Output:**
```text
8.4
```

**`lambda` with List / `map()` / `sorted()`:**
```python
raw_ctrs = ["5.2%", "8.1%", "6.45%"]
numeric_ctrs = list(map(lambda x: float(x.replace("%", "")), raw_ctrs))
print("Numeric CTRs:", numeric_ctrs)

# Hook tier classification in one line
assign_hook = lambda pct: "Strong Hook" if pct >= 65 else ("Moderate Hook" if pct >= 45 else "Weak Hook")
print("70% hook:", assign_hook(70))
print("38% hook:", assign_hook(38))
```

**Expected Output:**
```text
Numeric CTRs: [5.2, 8.1, 6.45]
70% hook: Strong Hook
38% hook: Weak Hook
```

---

## Quick Revision Checklist (Interview Point of View)

1. **List vs Dictionary:** List ordered collection hai (index se access), Dictionary `key-value` pair hai (fast lookup by key).
2. **`strip()` vs `replace()`:** `strip()` sirf start aur end ke spaces/characters hatata hai; `replace("%", "")` poore string mein se `%` hatata hai.
3. **Zero-division guard:** Accuracy ya rate calculate karte waqt denominator `0` check karna zaroori hai, warna `ZeroDivisionError` aata hai.
4. **Why functions (`def`) in pipelines?** Code modularity, reusability, aur unit testing aasaan hoti hai.
