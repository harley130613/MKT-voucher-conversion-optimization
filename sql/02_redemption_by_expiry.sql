-- =============================================================================
-- 02_redemption_by_expiry.sql
--
-- Cau hoi nghiep vu: Thoi han voucher (expiry_days) dang duoc set ngau nhien
-- tu 2-21 ngay. Thoi han nao toi uu ty le su dung - qua ngan khach chua kip
-- dung da het han, qua dai khach quen mat voucher?
-- =============================================================================

SELECT
    expiry_days,
    COUNT(*) AS vouchers_issued,
    ROUND(100.0 * SUM(redeemed) / COUNT(*), 1) AS redemption_rate_pct,
    ROUND(AVG(CASE WHEN redeemed = 1 THEN redeem_offset_days END), 1) AS avg_days_to_redeem
FROM vouchers
GROUP BY expiry_days
ORDER BY expiry_days;
