# Hướng dẫn: Áp dụng AI Memory Bank vào bất kỳ dự án nào

> **Mục tiêu:** Thiết lập hệ thống "bộ nhớ cố định" giúp AI làm việc nhất quán xuyên suốt dự án  
> **Áp dụng cho:** Mọi dự án có tài liệu kỹ thuật, phân tích, thiết kế hệ thống

---

## Tổng quan hệ thống

Hệ thống gồm **3 thành phần cố định**, nhưng **nội dung** thay đổi tùy dự án:

```
📁 thư-mục-dự-án/
├── 📄 AI_MEMORY.md              ← Bộ nhớ — tùy chỉnh theo dự án
├── 📄 .ai-rules                 ← Luật — tùy chỉnh theo dự án
└── 📁 .agents/workflows/
    └── 📄 sync-memory.md        ← Workflow — giữ cấu trúc, đổi nội dung
```

---

## Bước 1: Phân tích dự án trước khi bắt đầu

Trước khi viết bất kỳ file nào, hãy trả lời các câu hỏi sau:

| Câu hỏi | Ví dụ (TMF931) | Dự án của bạn |
|---|---|---|
| Dự án làm gì? | Mapping chuẩn TMF931 vào hệ thống Viettel | ? |
| Ai là người dùng hệ thống? | Developer, Channel Partner, Operator | ? |
| Đâu là kiến trúc cốt lõi? | 3 tầng: B2B → TMF931 → Network API | ? |
| Những gì cần theo dõi tiến độ? | 16 endpoint TMF931 | ? |
| Quyết định thiết kế nào không được phá vỡ? | Không sửa endpoint cũ, dùng OAuth2 | ? |
| File tài liệu nào là nguồn sự thật? | OAS YAML, Postman Collection | ? |

> [!TIP]
> Dành 15 phút trả lời các câu trên trước — `AI_MEMORY.md` sẽ viết nhanh hơn nhiều.

---

## Bước 2: Tạo `AI_MEMORY.md`

Đây là file **quan trọng nhất**. Copy template dưới đây và điền vào.

### Template chung

```markdown
# AI_MEMORY — Dự án [Tên dự án]

> ⚠️ Mọi AI PHẢI đọc file này TRƯỚC TIÊN. Cập nhật sau mỗi thay đổi lớn.
> Cập nhật lần cuối: [ngày]

---

## 1. BỐI CẢNH DỰ ÁN
### Tổng quan
[Mô tả ngắn gọn dự án là gì, làm gì, cho ai]

### Stakeholders
| Bên | Vai trò |
|---|---|
| [Bên 1] | [Mô tả] |

---

## 2. KIẾN TRÚC CỐT LÕI
[Diagram ASCII hoặc Mermaid + giải thích]

---

## 3. CÁC HẠNG MỤC CẦN THỰC HIỆN
| # | Hạng mục | Ưu tiên | Trạng thái |
|---|---|---|---|
| 1 | [Hạng mục] | 🔴/🟡/🟢 | ⬜/📋/🔨/✅ |

---

## 4. HỆ THỐNG / CÔNG NGHỆ HIỆN TẠI
[Stack, URL, API hiện có, thông tin kỹ thuật]

---

## 5. PHÂN TÍCH / MAPPING ĐÃ HOÀN THÀNH
[Ghi nhận kết quả đã làm, tránh làm lại]

---

## 6. THIẾT KẾ ĐỀ XUẤT
[Kiến trúc, diagram, schema đề xuất]

---

## 7. QUYẾT ĐỊNH ĐÃ THỐNG NHẤT (KHÔNG PHÁ VỠ)
| # | Quyết định | Lý do |
|---|---|---|
| D1 | [Quyết định] | [Lý do] |

---

## 8. TÀI LIỆU THAM KHẢO
| File | Mô tả |
|---|---|
| [file.md] | [Mô tả] |

---

## 9. BẢNG TIẾN ĐỘ
| Hạng mục | Phân tích | Thiết kế | Triển khai | Kiểm thử |
|---|---|---|---|---|
| [Item 1] | ⬜ | ⬜ | ⬜ | ⬜ |

---

## 10. LƯU Ý CHO AI
[Hướng dẫn cụ thể AI cần làm gì khi gặp các tình huống đặc thù]
```

### Mức độ chi tiết cần có

| Kích thước dự án | Mức độ AI_MEMORY |
|---|---|
| 1-2 người, < 1 tháng | Mục 1, 3, 7, 9 là đủ |
| 3-5 người, 1-3 tháng | Đủ 10 mục, mỗi mục ngắn gọn |
| Team lớn, > 3 tháng | Đủ 10 mục chi tiết + file riêng cho từng module |

---

## Bước 3: Tạo `.ai-rules`

Rules cần **cụ thể** cho dự án của bạn. Giữ lại 3 quy tắc bất biến, tùy chỉnh phần còn lại:

```markdown
# .ai-rules

## QUY TẮC BẤT BIẾN (Giữ nguyên cho mọi dự án)

### 1. ĐỌC AI_MEMORY TRƯỚC
Luôn đọc AI_MEMORY.md trước khi làm bất cứ điều gì.

### 2. CẬP NHẬT SAU KHI LÀM XONG
Cập nhật AI_MEMORY.md khi hoàn thành hạng mục quan trọng.

### 3. KHÔNG TỰ ĐỔI KIẾN TRÚC
Hỏi người dùng trước khi thay đổi quyết định trong Mục 7.

---

## QUY TẮC RIÊNG CỦA DỰ ÁN (Tùy chỉnh)

### 4. NAMING CONVENTION
[Quy ước đặt tên file/class/function của dự án bạn]

### 5. NGÔN NGỮ & FORMAT
[Tiếng gì, dùng framework gì, format code thế nào]

### 6. LUỒNG PHÁT TRIỂN
[Git flow, branch naming, review process, v.v.]
```

