new Promise(function (res) {
  var q = function (s) { return document.querySelector(s); };
  var t = function (e) { return ((e && e.innerText) || '').replace(/\s+/g, ' ').trim(); };
  var tab = Array.prototype.slice.call(document.querySelectorAll('[data-a^="go:"]')).filter(function (e) { return (e.innerText || '').indexOf('总览') >= 0; })[0];
  if (tab) tab.click();
  setTimeout(function () {
    var out = {};
    try {
      out.pendingRules = db.r.filter(function (r) { return !source(r).deleted && source(r).v !== r.cv; }).map(function (r) { return { id: r.id, name: r.name, v: r.v, cv: r.cv, src: source(r).no + ' ' + source(r).title + ' v' + source(r).v }; });
      out.staleGroups = db.g.filter(function (g) { return stale(g) || bad(g); }).map(function (g) { return { id: g.id, name: g.name, stale: stale(g), bad: bad(g) }; });
      out.unusedRules = db.r.filter(unused).map(function (r) { return { id: r.id, name: r.name, v: r.v }; });
      out.gaps = db.c.filter(unmet).map(function (c) { return c.id + ' ' + c.title; });
      out.terms = typeof unused === 'function' ? String(unused).slice(0, 200) : 'no unused fn';
      out.staleDef = typeof stale === 'function' ? String(stale).slice(0, 200) : 'no stale fn';
      out.badDef = typeof bad === 'function' ? String(bad).slice(0, 200) : 'no bad fn';
    } catch (e) { out.err = String(e); }
    // 点制度命中率卡
    try {
      var hit = q('#ovKpiHit'); if (hit) hit.click();
      out.hitPanelTitle = t(q('#mask .head') || q('#mask h2'));
      out.hitPanel = t(q('#mask .body')).slice(0, 400);
      var close = q('#mask [data-a="close"]'); if (close) close.click();
    } catch (e) { out.errHit = String(e); }
    setTimeout(function () {
      // 点制度冲突数量
      try {
        var cf = q('#ovGovConflict'); if (cf) cf.click();
        out.conflictTitle = t(q('#mask .head') || q('#mask h2'));
        out.conflictBody = t(q('#mask .body')).slice(0, 500);
        var c2 = q('#mask [data-a="close"]'); if (c2) c2.click();
      } catch (e) { out.errConflict = String(e); }
      setTimeout(function () {
        // 点上半「待治理事项」卡 → 应滚动到制度治理与覆盖
        try {
          var gov = q('#ovKpiGov'); if (gov) { gov.scrollIntoView = function () { }; }
          // 切到运行排行「制度」
          var rk = document.querySelector('[data-a="rank:1"]'); if (rk) rk.click();
        } catch (e) { }
        setTimeout(function () {
          try {
            out.rankRows = Array.prototype.slice.call(document.querySelectorAll('#ranks tbody tr')).map(function (tr) { return t(tr); });
            out.rankHead = Array.prototype.slice.call(document.querySelectorAll('#ranks thead th')).map(function (th) { return t(th); });
          } catch (e) { }
          // 点 kpi:2（高风险阻断次数）看跳转到调用记录
          try {
            var k = document.querySelector('[data-a="kpi:2"]'); if (k) k.click();
          } catch (e) { }
          setTimeout(function () {
            try {
              out.afterKpi2 = (t(q('#main')) || '').slice(0, 320);
              out.drillChip = (t(q('#drill') || q('.drill') || q('#main .between'))) || '';
            } catch (e) { }
            res(out);
          }, 500);
        }, 500);
      }, 350);
    }, 350);
  }, 700);
})
