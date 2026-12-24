-- The same owners, and now with all their cases beside the failures.
SELECT owner, count(*) AS cases, sum(NOT ok) AS failed,
       printf('%.1f %%', 100.0 * sum(NOT ok) / count(*)) AS rate
FROM cases
GROUP BY owner
ORDER BY failed DESC
LIMIT 5
