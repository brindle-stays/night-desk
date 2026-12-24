-- The same question to what was kept at the end, with weights.
SELECT lock, sum(weight) AS cases, sum(NOT ok) AS failed,
       printf('%.1f %%', 100.0 * sum(NOT ok) / sum(weight)) AS rate
FROM kept_at_end
GROUP BY lock
ORDER BY failed / sum(weight) DESC
