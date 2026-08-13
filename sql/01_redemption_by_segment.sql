-- =============================================================================
-- 01_redemption_by_segment.sql
--
-- Cau hoi nghiep vu: Voucher dang duoc push gan nhu dong deu cho moi segment
-- khach hang. Segment nao thuc su dung voucher (redemption) va tao ra gia
-- tri booking? Co dang "lang phi" voucher vao segment kem hieu qua khong?
-- =============================================================================

SELECT
    segment_at_issue,
    COUNT(*) AS vouchers_issued,
    SUM(redeemed) AS vouchers_redeemed,
    ROUND(100.0 * SUM(redeemed) / COUNT(*), 1) AS redemption_rate_pct,
    ROUND(SUM(booking_value_vnd), 0) AS total_booking_value_vnd,
    ROUND(SUM(booking_value_vnd) / COUNT(*), 0) AS value_per_voucher_issued_vnd
FROM vouchers
GROUP BY segment_at_issue
ORDER BY redemption_rate_pct DESC;
