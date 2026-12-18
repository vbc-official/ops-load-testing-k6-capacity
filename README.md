# Kiểm thử chịu tải hệ thống bằng k6 và xác định ngưỡng nghẽn cổ chai

> **Nhóm chuyên môn:** Hạ tầng Cloud, VPS, DevOps & SecOps | **Kho độc lập:** `vbc-official/ops-load-testing-k6-capacity` | **Giấy phép:** MIT

Thiết kế kịch bản kiểm thử hiệu năng và chịu tải (Load, Stress, Spike Testing) bằng Grafana k6 trên môi trường Staging tương đương Production, đo lường chính xác RPS, độ trễ p95/p99, tỷ lệ lỗi và xác định điểm nghẽn ở CPU, DB Pool hay Bandwidth.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Kiểm thử chịu tải hệ thống bằng k6 và xác định ngưỡng nghẽn cổ chai** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Chuẩn bị chạy chiến dịch Flash Sale, livestream, sự kiện tuyển sinh hoặc ra mắt sản phẩm dự kiến lượng truy cập tăng gấp 5-10 lần.
- Vừa nâng cấp kiến trúc hoặc tối ưu database và muốn đo đạc định lượng xem hệ thống chịu được tối đa bao nhiêu người dùng đồng thời (CCU).
- Cần xác định trước ngưỡng gãy (Breaking Point) để cấu hình Auto-scaling hoặc nâng cấp VPS kịp thời.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `ops-load-testing-k6-capacity` để thực hiện: Kiểm thử chịu tải hệ thống bằng k6 và xác định ngưỡng nghẽn cổ chai."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Kiểm thử chịu tải hệ thống bằng k6 và xác định ngưỡng nghẽn cổ chai."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Kiểm thử chịu tải hệ thống bằng k6 và xác định ngưỡng nghẽn cổ chai."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Grafana k6 Load Testing Methodology (Smoke, Average-Load, Stress, Spike, Soak Testing).
- Đo lường theo phân vị (Percentiles: p95, p99) thay vì giá trị trung bình (Average) để phản ánh đúng trải nghiệm người dùng.
- Quy tắc An toàn Kiểm thử tải: Chỉ bắn tải vào môi trường Staging/Test độc lập hoặc có kế hoạch cô lập rõ ràng, tránh tự gây DDoS cho hệ thống thật.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Mục tiêu hiệu năng (SLO)** | Số lượng người dùng đồng thời (VUs) hoặc RPS kỳ vọng, ngưỡng độ trễ p95 (ví dụ < 500ms) và tỷ lệ lỗi (< 1%). |
| **Luồng nghiệp vụ trọng yếu** | Các kịch bản thật của người dùng (ví dụ: Trang chủ -> Xem chi tiết -> Đăng nhập -> Thêm giỏ -> Đặt hàng). |
| **Môi trường Staging tương ứng** | URL Staging, dữ liệu giả lập đủ lớn tương đương Production và tài khoản test. |
| **Hệ thống giám sát đi kèm** | Grafana/Prometheus/htop để quan sát CPU, RAM, DB Connections trong lúc bắn tải. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Mục tiêu hiệu năng (SLO)": "<Số lượng người dùng đồng thời (VUs) hoặc RPS kỳ >",
  "Luồng nghiệp vụ trọng yếu": "<Các kịch bản thật của người dùng (ví dụ: Trang c>",
  "Môi trường Staging tương ứng": "<URL Staging, dữ liệu giả lập đủ lớn tương đương >",
  "Hệ thống giám sát đi kèm": "<Grafana/Prometheus/htop để quan sát CPU, RAM, DB>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Xác định các kịch bản người dùng thật và tỷ trọng lưu lượng
  - Phân tích log truy cập thực tế để chia tỷ trọng kịch bản (ví dụ 70% người dùng chỉ đọc/duyệt, 20% tìm kiếm/lọc, 10% đăng nhập và tạo đơn hàng).
  - Chuẩn bị dữ liệu test đa dạng (nhiều user, nhiều ID sản phẩm) bằng SharedArray trong k6 để tránh kết quả bị sai lệch do 100% request trúng cache cùng một ID.

