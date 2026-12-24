-- Try each field: which value fails more often than everybody else?
WITH long AS (
  SELECT 'owner' AS field, owner AS value, ok FROM cases
  UNION ALL SELECT 'town', town, ok FROM cases
  UNION ALL SELECT 'road', road, ok FROM cases
  UNION ALL SELECT 'kind', kind, ok FROM cases
  UNION ALL SELECT 'lock', lock, ok FROM cases)
SELECT field, value, count(*) AS cases, sum(NOT ok) AS failed,
       printf('%.1f %%', 100.0 * sum(NOT ok) / count(*)) AS rate
FROM long
GROUP BY field, value
HAVING cases >= 100
ORDER BY 1.0 * failed / cases DESC
LIMIT 6
