/* 演示角色菜单显隐 + 顶部身份切换 + 徽标联动（印章管控相关页面共用） */
(function () {
  var page = '';
  try { page = decodeURIComponent(location.pathname.split('/').pop() || ''); } catch (e) {}
  var nav = document.querySelector('.sidebar .nav');

  /* 印章管理页面固定为印章管理员视角；其余带侧栏的演示页未指定角色时也默认印章管理员 */
  var SEAL_FIXED = {
    'index-seal-list.html': 1,
    'index-seal-approval-list.html': 1,
    'index-seal-risk-list.html': 1,
    'index-seal-face-approval.html': 1,
    'index-seal-face-change.html': 1
  };
  var role = 'all';
  try { role = sessionStorage.getItem('demoRole') || 'all'; } catch (e) {}
  if (role !== 'policyAdmin' && role !== 'sealAdmin') role = 'all';
  if (nav) {
    if (SEAL_FIXED[page]) {
      role = 'sealAdmin';
      try { sessionStorage.setItem('demoRole', 'sealAdmin'); } catch (e) {}
    } else if (role === 'all') {
      var hadRole = false;
      try { hadRole = !!sessionStorage.getItem('demoRole'); } catch (e) {}
      if (!hadRole) {
        role = 'sealAdmin';
        try { sessionStorage.setItem('demoRole', 'sealAdmin'); } catch (e) {}
      }
    }
  }

  /* 印章管理员：无论当前页原侧栏是什么，统一只展示「印章管控 + 4 个二级菜单」 */
  if (nav && role === 'sealAdmin' && !nav.querySelector('.nav-sub a[href="index-seal-center.html"]')) {
    var picked = '';
    if (page === 'index-seal-center.html') picked = 'index-seal-center.html';
    else if (page === 'index-seal-list.html') picked = 'index-seal-list.html';
    else if (page === 'index-seal-approval-list.html' || page === 'index-seal-approval-created.html' || page === 'index-seal-approval-permission.html') picked = 'index-seal-approval-list.html';
    else if (page === 'index-seal-risk-list.html') picked = 'index-seal-risk-list.html';
    function sel(href) { return href === picked ? ' class="selected"' : ''; }
    nav.innerHTML =
      '<div class="nav-group expanded">' +
        '<div class="nav-main active"><span class="nav-icon">♟</span><span>印章管控</span><span class="nav-chevron">⌃</span></div>' +
        '<div class="nav-sub">' +
          '<a href="index-seal-center.html"' + sel('index-seal-center.html') + '>印控中心</a>' +
          '<a href="index-seal-list.html" onclick="try{sessionStorage.setItem(\'sealListRescan\',\'1\')}catch(e){}"' + sel('index-seal-list.html') + '>印章列表</a>' +
          '<a href="index-seal-approval-list.html"' + sel('index-seal-approval-list.html') + '>印章审批<span class="nav-badge" id="approvalBadge"></span></a>' +
          '<a href="index-seal-risk-list.html"' + sel('index-seal-risk-list.html') + '>印章风险<span class="nav-badge" id="riskBadge"></span></a>' +
        '</div>' +
      '</div>';
  }

  if (nav) {
    var sealGroup = null;
    Array.prototype.forEach.call(nav.children, function (el) {
      if (el.classList && el.classList.contains('nav-group') && el.querySelector && el.querySelector('a[href="index-seal-center.html"]')) sealGroup = el;
    });
    Array.prototype.forEach.call(nav.children, function (el) {
      var isSeal = el === sealGroup || (el.classList && el.classList.contains('nav-group') && el.id === 'sealNavGroup');
      var isPolicy = el.matches && el.matches('a.nav-main[href="index-optimized.html"]');
      var show = role === 'all' || (role === 'sealAdmin' && isSeal) || (role === 'policyAdmin' && isPolicy);
      el.style.display = show ? '' : 'none';
    });
    if (sealGroup && role === 'sealAdmin') sealGroup.classList.add('expanded');
  }
  document.body.classList.toggle('role-seal-admin', role === 'sealAdmin');
  document.body.classList.toggle('role-policy-admin', role === 'policyAdmin');

  /* 顶部身份切换：已有（印控中心）不重复添加；其余带侧栏页面在顶栏环境标识后加入统一下拉 */
  (function injectRoleSelect() {
    if (!nav || document.getElementById('roleSelect')) return;
    var topbar = document.querySelector('.topbar');
    if (!topbar) return;
    var env = topbar.querySelector('.env');
    if (!env) return;
    if (!document.getElementById('roleNavStyle')) {
      var st = document.createElement('style');
      st.id = 'roleNavStyle';
      st.textContent = '.role-select{margin-left:10px;height:28px;border:1px solid #d9e3f0;border-radius:4px;padding:0 7px;color:#334b6d;background:#f5f9ff;font-size:11.5px;outline:none;max-width:190px;}' +
        '.role-select:focus{border-color:#8eb9ee;}';
      document.head.appendChild(st);
    }
    var select = document.createElement('select');
    select.className = 'role-select';
    select.id = 'roleSelect';
    select.setAttribute('aria-label', '演示角色');
    select.title = '演示角色：印章管理员仅显示印章管控菜单；切换后返回制度管理主页应用';
    select.innerHTML = '<option value="sealAdmin">演示角色：印章管理员</option>' +
      '<option value="policyAdmin">演示角色：制度管理员</option>' +
      '<option value="all">演示角色：全部菜单</option>';
    select.value = role;
    select.addEventListener('change', function () {
      try { sessionStorage.setItem('demoRole', select.value); } catch (e) {}
      location.href = 'index-optimized.html';
    });
    env.insertAdjacentElement('afterend', select);
  })();

  var resolved = false;
  try { resolved = sessionStorage.getItem('sealRiskResolved') === '1'; } catch (e) {}
  var pending = null, done = null;
  try {
    pending = JSON.parse(sessionStorage.getItem('sealApprovalPending') || 'null');
    done = JSON.parse(sessionStorage.getItem('sealApprovalDone') || 'null');
  } catch (e) {}
  var hasPending = !!(pending && pending.status !== '已通过' && pending.status !== '已拒绝');
  var hasDone = !!(done && !hasPending);

  var approvalBadges = document.querySelectorAll('.nav-sub a[href="index-seal-approval-list.html"] .nav-badge, #approvalBadge');
  Array.prototype.forEach.call(approvalBadges, function (b) {
    if (hasPending) { b.textContent = '1'; b.style.display = ''; }
    else { b.style.display = 'none'; }
  });

  var riskBadges = document.querySelectorAll('.nav-sub a[href="index-seal-risk-list.html"] .nav-badge, #riskBadge');
  var riskCount = resolved ? 5 : 6;
  Array.prototype.forEach.call(riskBadges, function (b) {
    b.textContent = String(riskCount);
    b.style.display = riskCount > 0 ? '' : 'none';
  });
})();
