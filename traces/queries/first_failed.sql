-- The first cases of this kind that failed after midnight, with their trace numbers.
SELECT printf('%02d:%02d', (22 + at / 3600) % 24, at / 60 % 60) AS time, booking, trace
FROM cases
WHERE kind = 'needs another home' AND NOT ok AND at >= 7200
ORDER BY at
LIMIT 5