### Bước 2: Viết kịch bản k6 với Stages, Checks và Thresholds
  - Viết file script.js bằng k6: mô phỏng thời gian đọc của người dùng (sleep(1..3)), dùng check() xác minh status 200 và cấu trúc JSON trả về hợp lệ.
  - Khai báo thresholds chặt chẽ (ví dụ http_req_failed: ['rate<0.01'], http_req_duration: ['p(95)<500']) để k6 tự động đánh giá Pass/Fail.

### Bước 3: Chạy tuần tự Smoke Test -> Load Test -> Stress Test
  - Bắt đầu bằng Smoke Test (1-5 VUs trong 1 phút) để chắc chắn script không có lỗi logic.
  - Tăng dần sang Average-Load Test (tải mục tiêu) và Stress Test (tăng bậc thang đến khi p95 tăng vọt hoặc xuất hiện lỗi 5xx) để tìm giới hạn tối đa của hệ thống.

### Bước 4: Đối chiếu biểu đồ k6 với tài nguyên hệ thống để tìm cổ chai
  - Nếu CPU app 100% -> nghẽn ở xử lý code/worker (cần thêm worker/scale ngang hoặc tối ưu code); nếu CPU app thấp nhưng độ trễ cao -> kiểm tra DB Connection Pool hoặc truy vấn chậm.
  - Kiểm tra giới hạn file descriptor (ulimit -n), Nginx worker_connections và băng thông mạng xem có bị chạm trần hay không.

### Bước 5: Lập báo cáo năng lực chịu tải và đề xuất tối ưu
  - Ghi nhận rõ ngưỡng RPS tối đa an toàn, p95/p99 tại ngưỡng đó và điểm nghẽn đầu tiên xuất hiện.
  - Đề xuất các hành động khắc phục (thêm index, bật cache Redis, tăng DB pool, nâng cấp CPU) và chạy lại k6 để kiểm chứng mức cải thiện.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Quy tắc Mô phỏng thực tế: Luôn dùng sleep() (think time) và dữ liệu đầu vào ngẫu nhiên trong k6; bắn dồn dập không nghỉ vào 1 URL tĩnh chỉ đo được tốc độ cache chứ không đo được tải ứng dụng thật.
- Luôn đặt ngưỡng Pass/Fail bằng p95 hoặc p99, không bao giờ chỉ nhìn vào Average Latency.
- Chú ý tắt/điều chỉnh Rate Limit trên môi trường Staging khi chạy k6 từ một IP duy nhất, hoặc chạy kiểm thử từ IP được whitelist.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Chạy k6 bắn trực tiếp vào môi trường Production vào giờ hành chính làm sập dịch vụ thật hoặc tạo hàng nghìn đơn hàng rác vào database.
- [!] Quên kiểm tra nội dung response trong k6: server trả về HTTP 200 kèm trang lỗi hoặc JSON rỗng nhưng k6 vẫn báo 0% lỗi nếu không viết check().
- [!] Chạy k6 trên chính VPS đang bị kiểm thử khiến tiến trình k6 tranh giành CPU/RAM với ứng dụng.

### Checklist đầu ra bắt buộc
- [ ] Bộ kịch bản kiểm thử k6 (Smoke, Load, Stress) có checks và thresholds rõ ràng.
- [ ] Báo cáo kết quả đo (RPS, VUs tối đa, p95/p99 latency, tỷ lệ lỗi).
- [ ] Phân tích xác định nút thắt cổ chai (CPU, RAM, DB Pool, Slow Query, Network).
- [ ] Danh sách khuyến nghị tối ưu hoặc nâng cấp hạ tầng kèm kết quả đo lại sau tối ưu.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/ops-load-testing-k6-capacity.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\ops-load-testing-k6-capacity` (Windows) hoặc `~/.gemini/config/plugins/ops-load-testing-k6-capacity` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/ops-load-testing-k6-capacity/` vào `.agents/skills/ops-load-testing-k6-capacity` hoặc `.claude/skills/ops-load-testing-k6-capacity`.

### Cấu trúc tệp trong Repository
```text
ops-load-testing-k6-capacity/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/ops-load-testing-k6-capacity/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
