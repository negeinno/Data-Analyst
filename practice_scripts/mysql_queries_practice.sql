-- ============================================================================
-- MySQL 8.0+ Practice Script (Hinglish Comments)
-- Covers: CREATE TABLE, LEFT JOIN, CASE WHEN, CTEs, LAG(), RANK(), DENSE_RANK()
-- ============================================================================

CREATE DATABASE IF NOT EXISTS da_practice_db;
USE da_practice_db;

DROP TABLE IF EXISTS practice_videos;
DROP TABLE IF EXISTS practice_attempts;
DROP TABLE IF EXISTS practice_students;
DROP TABLE IF EXISTS practice_yt_stats;

-- 1. Tables banana
CREATE TABLE practice_students (
    student_id VARCHAR(10) PRIMARY KEY,
    exam_track VARCHAR(50) NOT NULL,
    city VARCHAR(50) NOT NULL
);

CREATE TABLE practice_attempts (
    attempt_id VARCHAR(10) PRIMARY KEY,
    student_id VARCHAR(10) NOT NULL,
    mock_number INT NOT NULL,
    attempt_date DATE NOT NULL,
    score_pct DECIMAL(5,2) NOT NULL,
    FOREIGN KEY (student_id) REFERENCES practice_students(student_id)
);

CREATE TABLE practice_videos (
    log_id VARCHAR(10) PRIMARY KEY,
    student_id VARCHAR(10) NOT NULL,
    watch_date DATE NOT NULL,
    watch_minutes DECIMAL(5,1) NOT NULL,
    FOREIGN KEY (student_id) REFERENCES practice_students(student_id)
);

-- Sample data insert karna
INSERT INTO practice_students VALUES
('S01', 'Bihar STET - CS', 'Patna'),
('S02', 'BPSC TRE', 'Gaya'),
('S03', 'Bihar STET - CS', 'Hajipur'),
('S04', 'BPSC TRE', 'Muzaffarpur'); -- S04 ne 0 mocks diye hain (drop-off case)

INSERT INTO practice_attempts VALUES
('A01', 'S01', 1, '2026-08-01', 48.00),
('A02', 'S01', 2, '2026-08-05', 56.00),
('A03', 'S01', 3, '2026-08-10', 64.00),
('A04', 'S02', 1, '2026-08-02', 35.00), -- <40% scorer jo Mock 1 ke baad drop ho gaya
('A05', 'S03', 1, '2026-08-03', 70.00),
('A06', 'S03', 2, '2026-08-08', 69.00);

INSERT INTO practice_videos VALUES
('V01', 'S01', '2026-08-03', 35.0), -- Mock 1 aur Mock 2 ke beech 35 min revision
('V02', 'S01', '2026-08-07', 40.0), -- Mock 2 aur Mock 3 ke beech 40 min revision
('V03', 'S03', '2026-08-06', 10.0); -- Sirf 10 min revision (<30 min cohort)


-- ----------------------------------------------------------------------------
-- Query A: Retention Funnel using LEFT JOIN + Conditional Aggregation (CTE)
-- LEFT JOIN zaroori hai taaki S04 (0 mocks) denominator se gayab na ho
-- ----------------------------------------------------------------------------
WITH milestones AS (
    SELECT
        s.student_id,
        s.exam_track,
        MAX(CASE WHEN a.mock_number = 1 THEN 1 ELSE 0 END) AS reached_m1,
        MAX(CASE WHEN a.mock_number >= 3 THEN 1 ELSE 0 END) AS reached_m3
    FROM practice_students s
    LEFT JOIN practice_attempts a ON s.student_id = a.student_id
    GROUP BY s.student_id, s.exam_track
)
SELECT
    exam_track,
    COUNT(*) AS registered,
    SUM(reached_m1) AS mock_1_count,
    ROUND(SUM(reached_m1) * 100.0 / COUNT(*), 1) AS mock_1_pct,
    SUM(reached_m3) AS mock_3_plus_count
FROM milestones
GROUP BY exam_track;


-- ----------------------------------------------------------------------------
-- Query B: LAG() Window Function (Previous Mock Score & Revision Video Lift)
-- Har student ke partition mein pichle mock ka score aur date nikalna
-- ----------------------------------------------------------------------------
WITH attempt_lags AS (
    SELECT
        attempt_id,
        student_id,
        mock_number,
        attempt_date,
        score_pct,
        LAG(score_pct) OVER (PARTITION BY student_id ORDER BY mock_number) AS prev_score_pct,
        LAG(attempt_date) OVER (PARTITION BY student_id ORDER BY mock_number) AS prev_attempt_date
    FROM practice_attempts
),
transitions AS (
    SELECT
        a.student_id,
        a.mock_number,
        (a.score_pct - a.prev_score_pct) AS score_gain,
        COALESCE(SUM(v.watch_minutes), 0) AS revision_mins
    FROM attempt_lags a
    LEFT JOIN practice_videos v
        ON a.student_id = v.student_id
        AND v.watch_date > a.prev_attempt_date
        AND v.watch_date <= a.attempt_date
    WHERE a.prev_score_pct IS NOT NULL
    GROUP BY a.student_id, a.mock_number, a.score_pct, a.prev_score_pct
)
SELECT
    CASE
        WHEN revision_mins >= 30 THEN '30+ mins revision'
        ELSE 'Low/no revision (<30 mins)'
    END AS cohort,
    COUNT(*) AS transitions,
    ROUND(AVG(score_gain), 2) AS avg_score_gain_pp
FROM transitions
GROUP BY cohort;


-- ----------------------------------------------------------------------------
-- Query C: RANK() vs DENSE_RANK() (YouTube Upload Window Ranking)
-- ----------------------------------------------------------------------------
CREATE TABLE practice_yt_stats (
    video_format VARCHAR(30),
    upload_window VARCHAR(30),
    avg_views DECIMAL(8,2)
);

INSERT INTO practice_yt_stats VALUES
('Long-Form', 'Weekday Evening', 1444.59),
('Long-Form', 'Weekend Morning', 1200.00),
('Long-Form', 'Weekday Afternoon', 1200.00), -- Tie example
('Long-Form', 'Late Night', 981.42),
('Shorts', 'Weekend Morning', 4288.82),
('Shorts', 'Weekday Evening', 3904.35);

SELECT
    video_format,
    upload_window,
    avg_views,
    RANK() OVER (PARTITION BY video_format ORDER BY avg_views DESC) AS views_rank,
    DENSE_RANK() OVER (PARTITION BY video_format ORDER BY avg_views DESC) AS views_dense_rank
FROM practice_yt_stats
ORDER BY video_format, views_rank;
