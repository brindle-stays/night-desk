-- At which step do these cases stop, and at which do all the others?
SELECT failed_step, sum(lock = 'Kestrel 2') AS kestrel_2,
       sum(lock <> 'Kestrel 2') AS others
FROM cases
WHERE NOT ok
GROUP BY failed_step
ORDER BY kestrel_2 DESC
