-- Who has the most failures? The largest owner, of course.
SELECT owner, sum(NOT ok) AS failed
FROM cases
GROUP BY owner
ORDER BY failed DESC
LIMIT 5
