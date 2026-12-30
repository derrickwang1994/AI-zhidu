# -*- coding: utf-8 -*-
"""用 tencent-docx 以《签署AI-V4演示操作与话术.docx》为底稿，生成《印控AI制度管理-演示操作与话术.docx》。
用法（必须用装有 tencent-docx 的解释器）:
    "C:/Users/Administrator/.workbuddy/tencent-docx/venv/Scripts/python.exe" code/build_demo_doc.py
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import demo_doc_content as C  # noqa: E402
from tencent_docx import Document, McpClient  # noqa: E402
from tencent_docx.table import Table  # noqa: E402

OUT = r'F:\agentShare\outputs\印控AI制度管理\印控AI制度管理-演示操作与话术.docx'
REF = r'E:\Google Download\签署AI-V4演示操作与话术.docx'

client = McpClient()
try:
    client.call('close_file', file_id=OUT, force=True)
except Exception as e:
    print('close warn', e)

# 以参考文档为底稿（每次重建前重新复制，确保样式表与参考一致）
shutil.copy2(REF, OUT)
doc = Document(OUT)
ref = Document(REF)

# 1) 清空底稿正文与表格
blocks = list(doc.iter_inner_content())
ops = []
for b in blocks:
    if isinstance(b, Table):
        ops.append({'op': 'delete_table', 'table_id': b.table_id})
    else:
        ops.append({'op': 'delete_paragraph', 'target_para_id': b._id})
doc.apply_edit_plan(ops)
assert len(doc.tables) == 0 and len(doc.paragraphs) == 1, (len(doc.paragraphs), len(doc.tables))


# 2) 从参考文档取格式样本
def ref_para(style, prefix):
    for q in ref.paragraphs:
        if q.style and q.style.name == style and q.text.strip().startswith(prefix):
            return q
    raise RuntimeError('sample not found: ' + style + ' / ' + prefix)


op_sample = ref_para('Normal', '停在「上传文件')
speech_sample = ref_para('Speech', '今天我用')
ref_cell = ref.tables[0].cell(1, 0)

# 3) 标题与第一部分
p0 = doc.paragraphs[0]
p0.clear()
p0.clear_format()
p0.style = 'Title'
p0.add_run(C.TITLE)

for m in C.META:
    doc.add_paragraph(m, style='Source Meta')

doc.add_paragraph(C.H1_GOAL, style='Heading 1')
for t in C.GOAL_PARAS:
    doc.add_paragraph(t, style='Normal')
for lead, rest in C.GOAL_ITEMS:
    p = doc.add_paragraph(style='Normal')
    p.add_run(lead).bold = True
    p.add_run(rest)
doc.add_paragraph(C.GOAL_TAIL, style='Normal')

doc.add_paragraph(C.H1_PREP, style='Heading 1')
doc.add_paragraph(C.H2_PREP_1, style='Heading 2')
for b in C.PREP_BULLETS:
    doc.add_paragraph(b, style='List Bullet')
doc.add_paragraph(C.PREP_NOTE, style='Normal')
h_tbl = doc.add_paragraph(C.H2_PREP_2, style='Heading 2')

# 4) 节奏速查表：列宽 / 边框 / 单元格边距与参考文档一致
spec = ref.tables[0].spec()
nrows, ncols = 1 + len(C.TABLE_ROWS), 4
t = h_tbl.insert_table_after(nrows, ncols)


def eighth(pt):
    return max(1, round(pt * 8))


def edge(line):
    if not line:
        return {'val': 'none'}
    o = {'val': line['style'], 'sz': eighth(line['size_pt'])}
    if line.get('color') not in (None, 'auto'):
        o['color'] = line['color']
    return o


props = {
    'borders': {e: edge(spec['table_borders'].get(e)) for e in ('top', 'bottom', 'left', 'right', 'inside_h', 'inside_v')},
    'cell_margin': {k: round(v * 20) for k, v in spec['table_cell_margins'].items() if v is not None},
}
doc.call_tool('doc_set_table_properties', table_id=t.table_id, mode='manual',
              col_widths_dxa=[round(w * 567) for w in spec['column_widths_cm']], **props)
grid = [C.TABLE_HEADER] + C.TABLE_ROWS
for r in range(nrows):
    for c in range(ncols):
        cell = t.cell(r, c)
        cell.text = grid[r][c]
        para = cell.paragraphs[0]
        para.style = 'Table Copy'
        doc.copy_format_from([para], ref_cell.paragraphs[0])
        if r == 0:
            for run in para.runs:
                run.bold = True

# 5) 第三部分：逐段 操作 + 话术
doc.add_paragraph(C.H1_MAIN, style='Heading 1')
doc.add_paragraph(C.MAIN_INTRO, style='Normal')
op_paras, sp_paras = [], []
for seg in C.SEGMENTS:
    doc.add_paragraph(seg['h2'], style='Heading 2')
    doc.add_paragraph('操作', style='Stage Label')
    for s in seg['ops']:
        op_paras.append(doc.add_paragraph(s, style='Normal'))
    doc.add_paragraph('话术', style='Stage Label')
    for s in seg['speeches']:
        sp_paras.append(doc.add_paragraph(s, style='Speech'))

# 6) 操作段套参考文档 10pt 样本格式；话术段套红色 Speech 样本格式
doc.copy_format_from(op_paras, op_sample)
doc.copy_format_from(sp_paras, speech_sample)

doc.mark_aigc()
doc.save()

# 7) 若文末多出空段落则删掉（保留最后一个有效段落）
doc2 = Document(OUT)
ps = doc2.paragraphs
while len(ps) > 1 and not ps[-1].text.strip():
    ps[-1].delete()
    ps = doc2.paragraphs
doc2.save()

print('built paragraphs', len(doc2.paragraphs), 'tables', len(doc2.tables),
      'ops', len(op_paras), 'speeches', len(sp_paras), 'size', os.path.getsize(OUT))
