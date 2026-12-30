new Promise(function (res) {
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[data-a^="go:"]'));
  var tab = tabs.filter(function (e) { return (e.innerText || '').indexOf('总览') >= 0; })[0] || tabs[0];
  if (tab) tab.click();
  setTimeout(function () {
    var main = document.querySelector('main') || document.querySelector('#main') || document.querySelector('.main') || document.body;
    var acts = Array.prototype.slice.call(document.querySelectorAll('[data-a]')).map(function (e) {
      var r = e.getBoundingClientRect();
      return { a: e.getAttribute('data-a'), tag: e.tagName, cls: (e.className || '').toString().slice(0, 60), txt: (e.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 70), vis: r.width > 0 && r.height > 0 };
    }).filter(function (x) { return x.vis; });
    res({
      tabs: tabs.map(function (e) { return [e.getAttribute('data-a'), (e.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 30)]; }),
      mainId: main.id || main.className,
      text: (main.innerText || '').slice(0, 9000),
      acts: acts.slice(0, 120)
    });
  }, 700);
})
