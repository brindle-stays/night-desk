-- How many of the cases that we kept have failed?
SELECT count(*) AS cases,
       sum(NOT ok) AS failed,
       printf('%.1f %%', 100.0 * sum(NOT ok) / count(*)) AS rate
FROM kept_at_end