> [!IMPORTANT]
> Rules phải **có thể kiểm tra được** — tránh viết chung chung như "viết code chất lượng cao". Hãy viết cụ thể như "mọi function phải có docstring", "tên file theo snake_case".

---

## Bước 4: Tạo workflow `/sync-memory`

Tạo file `.agents/workflows/sync-memory.md`. Giữ nguyên cấu trúc 5 bước, **chỉ thay đổi tên file và mục cần cập nhật**:

```markdown
---
description: Đồng bộ bộ nhớ dự án [Tên dự án]
---

## Các bước thực hiện

1. Đọc AI_MEMORY.md hiện tại
2. Quét file mới trong thư mục dự án (mở rộng .md / .py / .ts tùy dự án)
3. Đọc file mới tạo từ lần sync trước
4. Cập nhật:
   - Bảng tiến độ (Mục 9)
   - Quyết định mới (Mục 7)
   - Tài liệu mới (Mục 8)
   - Ngày cập nhật
5. Báo cáo những gì đã thay đổi
```

---

## Bước 5: Kiểm tra hệ thống hoạt động

Sau khi tạo xong 3 file, thử ngay:

```
1. Mở chat AI mới (không có lịch sử)
2. Gửi: "Đọc AI_MEMORY.md và tóm tắt dự án cho tôi"
3. Kỳ vọng: AI tóm tắt đúng bối cảnh, kiến trúc, tiến độ
4. Nếu AI tóm tắt sai → bổ sung thêm vào AI_MEMORY.md
```

---

## Ví dụ áp dụng cho các loại dự án phổ biến

### Dự án API / Backend

**AI_MEMORY.md tập trung vào:**
- Danh sách endpoint + trạng thái
- ERD / Schema database
- Authentication flow
- Quyết định: REST vs GraphQL, ORM nào, caching strategy

**Bảng tiến độ ví dụ:**
```
| Endpoint | Design | Code | Unit Test | Docs |
|---|---|---|---|---|
| POST /users | ✅ | ✅ | ⬜ | ⬜ |
| GET /users/{id} | ✅ | 🔨 | ⬜ | ⬜ |
```

---

### Dự án Frontend / UI

**AI_MEMORY.md tập trung vào:**
- Design system (màu sắc, font, spacing)
- Component library và trạng thái
- Routing structure
- Quyết định: framework, state management, CSS approach

**Bảng tiến độ ví dụ:**
```
| Component | Design | Build | Storybook | Responsive |
|---|---|---|---|---|
| Button | ✅ | ✅ | ⬜ | ✅ |
| Modal | 📋 | ⬜ | ⬜ | ⬜ |
```

---

### Dự án phân tích / tài liệu (như TMF931)

**AI_MEMORY.md tập trung vào:**
- Danh sách hạng mục cần phân tích
- Kết quả phân tích đã có
- Quyết định thiết kế / mapping đã thống nhất
- Nguồn tài liệu gốc

**Bảng tiến độ ví dụ:**
```
| Hạng mục | Phân tích | Mapping | Hướng dẫn | Tài liệu |
|---|---|---|---|---|
| API đăng ký | ✅ | ✅ | ✅ | ✅ |
| API tìm kiếm | 📋 | ⬜ | ⬜ | ⬜ |
```

---

### Dự án Data / ML

**AI_MEMORY.md tập trung vào:**
- Data sources và schema
- Pipeline stages + trạng thái
- Model versions và performance
- Quyết định: algorithm, feature engineering, evaluation metric

---

## Những lỗi phổ biến khi thiết lập

| Lỗi | Hậu quả | Cách tránh |
|---|---|---|
| AI_MEMORY.md quá dài (>500 dòng) | AI đọc nhưng không nhớ đủ | Giữ < 300 dòng, chi tiết để vào file riêng |
| Rules quá chung chung | AI không thực hiện được | Viết rule cụ thể, có thể kiểm tra |
| Không sync sau khi làm xong | AI_MEMORY lỗi thời | Gõ /sync-memory cuối mỗi phiên |
| Viết AI_MEMORY một lần rồi thôi | Bộ nhớ không phản ánh thực tế | Xem như tài liệu "sống" — cập nhật liên tục |
| AI_MEMORY và code thực tế khác nhau | AI đưa ra tư vấn sai | Mỗi quyết định đổi phải cập nhật ngay |

---

## Checklist thiết lập hoàn chỉnh

```
[ ] Đã trả lời 6 câu hỏi phân tích dự án (Bước 1)
[ ] Đã tạo AI_MEMORY.md với đủ 10 mục (hoặc subset phù hợp)
[ ] Đã điền nội dung thực tế vào AI_MEMORY.md (không để trống)
[ ] Đã tạo .ai-rules với 3 quy tắc bất biến + quy tắc dự án riêng
[ ] Đã tạo .agents/workflows/sync-memory.md
[ ] Đã kiểm tra bằng chat AI mới (Bước 5)
[ ] Đã chia sẻ với team và nhờ họ đọc HUONG_DAN_AI_MEMORY_BANK.md
```

---

> **Nguyên tắc vàng:** Một AI_MEMORY.md tốt là một AI mới không cần hỏi bạn câu nào về bối cảnh dự án mà vẫn làm được việc ngay.
