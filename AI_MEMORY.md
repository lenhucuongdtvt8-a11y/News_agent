# AI_MEMORY — AI News Agent

> ⚠️ Mọi AI PHẢI đọc file này TRƯỚC TIÊN. Cập nhật sau mỗi thay đổi lớn.
> Cập nhật lần cuối: 2026-03-18

---

## 1. BỐI CẢNH DỰ ÁN
### Tổng quan
Dự án AI News Agent tự động thu thập tin tức công nghệ từ hàng trăm nguồn (RSS/Web), thực hiện xếp hạng thông minh bằng AI (Ranking) và gửi bản tin tóm tắt cô đọng qua Telegram hàng ngày vào lúc 17:00.

### Stakeholders
| Bên | Vai trò |
|---|---|
| User | Nhận bản tin qua Telegram, yêu cầu tóm tắt chủ đề cụ thể qua bot |
| Admin | Quản lý cấu hình nguồn tin, API Keys và danh sách người nhận |

---

## 2. KIẾN TRÚC CỐT LÕI
```mermaid
graph TD
    A[Excel/RSS Sources] --> B[Crawler]
    B --> C[SQLite Storage]
    C --> D[News Agent AI]
    D --> E[Telegram Handler]
    E --> F[Users/Groups]
```

---

## 3. CÁC HẠNG MỤC ĐÃ HOÀN THÀNH
| # | Hạng mục | Ưu tiên | Trạng thái |
|---|---|---|---|
| 1 | Crawler (RSS & Web Heuristic) | 🔴 | ✅ |
| 2 | SQLite Storage (7-day buffer) | 🔴 | ✅ |
| 3 | AI Ranking (GPT-OSS 120B) | 🔴 | ✅ |
| 4 | Telegram Bot (Multi-user Broadcast) | 🔴 | ✅ |
| 5 | Professional HTML Layout | 🟡 | ✅ |
| 6 | Robust HTML Sanitization | 🔴 | ✅ |
| 7 | Topic Synthesis (/topic) | 🟡 | ✅ |

---

## 4. HỆ THỐNG / CÔNG NGHỆ HIỆN TẠI
- **Backend**: Python 3.11+
- **Database**: SQLite (7-day rolling data)
- **AI Model**: GPT-OSS 120B (OpenAI compatible SDK via NetMind)
- **Messaging**: Telegram Bot API (python-telegram-bot)
- **Deployment**: Local/Server console (python -m src.main)

---

## 5. CẤU HÌNH QUAN TRỌNG
- **Dữ liệu**: `data/news_agent.db`
- **Config**: `config/config.yml` (Keywords, Schedule)
- **Env**: `config/.env` (API Keys, Chat IDs)
- **Prompts**: `prompts/summarization.txt`, `prompts/ranking.txt`

---

## 6. QUYẾT ĐỊNH ĐÃ THỐNG NHẤT (KHÔNG PHÁ VỠ)
| # | Quyết định | Lý do |
|---|---|---|
| D1 | Tóm tắt 5-7 dòng | Đảm bảo trải nghiệm đọc nhanh, không lan man |
| D2 | 10 tin/bản tin | Số lượng vừa đủ để bao quát công nghệ trong ngày |
| D3 | Định dạng HTML | Hiển thị đẹp hơn trên Telegram (in đậm, link ẩn) |
| D4 | Rolling Buffer 7 ngày | Tiết kiệm ổ đĩa nhưng đủ dữ liệu để tìm kiếm chủ đề |
| D5 | Strict Sanitization | Tránh lỗi parsing Telegram khi nội dung có ký tự kỹ thuật (`<`, `>`) |

---

## 7. TÀI LIỆU THAM KHẢO
| File | Mô tả |
|---|---|
| `HUONG_DAN_AP_DUNG_MEMORY_BANK_CHO_DU_AN_KHAC.md` | Hướng dẫn chuẩn về hệ thống Memory Bank này |
| `walkthrough.md` | Hướng dẫn triển khai và vận hành hệ thống |

---

## 8. LƯU Ý CHO AI
- Luôn sử dụng tiếng Việt chuyên nghiệp, súc tích khi tương tác.
- Khi sửa code liên quan đến gửi tin, PHẢI dùng hàm `_safe_html` của `NewsAgent` để lọc nội dung.
- Không tự ý thay đổi số lượng tin mặc định (10) hoặc model (120B) trừ khi user yêu cầu.
