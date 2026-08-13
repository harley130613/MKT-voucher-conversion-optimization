-- =============================================================================
-- 06_recommended_combo_backtest.sql
--
-- Tong hop: dua tren 5 phan tich truoc (segment, expiry, discount, gio push,
-- tinh thanh), de xuat mot "combo" muc tieu:
--   segment = Active hoac New | expiry 5-10 ngay | discount >= 20%
--   | push gio 17h-23h | tinh TP.HCM hoac Ha Noi
--
-- Backtest: trong so cac voucher DA TUNG duoc push, so sanh redemption rate
-- cua nhom khop voi combo nay so voi nhom con lai (khong dung mo phong lai,
-- ma la cat lat that tren du lieu da co - phuong phap subgroup analysis).
-- =============================================================================

WITH tagged AS (
    SELECT
        *,
        CASE
            WHEN segment_at_issue IN ('Active', 'New')
                 AND expiry_days BETWEEN 5 AND 10
                 AND discount_pct >= 20
                 AND issue_hour BETWEEN 17 AND 23
                 AND province IN ('TP.HCM', 'Ha Noi')
            THEN 'Recommended combo'
            ELSE 'Current broad-push (rest)'
        END AS combo_group
    FROM vouchers
)
SELECT
    combo_group,
    COUNT(*) AS vouchers_issued,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM vouchers), 1) AS pct_of_total_vouchers,
    ROUND(100.0 * SUM(redeemed) / COUNT(*), 1) AS redemption_rate_pct,
    ROUND(SUM(booking_value_vnd) / COUNT(*), 0) AS avg_value_per_voucher_issued_vnd
FROM tagged
GROUP BY combo_group
ORDER BY redemption_rate_pct DESC;
