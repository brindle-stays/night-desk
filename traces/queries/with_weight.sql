-- Each kept case counts for as many real cases as it stands for.
SELECT 'kept at the end' AS cases_kept, sum(weight) AS cases,
       sum(weight * (NOT ok)) AS failed,
       printf('%.1f %%', 100.0 * sum(weight * (NOT ok)) / sum(weight)) AS rate
FROM kept_at_end
