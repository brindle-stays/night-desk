-- One kind of case, hour by hour: since when does it fail?
SELECT printf('%02d:00', (22 + at / 3600) % 24) AS hour, count(*) AS cases,
       sum(NOT ok) AS failed, printf('%.0f %%', 100.0 * sum(NOT ok) / count(*)) AS rate
FROM cases
WHERE kind = 'needs another home'
GROUP BY at / 3600
