"""
Python & Pandas Practice Script (Hinglish Comments)
Run locally: python practice_scripts/python_pandas_practice.py
"""

import numpy as np
import pandas as pd


def demo_edtech_cleaning_and_features() -> None:
    print("=== 1. EdTech Data Cleaning & Feature Engineering ===")

    # Raw students DataFrame (duplicates + messy city strings + missing value)
    students_raw = pd.DataFrame({
        "student_id": ["S01", "S02", "S02", "S03", "S04"],
        "city": ["  patna ", "GAYA", "GAYA", None, "  "],
        "exam_track": [
            "Bihar STET - Computer Science",
            "BPSC TRE",
            "BPSC TRE",
            "Bihar STET - General",
            "Bihar STET - Computer Science",
        ],
    })

    # Step 1: Duplicate student_id hatana (sirf first registration rakho)
    students_clean = students_raw.drop_duplicates(subset=["student_id"], keep="first").copy()

    # Step 2: City string normalize karna aur missing/empty values ko "Unknown" banana
    students_clean["city"] = (
        students_clean["city"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .replace("", "Unknown")
        .str.title()
    )
    print("\nClean Students Table:")
    print(students_clean.to_string(index=False))

    # Raw mock attempts DataFrame (corrupt scores + negative duration + skipped questions)
    attempts_raw = pd.DataFrame({
        "attempt_id": ["A1", "A2", "A3", "A4", "A5", "A5", "A6"],
        "student_id": ["S01", "S01", "S02", "S03", "S01", "S01", "S04"],
        "mock_number": [1, 2, 1, 1, 3, 3, 1],
        "topic": [
            "Automata Theory (NFA/DFA)",
            "DBMS & SQL",
            "Automata Theory (NFA/DFA)",
            "Art of Teaching & Pedagogy",
            "DBMS & SQL",
            "DBMS & SQL",
            "Operating Systems",
        ],
        "total_questions": [100, 100, 100, 100, 100, 100, 100],
        "correct_answers": [35, 68, 42, 40, 74, 74, 60],
        "wrong_answers": [35, 22, 28, 30, 16, 16, 20],
        "skipped_questions": [30, 10, 30, 30, 10, 10, 20],
        "score_pct": [35.0, 68.0, 105.0, 40.0, 74.0, 74.0, -5.0],
        "duration_minutes": [55.0, 58.0, 50.0, 52.0, 60.0, 60.0, -10.0],
    })

    # Step 3: Deduplication aur invalid score/duration filtering
    attempts_clean = attempts_raw.drop_duplicates(subset=["attempt_id"], keep="first").copy()
    valid_mask = attempts_clean["score_pct"].between(0, 100) & (attempts_clean["duration_minutes"] > 0)
    attempts_clean = attempts_clean.loc[valid_mask].copy()

    # Step 4: Engineered KPIs (accuracy_pct, skip_rate_pct, risk_flag via np.where)
    attempted_q = attempts_clean["correct_answers"] + attempts_clean["wrong_answers"]
    attempts_clean["accuracy_pct"] = (
        (attempts_clean["correct_answers"] / attempted_q.replace(0, pd.NA)) * 100.0
    ).fillna(0.0).round(2)
    attempts_clean["skip_rate_pct"] = (
        (attempts_clean["skipped_questions"] / attempts_clean["total_questions"]) * 100.0
    ).round(2)
    attempts_clean["risk_flag"] = np.where(attempts_clean["score_pct"] < 40, "High Dropout Risk", "Normal")

    print("\nClean & Feature-Engineered Attempts:")
    print(
        attempts_clean[
            ["attempt_id", "student_id", "mock_number", "score_pct", "accuracy_pct", "skip_rate_pct", "risk_flag"]
        ].to_string(index=False)
    )

    # Step 5: Left Merge (SQL LEFT JOIN jaisa — S02 bina valid attempt ke bhi rahega)
    merged = pd.merge(students_clean, attempts_clean, on="student_id", how="left")
    print("\nLeft Merged (Students + Attempts):")
    print(merged[["student_id", "city", "attempt_id", "score_pct"]].to_string(index=False))

    # Step 6: Groupby & Aggregation
    topic_summary = (
        attempts_clean.groupby("topic", as_index=False)
        .agg(
            attempts=("attempt_id", "count"),
            avg_score=("score_pct", "mean"),
            avg_skip=("skip_rate_pct", "mean"),
        )
        .round(2)
        .sort_values("avg_score")
    )
    print("\nTopic Weakness Summary:")
    print(topic_summary.to_string(index=False))


def demo_youtube_cleaning_and_quadrants() -> None:
    print("\n=== 2. YouTube CTR Parsing, Median Imputation & 4-Quadrant Logic ===")

    yt_raw = pd.DataFrame({
        "video_id": ["V01", "V02", "V02", "V03", "V04", "V05"],
        "category": ["tech & coding tutorials ", None, None, "Exam & Career Updates", "Tech & Coding Tutorials", "Psychology & Mindset"],
        "video_format": ["Long-Form (8-12 min)", "Long-Form (8-12 min)", "Long-Form (8-12 min)", "Long-Form (8-12 min)", "Long-Form (8-12 min)", "Shorts (<60 sec)"],
        "ctr_raw": ["8.50%", "7.90%", "7.90%", "5.10%", "120.0%", "10.20%"],
        "duration_sec": [600, 600, 600, 600, 600, 45],
        "avg_view_duration_sec": [300.0, 180.0, 180.0, 320.0, 200.0, 32.0],
        "views": [1500, 1600, 1600, 900, 500, 4000],
        "subscribers_gained": [18, 11, 11, 12, 5, 15],
    })

    # Duplicate video_id hatana aur category normalize karna
    yt = yt_raw.drop_duplicates(subset=["video_id"], keep="first").copy()
    yt["category"] = yt["category"].fillna("Uncategorized").astype(str).str.strip().str.title()

    # "%" hata kar ctr_pct ko float banana aur invalid CTR (>100%) filter karna
    yt["ctr_pct"] = yt["ctr_raw"].astype(str).str.replace("%", "", regex=False).str.strip().astype(float)
    yt = yt[yt["ctr_pct"].between(0.01, 100.0) & (yt["avg_view_duration_sec"] > 0)].drop(columns=["ctr_raw"]).copy()

    # KPIs calculate karna
    yt["avg_retention_pct"] = ((yt["avg_view_duration_sec"] / yt["duration_sec"]) * 100.0).round(2)
    yt["subs_per_1k_views"] = ((yt["subscribers_gained"] / yt["views"]) * 1000.0).round(2)

    # Non-Shorts videos par 4-quadrant classification (np.select)
    non_shorts = yt[yt["video_format"] != "Shorts (<60 sec)"].copy()
    avg_ctr = non_shorts["ctr_pct"].mean()
    avg_ret = non_shorts["avg_retention_pct"].mean()

    conditions = [
        (non_shorts["ctr_pct"] >= avg_ctr) & (non_shorts["avg_retention_pct"] >= avg_ret),
        (non_shorts["ctr_pct"] >= avg_ctr) & (non_shorts["avg_retention_pct"] < avg_ret),
        (non_shorts["ctr_pct"] < avg_ctr) & (non_shorts["avg_retention_pct"] >= avg_ret),
    ]
    choices = ["Viral Winners", "Clickbait Trap", "Hidden Gems"]
    non_shorts["quadrant"] = np.select(conditions, choices, default="Underperformers")

    print(f"\nNon-Shorts Benchmarks -> Avg CTR: {avg_ctr:.2f}% | Avg Retention: {avg_ret:.2f}%")
    print(non_shorts[["video_id", "category", "ctr_pct", "avg_retention_pct", "subs_per_1k_views", "quadrant"]].to_string(index=False))


if __name__ == "__main__":
    demo_edtech_cleaning_and_features()
    demo_youtube_cleaning_and_quadrants()
