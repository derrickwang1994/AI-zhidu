import io, sys, re

WS = r'F:\agentShare\outputs\印控AI制度管理\index.html'
s = io.open(WS, encoding='utf-8').read()
orig = s

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        print('FAIL count', n, 'expected', count, 'for:', old[:120]); sys.exit(1)
    s = s.replace(old, new)

# ---------- 1. method buttons ----------
old_btns = r'''<button class=\"np-method\" type=\"button\" data-method=\"law\"><span class=\"m-ico\">§<\/span><b>法律规章制度<\/b><span>引用现行法律法规与监管要求生成制度<\/span><\/button>\n          <button class=\"np-method\" type=\"button\" data-method=\"kb\"><span class=\"m-ico\">▤<\/span><b>第三方知识库<\/b><span>根据同步到知识库的内容一次新增 4 份制度与规则<\/span><\/button>'''
new_btns = r'''<button class=\"np-method\" type=\"button\" data-method=\"kb\"><span class=\"m-ico\">▤<\/span><b>外部知识库<\/b><span>同步法规、法务等知识库数据，生成制度与规则<\/span><\/button>\n          <button class=\"np-method\" type=\"button\" data-method=\"sys\"><span class=\"m-ico\">⇄<\/span><b>第三方系统<\/b><span>从 OA、E10 等业务系统同步数据，生成制度与规则<\/span><\/button>'''
rep(old_btns, new_btns)

# ---------- 2. stages ----------
i = s.find('<!-- 方式四：法律规章制度')
tailMarker = r'''\n      <\/div>\n    <\/section>\n  <\/div>"'''
j = s.find(tailMarker, i)
assert i > 0 and j > i, (i, j)

new_stages_html = '''<!-- 方式三：外部知识库（法规库、法务知识库等统一同步） -->
        <div class="np-stage" id="npStageKb">
          <div class="np-ai-summary"><b>✦ 外部知识库：</b>已连接法律法规库、集团法务知识库与 ima 企业合规知识库。点击「同步获取数据」，系统拉取知识库中最新的法规与制度资料，AI 按来源分别提炼制度条款与配套执行规则。</div>
          <div class="np-kb-merged" id="npKbMerged">
            <b>已连接 3 个知识库</b>
            <p>知识库内容每日自动同步，也可随时手动同步获取最新内容；同步后 AI 按来源分别新增制度与对应规则，并在制度列表中自动标注来源与生效场景。</p>
            <div class="np-kb-src-list">
              <span class="np-kb-src">▤ 知识库（法律法规库）</span>
              <span class="np-kb-src">▤ 知识库（集团法务知识库）</span>
              <span class="np-kb-src">▤ 知识库（ima 企业合规知识库）</span>
            </div>
          </div>
          <div class="np-progress" id="npKbProgress">
            <div class="np-progress-txt"><span id="npKbStageText">正在连接 3 个知识库…</span><span id="npKbPct">0%</span></div>
            <div class="np-progress-track"><div class="np-progress-fill" id="npKbFill"></div></div>
          </div>
          <div class="np-stage-footer"><button class="btn btn-primary" id="npKbGenerate" type="button">↻ 同步获取数据</button></div>
          <div class="np-preview" id="npKbDraft" style="display:none;">
            <div class="np-preview-head"><b>✦ 同步结果 · 3 份制度与对应规则</b><span id="npKbDraftCount">共 3 份制度 · 9 条规则</span></div>
            <div class="np-preview-body"><div class="np-kb-draft-list" id="npKbDraftList"></div></div>
            <div class="np-stage-footer"><button class="btn" id="npKbBack">重新同步</button><button class="btn btn-primary" id="npKbConfirm">确认添加 3 份制度与规则</button></div>
          </div>
        </div>

        <!-- 方式四：第三方系统（OA、E10 等业务系统） -->
        <div class="np-stage" id="npStageSys">
          <div class="np-ai-summary"><b>✦ 第三方系统：</b>已接入 E10、OA、合同管理系统等业务系统。点击「同步获取数据」，系统拉取业务系统中的制度文件与用印流程要求，AI 按系统来源分别提炼制度条款与配套执行规则。</div>
          <div class="np-kb-merged" id="npSysMerged">
            <b>已连接 3 个业务系统</b>
            <p>业务系统数据每日自动同步，也可随时手动同步获取最新内容；同步后 AI 按系统来源分别新增制度与对应规则，并自动标注来源与生效场景。</p>
            <div class="np-kb-src-list">
              <span class="np-kb-src">▣ 第三方系统（E10）</span>
              <span class="np-kb-src">▣ 第三方系统（OA）</span>
              <span class="np-kb-src">▣ 第三方系统（合同管理系统）</span>
            </div>
          </div>
          <div class="np-progress" id="npSysProgress">
            <div class="np-progress-txt"><span id="npSysStageText">正在连接 E10、OA、合同管理系统…</span><span id="npSysPct">0%</span></div>
            <div class="np-progress-track"><div class="np-progress-fill" id="npSysFill"></div></div>
          </div>
          <div class="np-stage-footer"><button class="btn btn-primary" id="npSysGenerate" type="button">↻ 同步获取数据</button></div>
          <div class="np-preview" id="npSysDraft" style="display:none;">
            <div class="np-preview-head"><b>✦ 同步结果 · 3 份制度与对应规则</b><span id="npSysDraftCount">共 3 份制度 · 9 条规则</span></div>
            <div class="np-preview-body"><div class="np-kb-draft-list" id="npSysDraftList"></div></div>
            <div class="np-stage-footer"><button class="btn" id="npSysBack">重新同步</button><button class="btn btn-primary" id="npSysConfirm">确认添加 3 份制度与规则</button></div>
          </div>
        </div>'''
