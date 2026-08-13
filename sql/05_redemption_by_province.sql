-- =============================================================================
-- 05_redemption_by_province.sql
--
-- Cau hoi nghiep vu: Voucher dang duoc push theo ty le khach hang co san o
-- moi tinh (khong uu tien theo hieu qua). Tinh thanh nao dang chuyen doi tot,
-- tinh nao dang "lang phi" ngan sach voucher?
-- =============================================================================

SELECT
    province,
    COUNT(*) AS vouchers_issued,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM vouchers), 1) AS pct_of_total_vouchers,
    ROUND(100.0 * SUM(redeemed) / COUNT(*), 1) AS redemption_rate_pct,
    ROUND(SUM(booking_value_vnd), 0) AS total_booking_value_vnd
FROM vouchers
GROUP BY province
ORDER BY redemption_rate_pct DESC;
