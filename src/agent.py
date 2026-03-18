import os
import json
import re
import html
from openai import OpenAI
from .config_loader import config
from .storage.sqlite_impl import SQLiteStorage

class NewsAgent:
    def __init__(self, storage=None):
        self.storage = storage or SQLiteStorage()
        self.setup_llm()
        self.ranking_prompt = self._load_prompt("ranking.txt")
        self.summarization_prompt = self._load_prompt("summarization.txt")
        
    def _safe_html(self, text):
        """Escape all HTML except for specific tags allowed by Telegram.
        
        Strategy: use a single re.sub pass to extract all tags, classify them
        as allowed or not, escape the rest, then restore allowed tags.
        """
        if not text:
            return ""

        # Pattern for <a> with a non-empty, valid href
        _VALID_HREF = re.compile(r'<a\s+href="(https?://[^"]+)"\s*>', re.IGNORECASE)
        # Pattern for ANY <a ...> tag (to catch malformed ones like <a href=""> or <a >)
        _ANY_A_OPEN = re.compile(r'<a(?:\s[^>]*)?>',  re.IGNORECASE)
        
        # Step 1: Replace malformed/empty-href <a> tags with nothing (strip them)
        def fix_a_tag(m):
            """Keep only well-formed <a href="http..."> tags."""
            if _VALID_HREF.fullmatch(m.group()):
                return m.group()  # valid, keep as-is for step 2
            return ""  # malformed – remove silently
        text = _ANY_A_OPEN.sub(fix_a_tag, text)

        # Step 2: Use a single-pass substitution.
        # Find every HTML-like token; decide whether to keep or escape it.
        ALLOWED = re.compile(
            r'(<b>|</b>|<i>|</i>|<pre>|</pre>|<code>|</code>|</a>'
            r'|<a\s+href="https?://[^"]+"\s*>)',
            re.IGNORECASE
        )
        ANY_TAG = re.compile(r'<[^>]+>', re.IGNORECASE)

        parts = []
        last = 0
        for m in ANY_TAG.finditer(text):
            # Escape plain text before this tag
            parts.append(html.escape(text[last:m.start()], quote=False))
            tag = m.group()
            if ALLOWED.fullmatch(tag):
                parts.append(tag)          # keep allowed tag verbatim
            else:
                parts.append(html.escape(tag, quote=False))  # escape unknown tags
            last = m.end()
        parts.append(html.escape(text[last:], quote=False))
        return "".join(parts)
        
    def setup_llm(self):
        api_key = config.get_env("LLM_API_KEY") or config.get_env("GEMINI_API_KEY")
        base_url = config.get("llm.base_url")
        if not api_key:
            print("Warning: LLM_API_KEY not found in environment.")
        
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.model_name = config.get("llm.model")
        print(f"DEBUG: NewsAgent using model: {self.model_name} at {base_url}")

    def _load_prompt(self, filename):
        path = os.path.join("prompts", filename)
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        return ""

    def heuristic_scoring(self, items):
        """Stage 1: Calculate hotness score for each article"""
        keywords = config.get("ranking.priority_keywords", [])
        scored_items = []
        
        for item in items:
            score = 0
            # Check for sent links deduplication (already handled by crawler logic usually, but extra safety)
            if self.storage.is_link_sent(item['url']):
                continue
                
            title_lower = item['title'].lower()
            for kw in keywords:
                if kw.lower() in title_lower:
                    score += 10
            
            # Simple bonus for sources mentioned in user request or high authority
            # For now, we'll keep it simple
            scored_items.append((score, item))
            
        # Select Top 30
        scored_items.sort(key=lambda x: x[0], reverse=True)
        return [item for score, item in scored_items[:30]]

    def ai_ranking_and_summarization(self, top_candidates):
        """Stage 2: Use LLM to pick final Top 10"""
        if not top_candidates:
            return []
            
        event_keys = self.storage.get_recent_event_keys(days=3)
        
        # Create a compact representation for LLM
        items_text = "\n".join([f"- {i}: {item['title']} (Nguồn: {item['source']})" 
                                for i, item in enumerate(top_candidates)])
        
        full_prompt = self.ranking_prompt\
            .replace("{{event_keys}}", ", ".join(event_keys) if event_keys else "Không có")\
            .replace("{{items_text}}", items_text)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": full_prompt}]
            )
            content = response.choices[0].message.content
            # Try to parse JSON list of indices
            try:
                # Find JSON block if LLM added text
                if "[" in content and "]" in content:
                    json_str = content[content.find("["):content.rfind("]")+1]
                    indices = json.loads(json_str)
                    selected_items = [top_candidates[i] for i in indices if 0 <= i < len(top_candidates)]
                    return selected_items[:10]
            except:
                pass
            return top_candidates[:10] # Fallback if parsing fails
        except Exception as e:
            print(f"LLM Ranking Error: {e}")
            return top_candidates[:10] # Fallback

    def process_daily_news(self):
        """Full pipeline for daily briefing"""
        # 1. Get items from buffer
        raw_items = self.storage.get_buffer_items(days=1)
        if not raw_items:
            return "Không có tin tức mới trong 24 giờ qua."
            
        # 2. Stage 1: Heuristic Filter
        candidates = self.heuristic_scoring(raw_items)
        if not candidates:
            return "Không tìm thấy tin tức nổi bật dựa trên tiêu chí lọc."
            
        # 3. Stage 2: AI Ranking
        print(f"DEBUG: Found {len(candidates)} candidates. Performing AI Ranking...")
        final_items = self.ai_ranking_and_summarization(candidates)
        
        # 4. Stage 3: AI Summaries
        final_briefing = []
        print(f"DEBUG: Summarizing {len(final_items)} selected items...")
        for item in final_items:
            summary = self.summarize_item(item)
            final_briefing.append(summary)
            # Record as sent
            self.storage.save_sent_link(item['url'])
            # Note: We should ideally extract and save event keys here too
            
        full_report = "<b>📅 BẢN TIN CÔNG NGHỆ HÀNG NGÀY</b>\n"
        full_report += f"<i>Ngày: {os.popen('date /t').read().strip()}</i>\n"
        full_report += "━━━━━━━━━━━━━━━━━━\n\n"
        full_report += "\n\n<pre>---</pre>\n\n".join(final_briefing)
        full_report += "\n\n━━━━━━━━━━━━━━━━━━\n"
        full_report += "<i>Chúc bạn một ngày làm việc hiệu quả!</i>"
        
        self.storage.save_briefing(full_report, "daily")
        return full_report

    def summarize_item(self, item):
        prompt = self.summarization_prompt\
            .replace("{{title}}", item['title'])\
            .replace("{{content}}", item['snippet'])\
            .replace("{{source}}", item['source'])\
            .replace("{{link}}", item['url'])
            
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}]
            )
            text = response.choices[0].message.content
            # Sanitize HTML using robust escape-and-restore method
            return self._safe_html(text)
        except Exception as e:
            print(f"DEBUG: LLM Summarization Error for '{item['title']}': {e}")
            return f"{item['title']}\n({item['source']})\nLink: {item['url']}\n(Lỗi tóm tắt: {e})"

    def search_and_synthesize(self, topic):
        """Interactive search feature"""
        # 1. For interactive, we might need a real-time search or use buffer
        # User requested 1 week search. Our buffer has 7 days.
        items = self.storage.get_buffer_items(days=7)
        relevant_items = [i for i in items if topic.lower() in i['title'].lower()]
        
        if not relevant_items:
            return f"Xin lỗi, tôi không tìm thấy tin tức nào về '{topic}' trong 7 ngày qua."
            
        # 2. Synthesis via LLM
        # Use a simplified synthesis prompt
        summary_input = "\n".join([f"- {i['title']} ({i['source']})" for i in relevant_items[:15]])
        source_links = "\n".join([f"- {i['title']}: {i['url']}" for i in relevant_items[:5]]) # Top 5 links for brevity
        
        prompt = (
            f"Hãy tổng hợp các tin tức sau đây về chủ đề <b>'{topic}'</b> thành một bản tin chi tiết khoảng 10-15 dòng bằng tiếng Việt.\n\n"
            f"Phong cách chuyên nghiệp, Highlights. Sử dụng thẻ <b> để nhấn mạnh ý chính. "
            f"Cuối bản tin hãy ghi <b>Nguồn tin tham khảo:</b> và liệt kê các link bằng thẻ <a>.\n\n"
            f"Danh sách tin:\n{summary_input}\n\n"
            f"Danh sách Link:\n{source_links}"
        )
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}]
            )
            result = response.choices[0].message.content
            # Sanitize HTML for Telegram
            clean_result = self._safe_html(result)
            self.storage.save_briefing(clean_result, f"search_{topic}")
            return clean_result
        except Exception as e:
            print(f"DEBUG: LLM Synthesis Error for topic '{topic}': {e}")
            return f"Lỗi xử lý AI: {e}"
