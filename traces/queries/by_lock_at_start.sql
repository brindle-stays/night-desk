-- The same question to the one in ten that was kept at the start.
SELECT lock, count(*) AS cases, sum(NOT ok) AS failed
FROM kept_at_start
GROUP BY lock
ORDER BY 1.0 * failed / cases DESC
