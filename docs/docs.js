/* openc99.com/docs search. Loads /docs/data/index.tsv (generated in cx-pkgs by
   tools/gen-api-docs.cx), builds an in-memory SQLite table with sql.js and answers each
   keystroke with one SQL query, as NomadCraft's explorer does. If WebAssembly is unavailable
   the same ranking runs as a plain JS filter. The index format is engine-neutral: a cx-built
   engine can replace sql.js later without touching the data. */
(function () {
  'use strict';
  var me = document.currentScript;
  var T = function (k, v) {
    var s = me.getAttribute('data-t-' + k) || '';
    for (var x in v) s = s.split('{' + x + '}').join(v[x]);
    return s;
  };
  var LIMIT = 200;
  var $ = function (id) { return document.getElementById(id); };
  var q = $('q'), stat = $('stat'), list = $('results'), more = $('more'), empty = $('empty'),
      browse = $('browse'), pkgSel = $('pkg');
  var IDX = [], DB = null, state = { q: '', layer: '', kind: '', pkg: '' }, sel = -1;
  var KORD = { module: 0, fn: 1, builtin: 1, posix: 2, intrinsic: 2, type: 2, 'const': 3 };

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function slug(s) { return s.toLowerCase().replace(/[^a-z0-9_-]/g, ''); }
  function href(r) {
    var dir = r.pkg.split('/'), page = '/docs/p/' + dir[0] + '-' + dir[1] + '.html';
    return page + '#' + slug(r.kind === 'module' ? r.module : r.name);
  }

  /* the two lines a program copies to take a function from its module */
  var KW = ' auto break case char const continue default do double else enum extern float for goto if inline int long register restrict return short signed sizeof static struct switch typedef union unsigned void volatile while ';
  function useLines(m, n) {
    var a = m.split('.').pop();
    if (KW.indexOf(' ' + a + ' ') >= 0) a += '_mod';
    return '#pragma cx use ' + m + ' as ' + a + '\n#pragma cx use ' + m + '::' + n;
  }

  function parse(text) {
    var lines = text.split('\n'), head = lines[0].split('\t'), out = [];
    for (var i = 1; i < lines.length; i++) {
      if (!lines[i]) continue;
      var f = lines[i].split('\t'), r = {};
      for (var j = 0; j < head.length; j++) r[head[j]] = f[j] || '';
      r.id = out.length;
      r.lname = r.name.toLowerCase();
      r.h = (r.name + ' ' + r.module + ' ' + r.sig + ' ' + r.summary).toLowerCase();
      out.push(r);
    }
    return out;
  }

  function buildDb(SQL) {
    var db = new SQL.Database();
    db.run('create table api(id integer primary key,kind text,korder int,layer text,pkg text,lname text,h text)');
    var st = db.prepare('insert into api values(?,?,?,?,?,?,?)');
    db.run('begin');
    IDX.forEach(function (r) { st.run([r.id, r.kind, KORD[r.kind] === undefined ? 3 : KORD[r.kind], r.layer, r.pkg, r.lname, r.h]); });
    db.run('commit');
    st.free();
    db.run('create index api_kind on api(kind,layer,pkg)');
    return db;
  }

  function tokens(s) { return s.toLowerCase().split(/\s+/).filter(Boolean); }

  /* rank: exact name, name prefix, name contains, other text; then kind, name length, name */
  function searchSql(tk) {
    var sql = ' from api where 1', args = [];
    if (state.layer) { sql += ' and layer=?'; args.push(state.layer); }
    if (state.kind) { sql += ' and kind=?'; args.push(state.kind); }
    if (state.pkg) { sql += ' and pkg=?'; args.push(state.pkg); }
    tk.forEach(function (t) { sql += ' and instr(h,?)>0'; args.push(t); });
    var c = DB.prepare('select count(*)' + sql); c.bind(args); c.step();
    var total = c.get()[0]; c.free();
    var t0 = tk[0] || '';
    var st = DB.prepare('select id' + sql + ' order by case when lname=? then 0 when substr(lname,1,length(?))=? then 1' +
      ' when instr(lname,?)>0 then 2 else 3 end, korder, length(lname), lname limit ' + LIMIT);
    st.bind(args.concat([t0, t0, t0, t0]));
    var ids = [];
    while (st.step()) ids.push(IDX[st.get()[0]]);
    st.free();
    return { total: total, rows: ids };
  }

  function searchJs(tk) {
    var t0 = tk[0] || '', all = IDX.filter(function (r) {
      return (!state.layer || r.layer === state.layer) && (!state.kind || r.kind === state.kind) &&
        (!state.pkg || r.pkg === state.pkg) && tk.every(function (t) { return r.h.indexOf(t) >= 0; });
    });
    var rank = function (r) {
      return r.lname === t0 ? 0 : r.lname.indexOf(t0) === 0 ? 1 : r.lname.indexOf(t0) >= 0 ? 2 : 3;
    };
    all.sort(function (a, b) {
      return rank(a) - rank(b) || (KORD[a.kind] === undefined ? 3 : KORD[a.kind]) - (KORD[b.kind] === undefined ? 3 : KORD[b.kind]) || a.lname.length - b.lname.length ||
        (a.lname < b.lname ? -1 : a.lname > b.lname ? 1 : 0);
    });
    return { total: all.length, rows: all.slice(0, LIMIT) };
  }

  function mark(name, t0) {
    var i = name.toLowerCase().indexOf(t0);
    if (!t0 || i < 0) return esc(name);
    return esc(name.slice(0, i)) + '<mark>' + esc(name.slice(i, i + t0.length)) + '</mark>' + esc(name.slice(i + t0.length));
  }

  function run() {
    var tk = tokens(state.q);
    var filtered = state.layer || state.kind || state.pkg;
    sel = -1;
    if (!tk.length && !filtered) {
      list.hidden = more.hidden = empty.hidden = true;
      browse.hidden = false;
      stat.textContent = '';
      return;
    }
    browse.hidden = true;
    var t = performance.now(), res;
    try { res = DB ? searchSql(tk) : searchJs(tk); } catch (e) { DB = null; res = searchJs(tk); }
    var ms = (performance.now() - t).toFixed(1);
    stat.innerHTML = T('count', { n: '<b>' + res.total + '</b>', ms: ms, engine: DB ? 'sql.js' : 'JS' });
    list.innerHTML = res.rows.map(function (r) {
      var use = r.kind === 'fn' && r.layer !== 'base' && r.module.indexOf('.') > 0 ? '<pre class="use"><code>' + esc(useLines(r.module, r.name)) + '</code></pre>' : '';
      return '<li><a href="' + esc(href(r)) + '"><div class="r-head"><span class="r-name">' + mark(r.name, tk[0] || '') +
        '</span><span class="chip k-' + r.kind + '">' + r.kind + '</span>' +
        (r.kind === 'module' ? '' : '<span class="chip">' + esc(r.module) + '</span>') +
        '<span class="chip">' + esc(r.layer) + '</span></div>' +
        (r.sig ? '<div class="r-sig">' + esc(r.sig) + '</div>' : '') +
        (r.summary ? '<div class="r-sum">' + esc(r.summary) + '</div>' : '') + '</a>' + use + '</li>';
    }).join('');
    list.hidden = !res.rows.length;
    empty.hidden = !!res.rows.length;
    more.hidden = res.total <= LIMIT;
    more.textContent = T('more', { n: LIMIT });
  }

  function syncUrl() {
    var p = new URLSearchParams();
    ['q', 'layer', 'kind', 'pkg'].forEach(function (k) { if (state[k]) p.set(k, state[k]); });
    var s = p.toString();
    history.replaceState(null, '', location.pathname + (s ? '?' + s : ''));
  }

  function setSeg(f, v) {
    state[f] = v;
    document.querySelectorAll('.seg[data-f="' + f + '"] button').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.getAttribute('data-v') === v));
    });
  }

  function renderBrowse() {
    var pk = {};
    IDX.forEach(function (r) {
      var p = pk[r.pkg] || (pk[r.pkg] = { pkg: r.pkg, layer: r.layer, mods: 0, fns: 0, sum: '', names: [] });
      if (r.kind === 'module') {
        p.mods++;
        p.names.push(r.module);
        /* the package's own module (json.json, kv.kv) speaks for it; otherwise list module names */
        if (r.module.split('.').pop() === r.pkg.split('/')[1] && r.summary) p.sum = r.summary;
        if (!p.first && r.summary) p.first = r.summary;
      }
      if (r.kind === 'fn' || r.kind === 'builtin' || r.kind === 'intrinsic') p.fns++;
    });
    var keys = Object.keys(pk).sort();
    pkgSel.innerHTML += keys.map(function (k) { return '<option value="' + esc(k) + '">' + esc(k) + '</option>'; }).join('');
    browse.innerHTML = ['base', 'std', 'pkgs'].map(function (layer) {
      return '<h2>' + esc(T(layer, {})) + '</h2><div class="grid">' + keys.filter(function (k) { return pk[k].layer === layer; })
        .map(function (k) {
          var p = pk[k], d = k.split('/');
          return '<a href="/docs/p/' + d[0] + '-' + d[1] + '.html"><b>' + esc(k) + '</b><span>' +
            esc(T(p.mods === 1 ? 'mod1' : 'mods', { n: p.mods })) + ' · ' + esc(T(p.fns === 1 ? 'fn1' : 'fns', { n: p.fns })) + '</span>' +
            '<p>' + esc(p.sum || (p.mods === 1 && p.first) || p.names.join(' · ')) + '</p></a>';
        }).join('') + '</div>';
    }).join('');
  }

  function wire() {
    var p = new URLSearchParams(location.search);
    q.value = state.q = p.get('q') || '';
    setSeg('layer', p.get('layer') || '');
    setSeg('kind', p.get('kind') || '');
    state.pkg = p.get('pkg') || '';
    pkgSel.value = state.pkg;
    q.addEventListener('input', function () { state.q = q.value; syncUrl(); run(); });
    document.querySelectorAll('.seg button').forEach(function (b) {
      b.addEventListener('click', function () {
        setSeg(b.parentNode.getAttribute('data-f'), b.getAttribute('data-v'));
        syncUrl(); run();
      });
    });
    pkgSel.addEventListener('change', function () { state.pkg = pkgSel.value; syncUrl(); run(); });
    document.addEventListener('keydown', function (e) {
      var a = document.activeElement;
      if (e.key === '/' && !/INPUT|SELECT|TEXTAREA/.test(a.tagName)) { e.preventDefault(); q.focus(); q.select(); return; }
      if (a !== q) return;
      var links = list.querySelectorAll('li > a');
      if (e.key === 'Escape') { q.value = state.q = ''; syncUrl(); run(); return; }
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        if (!links.length) return;
        e.preventDefault();
        if (sel >= 0 && links[sel]) links[sel].classList.remove('sel');
        sel = Math.max(0, Math.min(links.length - 1, sel + (e.key === 'ArrowDown' ? 1 : -1)));
        links[sel].classList.add('sel');
        links[sel].scrollIntoView({ block: 'nearest' });
      }
      if (e.key === 'Enter' && links.length) location.href = links[Math.max(sel, 0)].href;
    });
  }

  function footer(meta) {
    var l = meta.split('\n'), f = (l[1] || '').split('\t');
    if (!f[0]) return;
    var p = document.createElement('p');
    p.style.margin = '6px 0 0';
    p.innerHTML = esc(T('built', { commit: f[0].slice(0, 12), cx: f[4] || '?', rows: f[3], pages: f[1] }))
      .replace(esc(f[0].slice(0, 12)), '<a href="https://github.com/partnernetsoftware/cx-pkgs/commit/' + esc(f[0]) + '"><code>' + esc(f[0].slice(0, 12)) + '</code></a>');
    $('foot').appendChild(p);
  }

  wire();
  var get = function (u) { return fetch(u).then(function (r) { if (!r.ok) throw new Error(u); return r.text(); }); };
  var sqlReady = typeof initSqlJs === 'function'
    ? initSqlJs({ locateFile: function (f) { return '/docs/vendor/' + f; } }).catch(function () { return null; })
    : Promise.resolve(null);
  Promise.all([get('/docs/data/index.tsv'), sqlReady, get('/docs/data/build.tsv').catch(function () { return ''; })])
    .then(function (v) {
      IDX = parse(v[0]);
      if (v[1]) { try { DB = buildDb(v[1]); } catch (e) { DB = null; } }
      renderBrowse();
      pkgSel.value = state.pkg;
      footer(v[2]);
      run();
    })
    .catch(function () { stat.textContent = 'Index failed to load.'; });
})();
