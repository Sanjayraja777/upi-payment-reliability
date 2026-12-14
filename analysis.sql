-- Keep each role separate. A payment can appear on both sides.
CREATE VIEW ranked AS
WITH estimates AS (
    SELECT *, volume_m * technical_pct / 100.0 AS declines_m
    FROM members
), positions AS (
    SELECT *,
        ROW_NUMBER() OVER (PARTITION BY role ORDER BY declines_m DESC, source_rank) AS count_rank,
        ROW_NUMBER() OVER (PARTITION BY role ORDER BY technical_pct DESC, source_rank) AS rate_rank,
        100.0 * declines_m / SUM(declines_m) OVER (PARTITION BY role) AS share_pct
    FROM estimates
)
SELECT *,
    SUM(share_pct) OVER (PARTITION BY role ORDER BY count_rank ROWS UNBOUNDED PRECEDING) AS coverage_by_count,
    SUM(share_pct) OVER (PARTITION BY role ORDER BY rate_rank ROWS UNBOUNDED PRECEDING) AS coverage_by_rate
FROM positions;

CREATE VIEW summary AS
SELECT role, COUNT(*) AS members, SUM(volume_m) AS volume_m,
       SUM(approved_pct * volume_m) / SUM(volume_m) AS approval_pct,
       SUM(business_pct * volume_m) / SUM(volume_m) AS business_pct,
       SUM(technical_pct * volume_m) / SUM(volume_m) AS technical_pct,
       SUM(declines_m) AS declines_m,
       SUM(CASE WHEN count_rank <= 3 THEN share_pct ELSE 0 END) AS top3_by_count,
       SUM(CASE WHEN rate_rank <= 3 THEN share_pct ELSE 0 END) AS top3_by_rate
FROM ranked GROUP BY role;

-- Match only identical labels. Never infer zero activity for an absent member.
CREATE VIEW paired AS
SELECT r.member, r.technical_pct AS remitter_td_pct, b.technical_pct AS beneficiary_td_pct,
       r.technical_pct - b.technical_pct AS gap_pp,
       r.count_rank AS remitter_rank, b.count_rank AS beneficiary_rank
FROM ranked r JOIN ranked b ON r.member = b.member
WHERE r.role = 'Remitter' AND b.role = 'Beneficiary';
