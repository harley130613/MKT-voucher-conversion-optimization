-- =============================================================================
-- 03_redemption_by_discount_value.sql
--
-- Cau hoi nghiep vu: Muc giam gia (discount_pct) nao tao chuyen doi tot nhat
-- ma khong "dot" ngan sach khuyen mai qua muc can thiet (diminishing
-- returns)? Tinh them "hieu qua bien" giua cac muc de thay ro diem bao hoa.
-- =============================================================================

WITH by_discount AS (
    SELECT
        discount_pct,
        COUNT(*) AS vouchers_issued,
        SUM(redeemed) AS vouchers_redeemed,
        ROUND(100.0 * SUM(redeemed) / COUNT(*), 1) AS redemption_rate_pct
    FROM vouchers
    GROUP BY discount_pct
)
SELECT
    discount_pct,
    vouchers_issued,
    vouchers_redeemed,
    redemption_rate_pct,
    redemption_rate_pct - LAG(redemption_rate_pct) OVER (ORDER BY discount_pct) AS pct_point_gain_vs_prev_tier
FROM by_discount
ORDER BY discount_pct;
