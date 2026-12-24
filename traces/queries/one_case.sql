-- One case that failed, field by field.
WITH one AS (SELECT * FROM cases WHERE number = 486)
SELECT 'trace' AS field, trace AS value FROM one
UNION ALL SELECT 'kind', kind FROM one
UNION ALL SELECT 'booking', booking FROM one
UNION ALL SELECT 'owner', owner FROM one
UNION ALL SELECT 'town', town FROM one
UNION ALL SELECT 'road', road FROM one
UNION ALL SELECT 'lock', lock FROM one
UNION ALL SELECT 'seconds', seconds FROM one
UNION ALL SELECT 'ok', ok FROM one
UNION ALL SELECT 'failed step', failed_step FROM one
