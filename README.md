# Voucher / Promotion Conversion Optimization (Portfolio Project)

**SQL + Python analysis to diagnose and fix low voucher conversion for a designated-driver service** — customer segment targeting, expiry duration, discount value, push timing, and province-level allocation.

> ⚠️ **Toàn bộ dữ liệu trong repo này là dữ liệu GIẢ LẬP (synthetic)**, sinh ngẫu nhiên bằng `scripts/generate_data.py` (có seed cố định để tái lập được). Dữ liệu **không** đến từ, và không đại diện cho, bất kỳ công ty hay hệ thống thực tế nào. Bối cảnh nghiệp vụ (dịch vụ lái xe hộ / designated driver) được chọn vì gần với lĩnh vực Marketing Data Analytics mà tác giả đang theo đuổi.

## Tác giả

**Trần Thị Cẩm Loan** — Marketing Data Analyst · [LinkedIn](https://www.linkedin.com/in/cloan02/)

## Bài toán

Bộ phận Marketing của một dịch vụ lái xe hộ đang push voucher **rộng rãi, đồng đều** cho toàn bộ khách hàng — không phân biệt segment, thời hạn/giá trị voucher ngẫu nhiên, khung giờ push không cân nhắc nhu cầu thực tế, phân bổ theo tỉnh thành không xét hiệu quả. Kết quả: **số lượng voucher phát ra lớn nhưng tỷ lệ chuyển đổi (redemption rate) không cao (~17%)**.

Project phân tích 5 chiều để trả lời: **nên set up lại tệp khách hàng nhận, thời hạn, giá trị voucher, khung giờ và tỉnh thành push như thế nào để tăng chuyển đổi?**

## Kết quả nổi bật

Trên bộ dữ liệu giả lập (12,000 khách hàng, 60,000 voucher đã push trong năm 2025, redemption rate tổng thể 17.0%):

- **Segment**: `Active` chuyển đổi 29.7% — gấp **6.5 lần** `Lapsed` (4.6%). `Lapsed` vẫn đang nhận ~1/4 tổng số voucher dù gần như không chuyển đổi.
- **Thời hạn voucher**: đường cong hình chuông, đỉnh ở **7 ngày** (23.7%) — quá ngắn (2 ngày: 10.5%) hoặc quá dài (21 ngày: 12.1%) đều kém.
- **Giá trị giảm giá**: hiệu quả biên từ 30% → 50% chỉ +0.6 điểm % — gần bão hòa; **30%** là điểm cân bằng hợp lý.
- **Khung giờ push**: push đúng khung giờ nhu cầu thực tế (17h-23h) đạt 25.2%, **gần gấp đôi** so với push ban ngày (12.9%) — dù ban ngày lại đang là khung giờ được push **nhiều nhất** (~50% tổng số voucher). Đây là phát hiện có tác động lớn nhất.
- **Tỉnh thành**: TP.HCM (18.2%) và Hà Nội (17.7%) chuyển đổi tốt hơn Cần Thơ (12.4%) khá rõ.
- **Backtest combo đề xuất** (Active/New + expiry 5-10 ngày + discount ≥20% + push 17h-23h + TP.HCM/Hà Nội): nhóm voucher tình cờ khớp cả 5 tiêu chí đạt **55.1%** redemption — gấp **3.5 lần** phần còn lại (15.9%), nhưng hiện chỉ chiếm **2.7%** tổng số voucher đã push.

Xem đầy đủ phân tích, biểu đồ và diễn giải trong [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb).

| Segment | Thời hạn voucher |
|---|---|
| ![segment](charts/01_redemption_by_segment.png) | ![expiry](charts/02_redemption_by_expiry.png) |

| Giá trị giảm giá | Khung giờ push |
|---|---|
| ![discount](charts/03_redemption_by_discount.png) | ![hour](charts/04_redemption_by_push_hour.png) |

| Tỉnh thành | Backtest combo đề xuất |
|---|---|
| ![province](charts/05_redemption_by_province.png) | ![combo](charts/06_combo_backtest.png) |

## Cấu trúc thư mục

```
voucher-conversion-optimization/
├── data/                        # CSV nguồn + vouchers.db (SQLite, sinh ra khi chạy script)
│   ├── customers.csv
│   └── vouchers.csv
├── scripts/
│   ├── generate_data.py         # sinh dữ liệu giả lập (có seed, tái lập được)
│   └── build_db.py              # nạp CSV vào SQLite
├── sql/
│   ├── 01_redemption_by_segment.sql
│   ├── 02_redemption_by_expiry.sql
│   ├── 03_redemption_by_discount_value.sql
│   ├── 04_redemption_by_push_hour.sql
│   ├── 05_redemption_by_province.sql
│   └── 06_recommended_combo_backtest.sql
├── notebooks/
│   └── analysis.ipynb           # phân tích + biểu đồ + diễn giải insight
├── charts/                      # biểu đồ PNG xuất ra từ notebook
├── requirements.txt
└── README.md
```

## Cách chạy lại project

```bash
pip install -r requirements.txt
python scripts/generate_data.py   # sinh dữ liệu giả lập (~5-10 giây)
python scripts/build_db.py        # nạp vào SQLite
jupyter notebook notebooks/analysis.ipynb
```

## Tech stack & kỹ năng thể hiện

- **SQL**: CTE, window function (`LAG`), `CASE WHEN` để tạo dimension, conditional aggregation, subgroup analysis (backtest combo).
- **Python**: pandas, matplotlib.
- **Phân tích nghiệp vụ**: phân khúc khách hàng, thiết kế thử nghiệm khuyến mãi (segment × thời hạn × giá trị × thời điểm × địa lý), chuyển insight thành đề xuất hành động có thể triển khai ngay.
- **Phương pháp**: thay vì suy diễn/mô phỏng lại, dùng **subgroup analysis** (cắt lát trực tiếp trên dữ liệu thực tế) để định lượng tác động tiềm năng — cách tiếp cận bảo thủ, dễ bảo vệ khi trình bày với stakeholder.

## Giới hạn & hướng mở rộng

- Dữ liệu giả lập nên các con số chỉ mang tính minh họa phương pháp, không phải kết quả kinh doanh thật.
- Có thể mở rộng: A/B test thực tế trên combo đề xuất trước khi triển khai đại trà, phân tích thêm theo channel (Push notification/SMS/Zalo OA), mô hình dự đoán xác suất redeem theo từng khách hàng (propensity model).