new_stages_escaped = new_stages_html.replace('"', r'\"')
s = s[:i] + new_stages_escaped + s[j:]

# ---------- 3. text labels ----------
rep('支持直接维护 / AI解析 / 法律规章制度 / 第三方知识库', '支持直接维护 / AI解析 / 外部知识库 / 第三方系统', 1)
rep('选择制度生成方式：直接维护、AI解析、法律规章制度，或第三方知识库', '选择制度生成方式：直接维护、AI解析、外部知识库，或第三方系统', 2)

# ---------- 4. controller JS small edits ----------
rep("""      const stageMap = {
        manual:document.getElementById('npStageManual'),
        parse:document.getElementById('npStageParse'),
        supplement:document.getElementById('npStageSupplement'),
        law:document.getElementById('npStageLaw'),
        kb:document.getElementById('npStageKb')
      };""", """      const stageMap = {
        manual:document.getElementById('npStageManual'),
        parse:document.getElementById('npStageParse'),
        supplement:document.getElementById('npStageSupplement'),
        kb:document.getElementById('npStageKb'),
        sys:document.getElementById('npStageSys')
      };""")

rep("""      let currentMethod = 'manual';
      let parseTimer = null, manualTimer = null, lawTimer = null, kbTimer = null;
      let resetLawInputs = null;""", """      let currentMethod = 'manual';
      let parseTimer = null, manualTimer = null, kbTimer = null, sysTimer = null;""")

