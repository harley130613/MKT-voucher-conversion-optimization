"""
generate_data.py
-----------------
Sinh dữ liệu GIẢ LẬP (synthetic) mô phỏng chương trình voucher/khuyến mãi
của một dịch vụ "lái xe hộ" (designated driver / tài xế lái xe hộ về sau khi
uống rượu bia) tại Việt Nam.

Bối cảnh giả định: bộ phận Marketing đang push voucher rộng rãi cho toàn bộ
khách hàng (không phân biệt segment, khung giờ, tỉnh thành) -> tỷ lệ dùng
voucher (redemption rate) thấp dù số lượng voucher phát ra rất lớn. Dataset
này được sinh ra với các pattern "ẩn" (ground-truth) để notebook phân tích
có thể phát hiện lại bằng SQL/Python, y hệt một bài toán thực tế.

QUAN TRỌNG: Toàn bộ dữ liệu là NGẪU NHIÊN, không đến từ và không đại diện
cho bất kỳ công ty/hệ thống thực tế nào. Seed cố định để tái lập được.

Chạy: python scripts/generate_data.py
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os

SEED = 7
rng = np.random.default_rng(SEED)

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUT_DIR, exist_ok=True)

YEAR_START = datetime(2025, 1, 1)
YEAR_END = datetime(2025, 12, 31)
N_DAYS = (YEAR_END - YEAR_START).days + 1

PROVINCES = ["TP.HCM", "Ha Noi", "Da Nang", "Can Tho"]
PROVINCE_CUSTOMER_SHARE = [0.42, 0.33, 0.14, 0.11]   # ty trong customer base
PROVINCE_BASE_FACTOR = {"TP.HCM": 1.00, "Ha Noi": 0.95, "Da Nang": 0.80, "Can Tho": 0.70}

SEGMENTS = ["New", "Active", "At_risk", "Lapsed"]
SEGMENT_SHARE = [0.20, 0.30, 0.25, 0.25]
SEGMENT_FACTOR = {"New": 0.35, "Active": 0.55, "At_risk": 0.25, "Lapsed": 0.08}

EXPIRY_OPTIONS = [2, 3, 5, 7, 10, 14, 21]
EXPIRY_FACTOR = {2: 0.45, 3: 0.60, 5: 0.85, 7: 1.00, 10: 0.90, 14: 0.72, 21: 0.50}

DISCOUNT_OPTIONS = [10, 15, 20, 30, 50]   # % giam gia
DISCOUNT_FACTOR = {10: 0.55, 15: 0.70, 20: 0.88, 30: 1.00, 50: 1.05}

CHANNELS = ["Push notification", "SMS", "In-app banner", "Zalo OA"]
CHANNEL_WEIGHTS = [0.45, 0.20, 0.20, 0.15]

# ---------------------------------------------------------------------------
# 1. CUSTOMERS
# ---------------------------------------------------------------------------
N_CUSTOMERS = 12000

signup_day_idx = rng.integers(0, N_DAYS, size=N_CUSTOMERS)
signup_dates = [YEAR_START + timedelta(days=int(d)) for d in signup_day_idx]

customer_ids = [f"C{300000+i}" for i in range(N_CUSTOMERS)]
customer_provinces = rng.choice(PROVINCES, size=N_CUSTOMERS, p=PROVINCE_CUSTOMER_SHARE)
customer_segments = rng.choice(SEGMENTS, size=N_CUSTOMERS, p=SEGMENT_SHARE)

customers_df = pd.DataFrame({
    "customer_id": customer_ids,
    "signup_date": [d.strftime("%Y-%m-%d") for d in signup_dates],
    "province": customer_provinces,
    "segment": customer_segments,
})
customers_df.to_csv(os.path.join(OUT_DIR, "customers.csv"), index=False)

# ---------------------------------------------------------------------------
# 2. VOUCHERS
#    Chien luoc hien tai (mo phong van de trong de bai): push gan nhu dong
#    deu cho moi segment/tinh thanh, gio issue ngau nhien trong ngay (khong
#    can nhac gio nhu cau thuc te la buoi toi 19h-23h) -> day chinh la
#    nguyen nhan conversion thap ma bai toan mo ta.
# ---------------------------------------------------------------------------
N_VOUCHERS = 60000

v_customer_idx = rng.integers(0, N_CUSTOMERS, size=N_VOUCHERS)
v_customer_ids = customers_df["customer_id"].values[v_customer_idx]
v_segments = customers_df["segment"].values[v_customer_idx]
v_provinces = customers_df["province"].values[v_customer_idx]
v_signup = pd.to_datetime(customers_df["signup_date"].values[v_customer_idx])

# issue_date: ngau nhien trong nam, sau signup_date cua khach
max_offset = np.array([(YEAR_END - s).days for s in v_signup])
max_offset = np.clip(max_offset, 1, None)
issue_offsets = (rng.random(N_VOUCHERS) * max_offset).astype(int)
issue_dates = v_signup + pd.to_timedelta(issue_offsets, unit="D")

# issue_hour: chien luoc hien tai la push GAN NHU DONG DEU ca ngay (day la
# "sai lam" can phat hien) - dung phan phoi gan uniform, hoi nghieng nhe
# ve gio hanh chinh vi team hay push luc ranh tay
hour_probs = np.ones(24)
hour_probs[8:18] *= 1.3   # gio hanh chinh push nhieu hon mot chut
hour_probs[19:23] *= 1.1  # co push toi nhung khong uu tien
hour_probs = hour_probs / hour_probs.sum()
issue_hours = rng.choice(np.arange(24), size=N_VOUCHERS, p=hour_probs)

expiry_days = rng.choice(EXPIRY_OPTIONS, size=N_VOUCHERS)
discount_pct = rng.choice(DISCOUNT_OPTIONS, size=N_VOUCHERS)
channels = rng.choice(CHANNELS, size=N_VOUCHERS, p=CHANNEL_WEIGHTS)

vouchers_df = pd.DataFrame({
    "voucher_id": [f"VC{500000+i}" for i in range(N_VOUCHERS)],
    "customer_id": v_customer_ids,
    "segment_at_issue": v_segments,
    "province": v_provinces,
    "channel": channels,
    "issue_date": issue_dates.strftime("%Y-%m-%d"),
    "issue_hour": issue_hours,
    "expiry_days": expiry_days,
    "discount_pct": discount_pct,
})

# ---------------------------------------------------------------------------
# 3. GROUND-TRUTH REDEMPTION MODEL
#    redemption_prob = base * segment_factor * expiry_factor * discount_factor
#                       * hour_fit_factor * province_factor + noise
#    "hour_fit": nhu cau thuc te tap trung 19h-23h (sau gio nhau) -> voucher
#    issue cang gan khung gio nay thi cang "dung luc" khach can, redemption
#    cang cao. Day la pattern chinh giai thich vi sao push dong deu ca ngay
#    lai kem hieu qua.
# ---------------------------------------------------------------------------
PEAK_HOURS = set(range(19, 24))


def hour_fit_factor(h):
    if h in PEAK_HOURS:
        return 1.00
    dist = min(abs(h - 21), 24 - abs(h - 21))  # khoang cach toi gio "dep" 21h, co vong quanh 24h
    return max(0.35, 1.00 - 0.055 * dist)


seg_f = np.array([SEGMENT_FACTOR[s] for s in vouchers_df["segment_at_issue"]])
exp_f = np.array([EXPIRY_FACTOR[e] for e in vouchers_df["expiry_days"]])
disc_f = np.array([DISCOUNT_FACTOR[d] for d in vouchers_df["discount_pct"]])
hour_f = np.array([hour_fit_factor(h) for h in vouchers_df["issue_hour"]])
prov_f = np.array([PROVINCE_BASE_FACTOR[p] for p in vouchers_df["province"]])

noise = rng.normal(1.0, 0.12, size=N_VOUCHERS)
raw = seg_f * exp_f * disc_f * hour_f * prov_f * noise

# Chuan hoa de trung binh tong the roi vao khoang ~16-18% (thap, dung mo ta
# "conversion khong cao" trong de bai, nhung du bien do de phan tich theo
# tung dimension co y nghia - nhom toi uu co the len ~45-55%, nhom kem co
# the xuong duoi 5%).
TARGET_MEAN = 0.17
K = TARGET_MEAN / raw.mean()
redemption_prob = np.clip(raw * K, 0.01, 0.9)

redeemed = rng.random(N_VOUCHERS) < redemption_prob
vouchers_df["redeemed"] = redeemed.astype(int)

# neu redeem: sinh gio redeem (gan voi issue trong khoang expiry) va gia tri booking
redeem_hour = []
redeem_offset_days = []
booking_value_vnd = []
for i in range(N_VOUCHERS):
    if redeemed[i]:
        # thoi diem redeem thuong roi vao khung gio nhu cau thuc te (19-23h)
        # bat ke gio issue - vi khach chi dung voucher khi THUC SU can lai xe ho
        rh = int(rng.choice(np.arange(24), p=np.array([hour_fit_factor(h) for h in range(24)]) / np.sum([hour_fit_factor(h) for h in range(24)])))
        redeem_hour.append(rh)
        off = int(rng.integers(0, vouchers_df["expiry_days"].iat[i] + 1))
        redeem_offset_days.append(off)
        base_value = rng.normal(220000, 45000)
        disc = vouchers_df["discount_pct"].iat[i]
        booking_value_vnd.append(round(max(80000, base_value) * (1 - disc / 100), 0))
    else:
        redeem_hour.append(None)
        redeem_offset_days.append(None)
        booking_value_vnd.append(0)

vouchers_df["redeem_hour"] = redeem_hour
vouchers_df["redeem_offset_days"] = redeem_offset_days
vouchers_df["booking_value_vnd"] = booking_value_vnd

vouchers_df.to_csv(os.path.join(OUT_DIR, "vouchers.csv"), index=False)

print("Da sinh du lieu xong:")
print(f"  customers.csv : {len(customers_df):,} dong")
print(f"  vouchers.csv  : {len(vouchers_df):,} dong")
print(f"  Overall redemption rate: {vouchers_df['redeemed'].mean()*100:.1f}%")
