# -*- coding: utf-8 -*-
"""用带内联样式的 HTML 整篇覆盖一个腾讯文档（doc-mcp overwrite_doc_with_html）。
用法:
    python code/tdoc_overwrite.py <file_id> <html_path>
"""
import base64
import importlib.util
import json
import sys

TDOC_PY = (r"C:\Users\Administrator\.workbuddy\plugins\cache\workbuddy-builtin\tencent-docs-plugin"
           r"\5.13.2-wb.46730741.g396a5079.h9939c5411d88\skills\tencent-docs\tencentdocs.py")


def load_tdoc():
    spec = importlib.util.spec_from_file_location("tencentdocs", TDOC_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    file_id = sys.argv[1]
    html_path = sys.argv[2]
    html = open(html_path, encoding="utf-8").read()
    b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
    td = load_tdoc()
    res, err = td.call_tool("doc-mcp", "overwrite_doc_with_html",
                            {"file_id": file_id, "base64_html_text": b64},
                            timeout=300)
    if err:
        print("ERROR:", err)
        sys.exit(1)
    out = json.dumps(res, ensure_ascii=False)
    print(out[:2500])


if __name__ == "__main__":
    main()