rep("""      function resetNewPolicyProgress() {
        [parseTimer, manualTimer, lawTimer, kbTimer].forEach(t => clearInterval(t));
        ['npParseProgress','npManualProgress','npLawProgress','npKbProgress'].forEach(id => document.getElementById(id)?.classList.remove('show'));
        ['npParseDraft','npLawDraft','npKbDraft'].forEach(id => document.getElementById(id)?.style.setProperty('display','none'));
        ['npParseStart','npLawGenerate','npKbGenerate'].forEach(id => { const el = document.getElementById(id); if (el) el.disabled = false; });
        document.getElementById('npManualFileName').textContent = '上传制度文件直接录入正文';
        const kbBtn = document.getElementById('npKbGenerate');
        kbBtn.textContent = '↻ 手动同步';
        kbBtn.parentElement.style.display = '';
        document.getElementById('npKbMerged').style.display = '';
        resetParseInputs();
        if (resetLawInputs) resetLawInputs();
      }""", """      function resetNewPolicyProgress() {
        [parseTimer, manualTimer, kbTimer, sysTimer].forEach(t => clearInterval(t));
        ['npParseProgress','npManualProgress','npKbProgress','npSysProgress'].forEach(id => document.getElementById(id)?.classList.remove('show'));
        ['npParseDraft','npKbDraft','npSysDraft'].forEach(id => document.getElementById(id)?.style.setProperty('display','none'));
        ['npParseStart','npKbGenerate','npSysGenerate'].forEach(id => { const el = document.getElementById(id); if (el) el.disabled = false; });
        document.getElementById('npManualFileName').textContent = '上传制度文件直接录入正文';
        ['npKbGenerate','npSysGenerate'].forEach(id => { const b = document.getElementById(id); if (b) { b.textContent = '↻ 同步获取数据'; b.parentElement.style.display = ''; } });
        ['npKbMerged','npSysMerged'].forEach(id => { const m = document.getElementById(id); if (m) m.style.display = ''; });
        resetParseInputs();
      }""")

# ---------- 5. replace law + kb JS blocks ----------
i = s.find('/* 方式四：法律规章制度 */')
j = s.find('      // 查看态点「编辑制度内容」：就地切换到编辑态', i)
assert i > 0 and j > i, (i, j)

