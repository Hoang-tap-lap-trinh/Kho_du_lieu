"""SQL Model: Thực thi truy vấn SQL tương tác an toàn trên kho hoặc nguồn."""
from __future__ import annotations

import re
from mvc.models.base import dw_engine, query_records, src_engine


def _strip_leading_comments(sql: str) -> str:
    """Loại bỏ các dòng comment (-- hoặc /* ... */) ở đầu câu lệnh SQL trước khi kiểm tra."""
    s = sql.lstrip()
    while True:
        if s.startswith("--"):
            nl = s.find("\n")
            s = "" if nl == -1 else s[nl + 1:].lstrip()
        elif s.startswith("/*"):
            end = s.find("*/")
            if end == -1:
                break
            s = s[end + 2:].lstrip()
        else:
            break
    return s


def run_custom_query(db_choice: str, sql_stmt: str) -> dict:
    """Thực thi câu truy vấn đọc an toàn (SELECT, WITH, SHOW, DESC, EXPLAIN)."""
    sql_clean = _strip_leading_comments(sql_stmt).strip().rstrip(";").strip()
    if not sql_clean:
        raise ValueError("Câu lệnh SQL đang trống.")

    upper = sql_clean.upper()
    if not upper.startswith(("SELECT", "SHOW", "DESC", "EXPLAIN", "WITH")):
        raise ValueError("Chỉ cho phép thực thi câu lệnh truy vấn đọc (SELECT / WITH / SHOW / DESC / EXPLAIN).")

    if ";" in sql_clean or re.search(r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|TRUNCATE|CREATE|REPLACE|INTO\s+OUTFILE)\b", upper):
        raise ValueError("Không cho phép thực thi nhiều câu lệnh hoặc từ khóa ghi/xóa dữ liệu.")

    eng = dw_engine if db_choice == "dw" else src_engine
    rows = query_records(eng, sql_clean)
    return {
        "rows": rows[:500],
        "total_returned": len(rows),
    }

