# -*- coding: utf-8 -*-
"""把 WorkBuddy 会话原始 jsonl 导出为可读的对话流水 / 工具调用明细 / 压缩摘要。
用法:
    python export_session_record.py <transcript.jsonl> <out_dir>
"""
import os
import re
import sys
import json
import time
import csv
import collections

TR = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\Administrator\.workbuddy\projects\f-agentShare\0b891f48-3e2f-4b04-b7e7-1f0dd07332b9.jsonl"
OUT = sys.argv[2] if len(sys.argv) > 2 else r"F:\newGPT\AI制度管理演示\02_会话记录"
os.makedirs(OUT, exist_ok=True)


def ts(ms):
    try:
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(int(ms) / 1000))
    except Exception:
        return ""


def hms(ms):
    try:
        return time.strftime("%H:%M:%S", time.localtime(int(ms) / 1000))
    except Exception:
        return ""


def parse_maybe(value):
    """provider 字段可能是 dict 也可能是 str(dict)。"""
    if isinstance(value, (dict, list)):
        return value
    if isinstance(value, str):
        try:
            return json.loads(value)
        except Exception:
            try:
                import ast
                return ast.literal_eval(value)
            except Exception:
                return value
    return value


def scrub(text, limit=None):
    """去掉 data uri / 超长 base64，再按 limit 截断。"""
    if text is None:
        return ""
    if not isinstance(text, str):
        try:
            text = json.dumps(text, ensure_ascii=False)
        except Exception:
            text = str(text)
    text = re.sub(r"data:image/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=\s]+", "[base64 图片已省略]", text)
    text = re.sub(r"(base64,)[A-Za-z0-9+/=]{200,}", r"\1[已省略]", text)
    text = re.sub(r'("data"\s*:\s*")[A-Za-z0-9+/=]{300,}(")', r"\1[已省略]\2", text)
    if limit and len(text) > limit:
        text = text[:limit] + "\n…（已截断，原长 %d 字符）" % len(text)
    return text


events = []
raw_lines = 0
with open(TR, encoding="utf-8") as fh:
    for i, line in enumerate(fh):
        raw_lines += 1
        try:
            o = json.loads(line)
        except Exception:
            continue
        o["_line"] = i
        events.append(o)

# ---------- 基本统计 ----------
msgs = [o for o in events if o.get("type") == "message"]
calls = [o for o in events if o.get("type") == "function_call"]
results = [o for o in events if o.get("type") == "function_call_result"]
results_by_call = {}
for r in results:
    results_by_call.setdefault(r.get("callId"), []).append(r)

title = ""
for o in events:
    if o.get("type") == "ai-title":
        title = o.get("aiTitle") or ""
session_id = ""
for o in events:
    if o.get("sessionId"):
        session_id = o.get("sessionId")
        break
all_ms = []
for o in msgs + calls + results:
    try:
        all_ms.append(int(o.get("timestamp")))
    except Exception:
        pass
t_start, t_end = min(all_ms), max(all_ms)

tool_counter = collections.Counter(c.get("name") for c in calls)


def blocks_of(o):
    c = o.get("content")
    out = []
    if isinstance(c, str):
        out.append(("text", c))
    elif isinstance(c, list):
        for b in c:
            if not isinstance(b, dict):
                out.append(("text", str(b)))
                continue
            t = b.get("type")
            if t in ("input_text", "output_text", "text"):
                out.append(("text", b.get("text", "")))
            elif t == "image_blob_ref":
                out.append(("image", b))
            else:
                out.append((t, b))
    return out


def judge_user(texts):
    """返回 (kind, payload)"""
    joined = "\n".join(texts)
    # 先判系统注入的上下文压缩摘要（其中会内嵌 <user_query> 片段，不能误当用户输入）
    if "<cb_summary>" in joined or "<conversation_history_summary>" in joined:
        return "compaction", joined
    if "Please continue with the conversation" in joined:
        return "continue", joined
    m = re.search(r"<user_query>(.*?)</user_query>", joined, re.S)
    if m:
        q = m.group(1)
        if "<wb-browser-comments" in q:
            return "browser-comment", q
        return "query", q
    if "<task-notification>" in joined:
        return "task-notification", joined
    if "<user_query>" in joined:
        return "query", joined.split("<user_query>", 1)[1].split("</user_query>", 1)[0]
    return "other", joined