new_js = r'''/* 方式三：外部知识库（法规库 + 企业知识库统一同步） */
      const KB_PRESETS = [
        { key:'法律法规库', source:'知识库（法律法规库）', scene:'签署管理', name:'电子签名与电子印章合规管理办法 V1.0',
          rules:['电子印章须绑定权威 CA 数字证书并满足可靠电子签名条件', '电子签署文件须保留时间戳与验签存证记录', '法律明确规定不适用电子文书的场景不得电子签署'],
          metas:{ '电子印章须绑定权威 CA 数字证书并满足可靠电子签名条件':{ level:'高风险', action:'阻断', scene:'印章刻制' }, '电子签署文件须保留时间戳与验签存证记录':{ level:'中风险', action:'流程审批', scene:'文件审查' }, '法律明确规定不适用电子文书的场景不得电子签署':{ level:'高风险', action:'阻断', scene:'文件审查' } } },
        { key:'集团法务知识库', source:'知识库（集团法务知识库）', scene:'签署管理', name:'集团法务用印规范汇编 V1.0', rules:['对外担保与承诺类文件须经法务合规前置审核', '授权委托书须载明权限边界与有效期限', '合同签章页须核验相对方主体名称与落款一致'],
          metas:{ '对外担保与承诺类文件须经法务合规前置审核':{ level:'高风险', action:'阻断', scene:'文件审查' }, '授权委托书须载明权限边界与有效期限':{ level:'中风险', action:'流程审批', scene:'文件审查' }, '合同签章页须核验相对方主体名称与落款一致':{ level:'高风险', action:'阻断', scene:'用印监控' } } },
        { key:'ima 企业合规知识库', source:'知识库（ima 企业合规知识库）', scene:'通用管理', name:'企业合规用印知识手册 V1.0', rules:['空白合同与空白纸张严禁预先用印', '用印审批链须完整留痕并关联最终版文件', '制度更新后须同步回溯存量印章合规状态'],
          metas:{ '空白合同与空白纸张严禁预先用印':{ level:'高风险', action:'阻断', scene:'用印监控' }, '用印审批链须完整留痕并关联最终版文件':{ level:'中风险', action:'流程审批', scene:'文件审查' }, '制度更新后须同步回溯存量印章合规状态':{ level:'低风险', action:'提醒', scene:'状态变更' } } }
      ];
      const SYS_PRESETS = [
        { key:'E10', source:'第三方系统（E10）', scene:'文件管理', name:'E10 业务系统用印协同规定 V1.0', rules:['E10 发起的采购订单用印须关联立项编号', '业务系统推送的合同文件须与审批附件版本一致', '跨系统用印须回写用印结果与台账编号'],
          metas:{ 'E10 发起的采购订单用印须关联立项编号':{ level:'中风险', action:'流程审批', scene:'文件审查' }, '业务系统推送的合同文件须与审批附件版本一致':{ level:'高风险', action:'阻断', scene:'文件审查' }, '跨系统用印须回写用印结果与台账编号':{ level:'低风险', action:'提醒', scene:'用印监控' } } },
        { key:'OA', source:'第三方系统（OA）', scene:'文件管理', name:'OA 行政发文用印管理办法 V1.0', rules:['OA 正式发文用印须完成拟稿、核稿与签发', '介绍信与证明材料须注明用途与有效期', '行政公文用印须由印章专管员登记归档'],
          metas:{ 'OA 正式发文用印须完成拟稿、核稿与签发':{ level:'中风险', action:'流程审批', scene:'文件审查' }, '介绍信与证明材料须注明用途与有效期':{ level:'低风险', action:'提醒', scene:'用印监控' }, '行政公文用印须由印章专管员登记归档':{ level:'低风险', action:'提醒', scene:'文件审查' } } },
        { key:'合同管理系统', source:'第三方系统（合同管理系统）', scene:'签署管理', name:'合同管理系统用印协同规定 V1.0', rules:['合同管理系统发起的用印须关联已审批合同编号', '合同签署页用印前须校对合同主体与金额', '合同变更或补充协议须重新履行用印审批'],
          metas:{ '合同管理系统发起的用印须关联已审批合同编号':{ level:'高风险', action:'阻断', scene:'文件审查' }, '合同签署页用印前须校对合同主体与金额':{ level:'中风险', action:'流程审批', scene:'文件审查' }, '合同变更或补充协议须重新履行用印审批':{ level:'高风险', action:'阻断', scene:'签署管理' } } }
      ];
      const kbRuleHtml = (rules, metas) => '<div class="parsed-rule-head"><span>解析结果</span><span class="muted">共 ' + rules.length + ' 条规则</span></div>' +
        rules.map((rule, i) => {
          const m = metas[rule] || { level:'低风险' };
          const cls = { '高风险':'tag-red', '中风险':'tag-orange', '低风险':'tag-blue' };
          return '<div class="parsed-rule-row"><span>' + (i + 1) + '. ' + rule + '</span><span class="tag ' + (cls[m.level] || 'tag-blue') + '">' + (m.level || '低风险') + '</span></div>';
        }).join('');
      const syncDraftHtml = (prefix, presets) => presets.map((preset, idx) =>
        '<div class="np-kb-draft-item">' +
          '<div class="kb-meta"><b>' + (idx + 1) + '. 制度名称</b><span class="source-pill">' + preset.source + '</span><span class="scene-pill ' + sceneCls(preset.scene) + '">生效场景：' + preset.scene + '（AI 自动识别）</span></div>' +
          '<input class="ai-input np-kb-name" id="npSyncName_' + prefix + '_' + idx + '" style="width:100%;" value="' + preset.name + '" />' +
          '<div class="parsed-rule-list" style="margin-top:8px;">' + kbRuleHtml(preset.rules, preset.metas) + '</div>' +
        '</div>'
      ).join('');
      function bindSyncSource(cfg) {
        const progress = document.getElementById(cfg.progress), btn = document.getElementById(cfg.btn);
        const draft = document.getElementById(cfg.draft), merged = document.getElementById(cfg.merged);
        const fill = document.getElementById(cfg.fill), pct = document.getElementById(cfg.pct), stageText = document.getElementById(cfg.stageText);
        const listEl = document.getElementById(cfg.list), countEl = document.getElementById(cfg.count);
        const getTimer = cfg.getTimer, setTimer = cfg.setTimer;
        function reset() {
          clearInterval(getTimer());
          progress.classList.remove('show');
          btn.disabled = false;
          btn.textContent = '↻ 同步获取数据';
          draft.style.display = 'none';
          merged.style.display = '';
          btn.parentElement.style.display = '';
        }
        btn.addEventListener('click', () => {
          reset();
          btn.disabled = true;
          btn.textContent = '↻ 正在同步…';
          setTimer(runProgress(getTimer(), progress, fill, pct, stageText, cfg.steps, 1400, () => {
            btn.disabled = false;
            btn.textContent = '↻ 同步获取数据';
            listEl.innerHTML = syncDraftHtml(cfg.prefix, cfg.presets);
            const totalRules = cfg.presets.reduce((sum, p) => sum + p.rules.length, 0);
            countEl.textContent = '共 ' + cfg.presets.length + ' 份制度 · ' + totalRules + ' 条规则';
            draft.style.display = 'block';
            merged.style.display = 'none';
            btn.parentElement.style.display = 'none';
            showToast('已完成同步：' + cfg.presets.length + ' 个来源共生成 ' + cfg.presets.length + ' 份制度与 ' + totalRules + ' 条规则');
          }));
        });
        document.getElementById(cfg.back).addEventListener('click', reset);
        document.getElementById(cfg.confirm).addEventListener('click', () => {
          let okCount = 0, ruleCount = 0;
          cfg.presets.forEach((preset, idx) => {
            const nameInput = document.getElementById('npSyncName_' + cfg.prefix + '_' + idx);
            const name = (nameInput ? nameInput.value : preset.name).trim();
            const src = preset.source;
            const intro = (cfg.prefix === 'kb' ? '由已同步到知识库的「' : '由第三方系统「') + preset.key + '」' + (cfg.prefix === 'kb' ? '内容生成，随制度生效。' : '同步的业务数据生成，随制度生效。');
            if (createGeneratedPolicy(name, preset.rules, cfg.prefix + '_' + idx, intro, src, preset.metas, preset.scene, src)) {
              okCount++; ruleCount += preset.rules.length;
            }
          });
          if (okCount > 0) {
            close();
            showToast('已一次添加 ' + okCount + ' 份制度与 ' + ruleCount + ' 条配套规则，来源与生效场景已自动标注');
          }
        });
      }
      bindSyncSource({ prefix:'kb', presets:KB_PRESETS, progress:'npKbProgress', btn:'npKbGenerate', draft:'npKbDraft', merged:'npKbMerged', fill:'npKbFill', pct:'npKbPct', stageText:'npKbStageText', list:'npKbDraftList', count:'npKbDraftCount', back:'npKbBack', confirm:'npKbConfirm',
        steps:['正在连接 3 个知识库（法律法规库、法务知识库、ima 企业合规知识库）…','正在同步知识库最新法规与制度内容…','AI 正在按来源提炼制度条款与配套规则…'], getTimer:() => kbTimer, setTimer:t => { kbTimer = t; } });
      /* 方式四：第三方系统（OA、E10 等业务系统） */
      bindSyncSource({ prefix:'sys', presets:SYS_PRESETS, progress:'npSysProgress', btn:'npSysGenerate', draft:'npSysDraft', merged:'npSysMerged', fill:'npSysFill', pct:'npSysPct', stageText:'npSysStageText', list:'npSysDraftList', count:'npSysDraftCount', back:'npSysBack', confirm:'npSysConfirm',
        steps:['正在连接 E10、OA、合同管理系统等业务系统…','正在同步业务系统中的制度与用印要求…','AI 正在按系统来源提炼制度条款与配套规则…'], getTimer:() => sysTimer, setTimer:t => { sysTimer = t; } });
'''
s = s[:i] + new_js + s[j:]

assert s != orig
io.open(WS, 'w', encoding='utf-8', newline='').write(s)
print('modal patched', len(orig), '->', len(s))
# diagnostics
for kw in ['npLaw', '法律规章制度', '第三方知识库', '手动同步']:
    print(kw, s.count(kw))
