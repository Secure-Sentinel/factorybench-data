-- SQLite. Aggregate downtime at run grain before joining; otherwise units
-- and planned time repeat on every downtime event.
WITH downtime AS (
    SELECT run_id, SUM(minutes) AS lost_min
    FROM downtime_events
    GROUP BY run_id
), work AS (
    SELECT r.machine_id, r.planned_min,
           r.planned_min - COALESCE(d.lost_min, 0) AS running_min,
           r.units, r.good_units, m.ideal_cycle_s
    FROM shift_runs r
    JOIN machines m ON m.machine_id = r.machine_id
    LEFT JOIN downtime d ON d.run_id = r.run_id
)
SELECT machine_id,
       ROUND(100.0 * SUM(running_min) / NULLIF(SUM(planned_min), 0), 2) AS availability_pct,
       ROUND(100.0 * SUM(units * ideal_cycle_s) / NULLIF(60 * SUM(running_min), 0), 2) AS performance_pct,
       ROUND(100.0 * SUM(good_units) / NULLIF(SUM(units), 0), 2) AS quality_pct,
       ROUND(100.0 * SUM(good_units * ideal_cycle_s) / NULLIF(60 * SUM(planned_min), 0), 2) AS oee_pct
FROM work
GROUP BY machine_id
ORDER BY oee_pct, machine_id;
