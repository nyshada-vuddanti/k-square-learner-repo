-- Question 7: how many hours of people's time does each step use in one month?
-- The log covers the 200 claims that arrived in November 2026.
-- Work hours = the sum of (ended_at minus started_at) for every row of that step, divided by 60.

SELECT
    step,
    done_by,
    COUNT(*)                                                           AS times_done,
    ROUND(SUM(date_diff('minute', started_at, ended_at)) / 60, 1)      AS work_hours_in_november
FROM log
GROUP BY step, done_by
ORDER BY work_hours_in_november DESC;
