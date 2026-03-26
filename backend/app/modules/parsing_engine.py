from collections import Counter
import re

from app.utils.text_utils import iter_lines_with_numbers


_SQL_KEYWORDS = {"select", "union", "drop", "insert", "delete", "update", "where", "from"}


def parse_content(content: str) -> dict:
    lines = iter_lines_with_numbers(content)
    words = re.findall(r"[A-Za-z0-9_]+", content.lower())
    word_counter = Counter(words)

    sql_hits = sum(word_counter.get(keyword, 0) for keyword in _SQL_KEYWORDS)

    return {
        "lines": lines,
        "line_count": len(lines),
        "word_count": len(words),
        "top_terms": word_counter.most_common(10),
        "sql_keyword_hits": sql_hits,
    }
