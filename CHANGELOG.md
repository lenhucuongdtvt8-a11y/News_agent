# Changelog

All notable changes to this project will be documented in this file.

---

## [Unreleased] - 2026-03-18

### Fixed

#### `src/agent.py` — Rewrite `_safe_html` (Fix Telegram 400 Bad Request)

**Bug:** Hàm cũ dùng `re.finditer` trên text gốc nhưng `.replace()` trên `processed_text` đã bị chỉnh sửa. Khi có hai tag giống nhau hoặc LLM sinh ra `<a href="">` (href rỗng), placeholder không khớp được → tag bị `html.escape()` làm hỏng → Telegram từ chối với lỗi:
```
Can't parse entities: empty attribute name in the tag "a" at byte offset 737
```

**Fix:** Viết lại bằng single-pass regex scan:
- Duyệt toàn bộ HTML-like token một lần duy nhất.
- Tag hợp lệ (`<b>`, `<i>`, `<pre>`, `<code>`, `<a href="https://...">`, các thẻ đóng tương ứng) được giữ nguyên.
- Tag `<a>` malformed (href rỗng hoặc không có href) bị loại bỏ.
- Phần text còn lại được `html.escape()` đúng cách.

---

#### `src/telegram_handler.py` — Fix `send_long_message` (HTML tag split)

**Bug:** Split message theo byte thô `text[i:i+4000]` có thể cắt đứt giữa `<a href="...">` hoặc tag HTML khác → chunk bị lỗi parse.

**Fix:** Split theo **dòng** (`\n`) — gom dòng cho đến gần chunk limit rồi mới chốt chunk mới, đảm bảo không bao giờ cắt giữa một HTML tag.