def format_browser_comment(q):
    m = re.search(r"<wb-browser-comments[^>]*>(.*?)</wb-browser-comments>", q, re.S)
    body = m.group(1) if m else q
    j = re.search(r"(\[.*\])", body, re.S)
    lines = ["用户通过「浏览器批注」提交了批注：", ""]
    if j:
        try:
            items = json.loads(j.group(1))
        except Exception:
            items = []
        for it in items:
            reg = it.get("viewportRegion") or {}
            lines.append("- **批注 %s**：%s" % (it.get("number"), it.get("comment")))
            lines.append("  - 页面：`%s`（%s）" % (it.get("url"), it.get("title")))
            if reg:
                lines.append("  - 元素位置：x=%.3f, y=%.3f, w=%.3f, h=%.3f（视口占比）" % (
                    reg.get("x", 0), reg.get("y", 0), reg.get("width", 0), reg.get("height", 0)))
            if it.get("screenshot"):
                lines.append("  - 批注截图：`%s`" % it.get("screenshot"))
            lines.append("")
        if not items:
            lines.append("```text\n%s\n```" % body.strip())
    else:
        lines.append("```text\n%s\n```" % q.strip())
    return "\n".join(lines).strip()


# 按时间顺序遍历：message 事件构成对话轮次；统计两次消息之间的工具调用数
timeline = []
for idx, o in enumerate(msgs):
    t0 = int(o.get("timestamp"))
    t1 = int(msgs[idx + 1].get("timestamp")) if idx + 1 < len(msgs) else t_end + 1
    n_calls = sum(1 for c in calls if t0 <= int(c.get("timestamp", 0)) < t1 + 1)
    timeline.append((o, t0, t1, n_calls))

# ---------- 1. 对话流水 ----------
md = []
md.append("# 印控 AI 制度管理 · 会话记录（对话流水）\n")
md.append("- 会话标题：%s" % title)
md.append("- 会话 ID：`%s`" % session_id)
md.append("- 工作目录：`F:\\agentShare`")
md.append("- 时间范围：%s ～ %s" % (ts(t_start), ts(t_end)))
md.append("- 消息：用户 %d 条 / 助手 %d 条；工具调用 %d 次" % (
    sum(1 for o in msgs if o.get("role") == "user"),
    sum(1 for o in msgs if o.get("role") == "assistant"), len(calls)))
md.append("- 说明：本文件为可读整理版，只收录用户输入正文、附件与助手回复正文；系统注入的上下文（工作区约定、长期记忆、文档路由提示等）不逐字收录。"
          "完整原始记录见 `会话原始记录.jsonl`；每次工具调用见 `会话记录-工具调用明细.md`；系统上下文压缩摘要见 `会话记录-上下文压缩摘要.md`。")
md.append("\n---\n")

round_no = 0
compactions = []
user_rounds = 0
for (o, t0, t1, n_calls) in timeline:
    role = o.get("role")
    bs = blocks_of(o)
    texts = [v for k, v in bs if k == "text"]
    images = [v for k, v in bs if k == "image"]
    if role == "user":
        kind, payload = judge_user(texts)
        if kind in ("compaction", "continue"):
            compactions.append((o.get("timestamp"), kind, "\n".join(texts)))
            continue
        if kind == "task-notification":
            sm = re.search(r"<summary>(.*?)</summary>", "\n".join(texts), re.S)
            md.append("## 系统通知 · %s（后台任务完成，非用户输入）\n" % hms(t0))
            md.append("> %s\n" % (sm.group(1) if sm else "（无摘要）"))
            md.append("> 期间触发工具调用 **%d** 次（详见 `会话记录-工具调用明细.md`）" % n_calls)
            md.append("\n---\n")
            continue
        user_rounds += 1
        round_no = user_rounds
        md.append("## 第 %d 轮 · 用户 · %s\n" % (round_no, hms(t0)))
        if kind == "query":
            q = payload.strip()
            q = re.sub(r"@image#(\d+):", r"（附图 #\1）", q)
            md.append(q)
            md.append("")
        elif kind == "browser-comment":
            md.append(format_browser_comment(payload))
            md.append("")
        else:
            md.append("```text\n%s\n```" % scrub(payload, 800))
            md.append("")
        if images:
            md.append("**附件（%d 个）**：" % len(images))
            for b in images:
                md.append("- `%s`（%s 字节）" % (b.get("original_filename"), b.get("size")))
            md.append("")
        md.append("> 本轮触发工具调用 **%d** 次（详见 `会话记录-工具调用明细.md`）" % n_calls)
        md.append("\n---\n")
    elif role == "assistant":
        out = "\n".join(texts).strip()
        if len(texts) == 1 and "Interrupted by user" in out:
            md.append("## 助手 · %s\n" % hms(t0))
            md.append("> （本次回复被用户中断）\n")
            md.append("\n---\n")
            continue
        md.append("## 助手回复 · %s\n" % hms(t0))
        md.append(out)
        md.append("\n---\n")

