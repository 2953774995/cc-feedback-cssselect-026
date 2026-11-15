#!/usr/bin/env python3
"""选择器批量编译验收探针。

契约：
  from cssselect.batch import compile_many
  res = compile_many(["div a", "td:nth-child(2)", "a["])
  res.xpaths   {选择器: XPath 字符串}（只收编译成功的）
  res.errors   {选择器: 错误信息}（只收编译失败的）
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
FAIL = 0


def probe(code, desc, fn):
    global FAIL
    try:
        fn()
        print(f"[PASS] {code} {desc}")
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] {code} {desc}\n        {type(exc).__name__}: {exc}")
        FAIL += 1


def main():
    try:
        from cssselect.batch import compile_many  # noqa: F401
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] P0 导入 cssselect.batch 失败：{type(exc).__name__}: {exc}")
        print("-" * 60)
        print("探针汇总：0/4 通过")
        return 1

    def p1():
        res = compile_many(["div a"])
        assert "div a" in res.xpaths and res.errors == {}, res

    def p2():
        res = compile_many(["a["])
        assert "a[" in res.errors and "a[" not in res.xpaths, res

    def p3():
        res = compile_many(["div a", "td:nth-child(2)"])
        assert len(res.xpaths) == 2, res.xpaths

    def p4():
        from cssselect import GenericTranslator
        t = GenericTranslator()
        assert t.css_to_xpath("div a").startswith("descendant-or-self")

    probe("P1", "合法选择器给 xpath", p1)
    probe("P2", "非法选择器进 errors", p2)
    probe("P3", "多条各自编译", p3)
    probe("P4", "既有 translator 不变", p4)

    print("-" * 60)
    print(f"探针汇总：{4 - FAIL}/4 通过")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
