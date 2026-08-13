-- =============================================================================
-- 04_redemption_by_push_hour.sql
--
-- Cau hoi nghiep vu: Voucher dang duoc push vao gio ngau nhien trong ngay,
-- khong gan voi khung gio nhu cau thuc te cua dich vu lai xe ho (sau khi
-- nhau, thuong la buoi toi). Push dung gio co lam tang redemption khong?
-- =============================================================================

WITH hour_flag AS (
    SELECT
        redeemed,
        CASE
            WHEN issue_hour BETWEEN 19 AND 23 THEN 'Peak (19h-23h)'
            WHEN issue_hour BETWEEN 17 AND 18 THEN 'Near-peak (17h-18h)'
            WHEN issue_hour BETWEEN 6 AND 16 THEN 'Daytime (6h-16h)'
            ELSE 'Late night/early morning (0h-5h)'
        END AS push_time_band
    FROM vouchers
)
SELECT
    push_time_band,
    COUNT(*) AS vouchers_issued,
    ROUND(100.0 * SUM(redeemed) / COUNT(*), 1) AS redemption_rate_pct
FROM hour_flag
GROUP BY push_time_band
ORDER BY redemption_rate_pct DESC;
