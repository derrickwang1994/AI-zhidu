# -*- coding: utf-8 -*-
"""把 demo_doc_content.py 的文档内容渲染为带内联样式的 HTML（用于腾讯文档 overwrite_doc_with_html 整篇覆盖 / 校验对照）。
用法:
    python code/build_demo_doc_html.py [输出 html 路径]
"""
import os
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import demo_doc_content as C  # noqa: E402

FONT = "Microsoft YaHei,微软雅黑,Arial,sans-serif"
C_NORMAL = "#252932"
C_HEAD = "#111111"

S_TITLE = "font-family:%s;font-size:19pt;font-weight:bold;color:%s;margin:0 0 8pt 0;line-height:130%%;" % (FONT, C_HEAD)
S_META = "font-family:%s;font-size:11pt;color:#555555;margin:0 0 5pt 0;line-height:150%%;" % FONT
S_H1 = "font-family:%s;font-size:15pt;font-weight:bold;color:%s;margin:18pt 0 6pt 0;line-height:140%%;" % (FONT, C_HEAD)
S_H2 = "font-family:%s;font-size:13pt;font-weight:bold;color:%s;margin:14pt 0 4pt 0;line-height:140%%;" % (FONT, C_HEAD)
S_BODY = "font-family:%s;font-size:12pt;color:%s;margin:0 0 6pt 0;line-height:160%%;" % (FONT, C_NORMAL)
S_STAGE = "font-family:%s;font-size:12pt;font-weight:bold;color:#202020;margin:8pt 0 3pt 0;line-height:140%%;" % FONT
S_SPEECH = "font-family:%s;font-size:12pt;color:#FF0000;margin:0 0 6pt 0;line-height:160%%;" % FONT
S_LI = "font-family:%s;font-size:12pt;color:%s;margin:0 0 2pt 0;line-height:160%%;" % (FONT, C_NORMAL)
S_CELL = "font-family:%s;font-size:10.5pt;color:%s;margin:0;line-height:140%%;" % (FONT, C_NORMAL)
COL_W = [96, 146, 204, 178]


def p(text, style):
    return '<p style="%s">%s</p>' % (style, escape(text))


def table_html():
    rows = [C.TABLE_HEADER] + C.TABLE_ROWS
    out = ['<table style="width:%dpx;border-collapse:collapse;table-layout:fixed;" cellspacing="0" cellpadding="0"><colgroup>' % sum(COL_W)]
    for w in COL_W:
        out.append('<col style="width:%dpx"/>' % w)
    out.append('</colgroup><tbody>')
    for ri, row in enumerate(rows):
        out.append('<tr>')
        for ci, val in enumerate(row):
            txt = escape(val)
            if ri == 0:
                txt = '<strong>%s</strong>' % txt
            out.append(
                '<td width="%d" style="width:%dpx;border:1px solid #D9D9D9;padding:4pt 5pt;vertical-align:top;">'
                '<p style="%s">%s</p></td>' % (COL_W[ci], COL_W[ci], S_CELL, txt)
            )
        out.append('</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


def build_html():
    h = []
    h.append('<!DOCTYPE html><html><head><meta charset="utf-8"/></head>')
    h.append('<body style="max-width:624px;margin:0 auto;font-family:%s;font-size:12pt;color:%s;">' % (FONT, C_NORMAL))
    h.append(p(C.TITLE, S_TITLE))
    for m in C.META:
        h.append(p(m, S_META))
    h.append('<h1 style="%s">%s</h1>' % (S_H1, escape(C.H1_GOAL)))
    for t in C.GOAL_PARAS:
        h.append(p(t, S_BODY))
    for lead, rest in C.GOAL_ITEMS:
        h.append('<p style="%s"><strong>%s</strong>%s</p>' % (S_BODY, escape(lead), escape(rest)))
    h.append(p(C.GOAL_TAIL, S_BODY))
    h.append('<h1 style="%s">%s</h1>' % (S_H1, escape(C.H1_PREP)))
    h.append('<h2 style="%s">%s</h2>' % (S_H2, escape(C.H2_PREP_1)))
    h.append('<ul style="margin:0 0 6pt 0;padding-left:22pt;">')
    for b in C.PREP_BULLETS:
        h.append('<li style="%s">%s</li>' % (S_LI, escape(b)))
    h.append('</ul>')
    h.append(p(C.PREP_NOTE, S_BODY))
    h.append('<h2 style="%s">%s</h2>' % (S_H2, escape(C.H2_PREP_2)))
    h.append(table_html())
    h.append('<h1 style="%s">%s</h1>' % (S_H1, escape(C.H1_MAIN)))
    h.append(p(C.MAIN_INTRO, S_BODY))
    for seg in C.SEGMENTS:
        h.append('<h2 style="%s">%s</h2>' % (S_H2, escape(seg['h2'])))
        h.append(p('操作', S_STAGE))
        for s in seg['ops']:
            h.append(p(s, S_BODY))
        h.append(p('话术', S_STAGE))
        for s in seg['speeches']:
            h.append('<p style="%s"><span style="color:#FF0000;">%s</span></p>' % (S_SPEECH, escape(s)))
    h.append('</body></html>')
    return '\n'.join(h)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else r'F:\agentShare\data\demo-backups\demo-doc.html'
    html = build_html()
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(html)
    print('html written:', out, len(html), 'chars')
