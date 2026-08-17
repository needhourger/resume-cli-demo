import pytest

from resume_cli.llm.json_parser import (
    clean_and_parse_json,
)
from resume_cli.utils.exceptions import JSONParseError


def test_standard_json_parsing():
    raw = '{"name": "张三", "skills": ["Python", "Golang"]}'
    res = clean_and_parse_json(raw)
    assert res["name"] == "张三"
    assert res["skills"] == ["Python", "Golang"]


def test_markdown_code_block_extraction():
    raw = """这是一些前置分析说明：
```json
{
  "name": "李四",
  "phone": "13912345678",
  "education": []
}
```
以上是提取结果。"""
    res = clean_and_parse_json(raw)
    assert res["name"] == "李四"
    assert res["phone"] == "13912345678"


def test_trailing_comma_repair():
    raw = """
    {
      "name": "王五",
      "skills": ["Docker", "Kubernetes",],
      "city": "上海",
    }
    """
    res = clean_and_parse_json(raw)
    assert res["name"] == "王五"
    assert res["skills"] == ["Docker", "Kubernetes"]
    assert res["city"] == "上海"


def test_empty_content_error():
    with pytest.raises(JSONParseError):
        clean_and_parse_json("")

    with pytest.raises(JSONParseError):
        clean_and_parse_json("   ")


def test_malformed_unrecoverable_json():
    with pytest.raises(JSONParseError):
        clean_and_parse_json("这完全不是一个 JSON 格式的字符串。")