with open(os.path.join(OUT, "会话记录-对话流水.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(md))

# ---------- 2. 压缩摘要 ----------
csm = ["# 会话记录 · 系统上下文压缩摘要\n",
       "会话过程中系统先后注入的上下文压缩摘要（非用户输入）。它们保留了更早的对话要点，供需要追溯细节时查阅。\n"]
for i, (t, kind, text) in enumerate(compactions, 1):
    csm.append("\n---\n\n## 摘要 %d · %s · %s · %d 字符\n" % (i, ts(t), kind, len(text)))
    csm.append("```text\n" + text.replace("```", "\u02cb\u02cb\u02cb") + "\n```\n")
with open(os.path.join(OUT, "会话记录-上下文压缩摘要.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(csm))

# ---------- 3. 工具调用明细 ----------
def arg_summary(name, args):
    if not isinstance(args, dict):
        return str(args)[:120]
    for k in ("description", "file_path", "path", "pattern", "query", "url", "skill", "question"):
        if k in args and str(args[k]).strip():
            v = str(args[k]).strip().replace("\n", " ")
            return v[:160]
    if "command" in args:
        return str(args["command"]).strip().replace("\n", " ")[:160]
    return json.dumps(args, ensure_ascii=False)[:160]


def result_text(r):
    out = r.get("output")
    if isinstance(out, dict):
        t = out.get("text")
        if t is None:
            t = json.dumps(out, ensure_ascii=False)
    else:
        t = parse_maybe(out)
        if isinstance(t, dict) and "text" in t:
            t = t.get("text")
        elif not isinstance(t, str):
            t = json.dumps(t, ensure_ascii=False)
    return t or ""


def fence(s):
    s = s.replace("\u02cb\u02cb\u02cb", "'''")
    f = "````" if "```" in s else "```"
    return f + "text\n" + s + "\n" + f


tool_rows = []
td = ["# 会话记录 · 工具调用明细\n",
      "共 %d 次工具调用，按时间顺序排列。参数与结果均做了长度截断与 base64 清理；完整原始记录见 `会话原始记录.jsonl`。\n" % len(calls)]
for n, c in enumerate(calls, 1):
    t0 = int(c.get("timestamp", 0))
    name = c.get("name", "")
    args_raw = c.get("arguments", "")
    try:
        args = json.loads(args_raw) if isinstance(args_raw, str) else args_raw
    except Exception:
        args = parse_maybe(args_raw)
    rs = results_by_call.get(c.get("callId"), [])
    dur = ""
    status = ""
    out_text = ""
    if rs:
        r = rs[0]
        status = r.get("status", "")
        try:
            dur = "%d" % (int(r.get("timestamp", 0)) - t0)
        except Exception:
            dur = ""
        out_text = result_text(r)
    summary = arg_summary(name, args)
    tool_rows.append([n, ts(t0), dur, name, status, summary,
                      scrub(json.dumps(args, ensure_ascii=False) if not isinstance(args, str) else args, 500),
                      scrub(out_text, 260)])
    td.append("\n## %03d · %s · %s · %sms · %s\n" % (n, hms(t0), name, dur or "-", status or "-"))
    td.append("**摘要**：%s\n" % summary.replace("\n", " "))
    if isinstance(args, dict):
        body = json.dumps(args, ensure_ascii=False, indent=2)
    else:
        body = str(args)
    td.append("**参数**：\n")
    td.append(fence(scrub(body, 1600)))
    td.append("")
    if out_text.strip():
        td.append("**结果**：\n")
        td.append(fence(scrub(out_text.strip(), 900)))
        td.append("")
    else:
        td.append("**结果**：（无输出记录）\n")

with open(os.path.join(OUT, "会话记录-工具调用明细.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(td))

with open(os.path.join(OUT, "会话记录-工具调用清单.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["序号", "时间", "耗时ms", "工具", "状态", "调用摘要", "参数", "结果摘要"])
    w.writerows(tool_rows)

# ---------- 4. 元数据 ----------
meta = {
    "会话标题": title,
    "会话ID": session_id,
    "工作目录": "F:\\agentShare",
    "原始文件": TR,
    "原始文件字节": os.path.getsize(TR),
    "原始行数": raw_lines,
    "开始时间": ts(t_start),
    "结束时间": ts(t_end),
    "用户消息数": sum(1 for o in msgs if o.get("role") == "user"),
    "有效用户轮次": user_rounds,
    "助手回复数": sum(1 for o in msgs if o.get("role") == "assistant"),
    "工具调用总数": len(calls),
    "工具调用分布": dict(tool_counter.most_common()),
    "导出时间": ts(int(time.time() * 1000)),
}
with open(os.path.join(OUT, "会话元数据.json"), "w", encoding="utf-8") as fh:
    json.dump(meta, fh, ensure_ascii=False, indent=2)

print("dialog rounds:", user_rounds, "| calls:", len(calls), "| compactions:", len(compactions))
print("meta:", json.dumps({k: meta[k] for k in ("用户消息数", "助手回复数", "工具调用总数", "开始时间", "结束时间")}, ensure_ascii=False))
