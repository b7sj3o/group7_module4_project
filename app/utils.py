import hashlib
import html
import re


def clean_html(text: str) -> str:
    """'<p>Новина &amp; ще</p>' -> 'Новина & ще'"""
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def content_hash(title: str) -> str:
    """Однаковий заголовок з різних джерел (регістр, пробіли, лапки) -> однаковий хеш."""
    normalized = re.sub(r"[^\w]+", " ", title.lower()).strip()
    return hashlib.sha256(normalized.encode()).hexdigest()
