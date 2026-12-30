# -*- coding: utf-8 -*-
"""将「印控AI制度管理」演示相关的最终产物、会话记录、过程文件归档到 F:\\newGPT\\AI制度管理演示。
用法:
    python pack_demo_archive.py            # 复制 + 刷新清单
    python pack_demo_archive.py manifest   # 仅刷新清单
"""
import os
import sys
import json
import shutil
import hashlib
import time
import csv

SRC = r"F:\agentShare"
DST = r"F:\newGPT\AI制度管理演示"
TR = r"C:\Users\Administrator\.workbuddy\projects\f-agentShare\0b891f48-3e2f-4b04-b7e7-1f0dd07332b9.jsonl"
REF_DOC = r"E:\Google Download\签署AI-V4演示操作与话术.docx"
CLIP = r"C:\Users\Administrator\.workbuddy\clipboard-images"

D_FINAL = os.path.join(DST, "01_最终产物")
D_CHAT = os.path.join(DST, "02_会话记录")
D_ATT = os.path.join(D_CHAT, "附件")
D_PROC = os.path.join(DST, "03_过程文件")
D_CODE = os.path.join(D_PROC, "代码脚本")
D_BAK = os.path.join(D_PROC, "demo-backups")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _copy2(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        try:
            os.chmod(dst, 0o666)
        except Exception:
            pass
    shutil.copy2(src, dst)


def cp(src, dst, note=""):
    if not os.path.exists(src):
        print("  [MISS] " + src)
        return False
    _copy2(src, dst)
    print("  [OK] %-10d %s%s" % (os.path.getsize(dst), dst, (" <- " + note) if note else ""))
    return True


def copy_archive(dst_root):
    os.makedirs(dst_root, exist_ok=True)
    copied = 0
    for dp, dns, fns in os.walk(dst_root):
        copied += len(fns)
    print("\n目录已存在文件数:", copied)


def step_final():
    print("\n== 01_最终产物")
    cp(os.path.join(SRC, "outputs", "印控AI制度管理", "印控AI制度管理-演示操作与话术.docx"),
       os.path.join(D_FINAL, "印控AI制度管理-演示操作与话术.docx"))
    cp(os.path.join(SRC, "outputs", "印控AI制度管理", "index.html"),
       os.path.join(D_FINAL, "index.html"))
    # E 盘原型目录同款副本，用于核对一致性
    e_copy = r"E:\PMwork-wjh\svn\项目原型新版html文件\契约锁制度AI演示demo\index.html"
    if os.path.exists(e_copy):
        print("  E盘原型副本 md5:", md5(e_copy), "| 工作区副本 md5:", md5(os.path.join(D_FINAL, "index.html")),
              "| 一致:", md5(e_copy) == md5(os.path.join(D_FINAL, "index.html")))


def step_chat():
    print("\n== 02_会话记录")
    cp(TR, os.path.join(D_CHAT, "会话原始记录.jsonl"))
    base = TR[:-len(".jsonl")]
    if os.path.exists(base + ".acp-session.json"):
        cp(base + ".acp-session.json", os.path.join(D_CHAT, "会话附加信息.acp-session.json"))
    if os.path.exists(base + ".file-rollback.ndjson"):
        cp(base + ".file-rollback.ndjson", os.path.join(D_CHAT, "文件回滚记录.ndjson"))
    atts = [
        ("clipboard-2026-12-28T07-46-26-474Z-f84bfc4f.png", "附件1_批注截图_制度详情三页签.png"),
        ("clipboard-2026-12-28T09-28-50-246Z-5f491655.png", "附件2_截图_触发条件多行组件.png"),
        ("clipboard-2026-12-28T09-28-50-252Z-71bb654e.png", "附件3_截图_场景规则组AI获取规则.png"),
        ("clipboard-2026-12-28T09-28-50-258Z-af66d1b9.png", "附件4_截图_列表左侧文件夹树.png"),
    ]
    for name, alias in atts:
        cp(os.path.join(CLIP, name), os.path.join(D_ATT, alias), name)
    cp(REF_DOC, os.path.join(D_ATT, "参考模板_签署AI-V4演示操作与话术.docx"))


def step_proc():
    print("\n== 03_过程文件 / 代码脚本")
    cdir = os.path.join(SRC, "code")
    skip_dirs = {"__pycache__", "priv-date", "video-analyze"}
    for f in sorted(os.listdir(cdir)):
        fp = os.path.join(cdir, f)
        if os.path.isdir(fp):
            continue
        if f.endswith((".py", ".js", ".mjs")):
            cp(fp, os.path.join(D_CODE, f))
    print("\n== 03_过程文件 / demo-backups（跳过 chrome-shot-profile* 浏览器缓存目录）")
    src_bak = os.path.join(SRC, "data", "demo-backups")
    n = 0

    def ignore(dirpath, names):
        return [x for x in names if x.startswith("chrome-shot-profile") or x == "__pycache__"]

    # 逐文件复制，便于打印与校验
    for dp, dns, fns in os.walk(src_bak):
        rel = os.path.relpath(dp, src_bak)
        if any(part.startswith("chrome-shot-profile") for part in rel.split(os.sep)):
            continue
        for f in fns:
            s = os.path.join(dp, f)
            d = os.path.join(D_BAK, rel, f) if rel != "." else os.path.join(D_BAK, f)
            _copy2(s, d)
            n += 1
    print("  demo-backups 已复制文件数:", n)
    cp(os.path.join(SRC, "worklogs", "2026-12-28.md"), os.path.join(D_PROC, "工作日志-2026-12-28.md"))
    print("\n== 当前产物清单（README 尚未计入）")
    for dp, dns, fns in os.walk(DST):
        rel = os.path.relpath(dp, DST)
        if rel.count(os.sep) <= 1:
            print("  ", rel, "| 文件", len(fns))


def step_manifest():
    print("\n== 生成 文件清单.csv / 文件清单.md")
    rows = []
    for dp, dns, fns in os.walk(DST):
        dns.sort()
        for f in sorted(fns):
            fp = os.path.join(dp, f)
            if f in ("文件清单.csv", "文件清单.md"):
                continue
            rel = os.path.relpath(fp, DST)
            rows.append((rel, os.path.getsize(fp), md5(fp)))
    rows.sort(key=lambda x: x[0])
    with open(os.path.join(DST, "文件清单.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["相对路径", "字节", "MD5"])
        w.writerows(rows)

    total = sum(r[1] for r in rows)
    md = ["# 文件清单\n",
          "归档目录：`F:\\newGPT\\AI制度管理演示`  ",
          "生成时间：%s  " % time.strftime("%Y-%m-%d %H:%M:%S"),
          "文件总数：%d 个（不含本清单两个文件）；合计 %s 字节（约 %.1f MB）\n" % (len(rows), format(total, ","), total / 1048576.0)]
    # 顶层目录统计
    stat = {}
    for rel, sz, h in rows:
        top = rel.split(os.sep)[0] if os.sep in rel else "（根目录）"
        a = stat.setdefault(top, [0, 0])
        a[0] += 1
        a[1] += sz
    md.append("## 目录统计\n")
    md.append("| 顶层目录 | 文件数 | 大小 |")
    md.append("| --- | ---: | ---: |")
    for k in sorted(stat):
        md.append("| %s | %d | %.2f MB |" % (k, stat[k][0], stat[k][1] / 1048576.0))
    md.append("\n## 明细\n")
    groups = {}
    for rel, sz, h in rows:
        parts = rel.split(os.sep)
        key = parts[0] if len(parts) == 1 else os.sep.join(parts[:2]) if len(parts) > 2 else os.sep.join(parts[:-1])
        groups.setdefault(key, []).append((rel, sz, h))
    for key in sorted(groups):
        md.append("\n### %s（%d 个）\n" % (key, len(groups[key])))
        md.append("| 文件 | 字节 | MD5 |")
        md.append("| --- | ---: | --- |")
        for rel, sz, h in groups[key]:
            md.append("| %s | %s | `%s` |" % (rel.replace(os.sep, "/"), format(sz, ","), h))
    with open(os.path.join(DST, "文件清单.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md))
    print("文件总数:", len(rows), "合计字节:", total)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "manifest":
        step_manifest()
    else:
        for d in (D_FINAL, D_CHAT, D_ATT, D_PROC, D_CODE, D_BAK):
            os.makedirs(d, exist_ok=True)
        step_final()
        step_chat()
        step_proc()
        step_manifest()
