-- The kept cases, counted as if they were the whole night.
SELECT 'kept at the end' AS cases_kept, count(*) AS cases, sum(NOT ok) AS failed,
       printf('%.1f %%', 100.0 * sum(NOT ok) / count(*)) AS rate
FROM kept_at_end
