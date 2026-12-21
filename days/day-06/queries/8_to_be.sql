-- Question 8: if we make two changes, how long would a claim without missing documents take?
--   Change 1: delete a step that the procedure does not ask for.
--   Change 2: claims of Rs 1 lakh or less skip the supervisor (so the supervisor cannot send them back either).
-- This is a rough estimate, not a promise. We take out the work of a removed step AND the wait
-- before it, so it assumes that wait goes away too. That is the best case: say so to the COO.
-- Fill in the two blanks, save with Ctrl + S, then run it.

WITH steps AS (
    SELECT
        claim_id, step, amount_inr, started_at, ended_at,
        date_diff('minute', started_at, ended_at) AS work_minutes,
        COALESCE(date_diff('minute',
                 LAG(ended_at) OVER (PARTITION BY claim_id ORDER BY started_at),
                 started_at), 0)                   AS wait_minutes
    FROM log
),
marked AS (
    SELECT
        *,
        CASE
            WHEN step = 'Data entry' THEN true                                 -- TODO 1: the retyping step, spelled exactly as in query 7
            WHEN step IN ('Supervisor approval', 'Sent back by supervisor')
                 AND amount_inr <= 100000 THEN true                            -- TODO 2: the limit, in rupees, no commas
            ELSE false
        END AS removed
    FROM steps
),
per_claim AS (
    SELECT
        claim_id,
        SUM(work_minutes + wait_minutes)                                AS today_minutes,
        SUM(work_minutes + wait_minutes) FILTER (WHERE NOT removed)     AS new_minutes
    FROM marked
    GROUP BY claim_id
    HAVING COUNT(*) FILTER (WHERE step = 'Request missing documents') = 0
)
SELECT
    COUNT(*)                                                   AS claims,
    ROUND(AVG(today_minutes))                                  AS today_avg_minutes,
    ROUND(AVG(new_minutes))                                    AS new_avg_minutes,
    ROUND(100 * (1 - AVG(new_minutes) / AVG(today_minutes)))   AS percent_faster
FROM per_claim;
