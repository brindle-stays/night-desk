-- One field: the maker of the lock.
SELECT lock, count(*) AS cases, sum(NOT ok) AS failed,
       printf('%.1f %%', 100.0 * sum(NOT ok) / count(*)) AS rate
FROM cases
GROUP BY lock
ORDER BY 1.0 * failed / cases DESC
