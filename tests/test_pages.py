# -*- coding: utf-8 -*-
"""单文件 HTML 页面自检：自足、可离线打开、结构完整。"""
from __future__ import annotations

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class _Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.external: list[str] = []
        self.has_title = False
        self._in_title = False
        self.title = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        for key in ("src", "href"):
            val = (a.get(key) or "").strip()
            if val.startswith(("http://", "https://", "//")):
                self.external.append(val)
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


class SinglePageTests(unittest.TestCase):
    def pages(self):
        pages = sorted(ROOT.glob("*.html"))
        self.assertTrue(pages, "仓库里没有 HTML 页面")
        return pages

    def test_pages_are_self_contained_and_valid(self):
        for page in self.pages():
            text = page.read_text(encoding="utf-8")
            with self.subTest(page=page.name):
                self.assertTrue(text.lstrip().lower().startswith("<!doctype html>"))
                self.assertIn('charset="utf-8"'.lower(), text.lower())
                parser = _Collector()
                parser.feed(text)
                self.assertTrue(parser.title.strip(), "缺少 <title>")
                self.assertEqual(parser.external, [], "页面不应引用外部资源")
                dup = {i for i in parser.ids if parser.ids.count(i) > 1}
                self.assertEqual(dup, set(), "存在重复 id")
                self.assertIn("viewport", text, "缺少移动端 viewport")

    def test_readme_lists_every_page(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for page in self.pages():
            self.assertIn(page.name, readme, f"README 页面清单缺少 {page.name}")


if __name__ == "__main__":
    unittest.main()
