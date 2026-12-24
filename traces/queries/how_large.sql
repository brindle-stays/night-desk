-- How many of these failures would we have had anyway?
WITH others AS (SELECT avg(NOT ok) AS rate FROM cases WHERE lock <> 'Kestrel 2')
SELECT 'Kestrel 2' AS lock, count(DISTINCT booking) AS bookings, count(*) AS cases,
       sum(NOT ok) AS failed, round(count(*) * others.rate) AS expected,
       printf('%.1f', avg(NOT ok) / others.rate) AS times_as_often
FROM cases, others
WHERE lock = 'Kestrel 2'
