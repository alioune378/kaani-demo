/* Kaani demo: menu, cart (localStorage), order request, shop filters, search, forms. */
(function () {
  'use strict';
  var K = window.KAANI || { base: '', products: [] };
  var KEY = 'kaani.cart.v1';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var bySlug = {}; K.products.forEach(function (p) { bySlug[p.slug] = p; });

  function store(get, val) {
    try { if (get) return JSON.parse(localStorage.getItem(KEY) || '[]'); localStorage.setItem(KEY, JSON.stringify(val)); }
    catch (e) { return get ? (window.__kaaniCart || []) : (window.__kaaniCart = val); }
  }
  function cart() { return store(true); }
  function save(c) { store(false, c); render(); }

  /* menu */
  var menuBtn = $('[data-menu]'), mnav = $('#mnav');
  if (menuBtn) menuBtn.addEventListener('click', function () {
    var open = menuBtn.getAttribute('aria-expanded') === 'true';
    menuBtn.setAttribute('aria-expanded', String(!open));
    menuBtn.setAttribute('aria-label', open ? 'Open menu' : 'Close menu');
    mnav.hidden = open;
  });

  /* toast */
  var toastEl = $('[data-toast]'), toastT;
  function toast(msg, action) {
    toastEl.innerHTML = '';
    var s = document.createElement('span'); s.textContent = msg; toastEl.appendChild(s);
    if (action) { var b = document.createElement('button'); b.type = 'button'; b.textContent = 'View cart'; b.addEventListener('click', openCart); toastEl.appendChild(b); }
    toastEl.hidden = false; clearTimeout(toastT); toastT = setTimeout(function () { toastEl.hidden = true; }, 3200);
  }

  /* cart drawer */
  var drawer = $('[data-cart]'), scrim = $('[data-scrim]'), lastFocus;
  function openCart() {
    lastFocus = document.activeElement; toastEl.hidden = true; drawer.classList.add('is-open'); drawer.setAttribute('aria-hidden', 'false');
    scrim.hidden = false; document.body.style.overflow = 'hidden';
    setTimeout(function () { $('[data-cart-close]').focus(); }, 50);
  }
  function closeCart() {
    drawer.classList.remove('is-open'); drawer.setAttribute('aria-hidden', 'true'); scrim.hidden = true; document.body.style.overflow = '';
    if (lastFocus) lastFocus.focus();
  }
  $$('[data-cart-open]').forEach(function (b) { b.addEventListener('click', openCart); });
  $('[data-cart-close]').addEventListener('click', closeCart);
  scrim.addEventListener('click', closeCart);
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape') { if (drawer.classList.contains('is-open')) closeCart(); if (!searchEl.hidden) closeSearch(); }
  });

  function add(slug, qty) {
    var c = cart(), item = c.filter(function (i) { return i.slug === slug; })[0];
    if (item) item.qty = Math.min(24, item.qty + qty); else c.push({ slug: slug, qty: qty });
    save(c);
    var p = bySlug[slug]; toast((qty > 1 ? qty + ' × ' : '') + (p ? p.name : 'Item') + ' added to your cart', true);
  }
  function setQty(slug, qty) {
    var c = cart().map(function (i) { if (i.slug === slug) i.qty = qty; return i; }).filter(function (i) { return i.qty > 0; });
    save(c);
  }

  function render() {
    var c = cart(), n = c.reduce(function (a, i) { return a + i.qty; }, 0);
    $$('[data-cart-count]').forEach(function (el) { el.textContent = n; el.hidden = n === 0; });
    var list = $('[data-cart-list]'); list.innerHTML = '';
    c.forEach(function (i) {
      var p = bySlug[i.slug]; if (!p) return;
      var li = document.createElement('li'); li.className = 'cart-item';
      li.innerHTML = '<img alt="" src="' + K.base + 'assets/img/' + p.img_card + '"><div><h3></h3><p></p></div>' +
        '<div class="qty"><button type="button" aria-label="Decrease">−</button><input type="number" min="0" max="24" aria-label="Quantity"><button type="button" aria-label="Increase">+</button></div>' +
        '<button type="button" class="remove">Remove</button>';
      li.querySelector('h3').textContent = p.name;
      li.querySelector('p').textContent = money(p.price) + ' · ' + p.tagline + (p.slug === 'trio' ? '' : ' · 5.2 oz');
      var inp = li.querySelector('input'); inp.value = i.qty;
      var btns = li.querySelectorAll('.qty button');
      btns[0].addEventListener('click', function () { setQty(i.slug, i.qty - 1); });
      btns[1].addEventListener('click', function () { setQty(i.slug, Math.min(24, i.qty + 1)); });
      inp.addEventListener('change', function () { setQty(i.slug, Math.max(0, Math.min(24, parseInt(inp.value, 10) || 0))); });
      li.querySelector('.remove').addEventListener('click', function () { setQty(i.slug, 0); });
      list.appendChild(li);
    });
    var sub = c.reduce(function (a, i) { var p = bySlug[i.slug]; return a + (p && p.price ? p.price * i.qty : 0); }, 0);
    $$('[data-cart-subtotal]').forEach(function (el) { el.textContent = money(sub); });
    var empty = c.length === 0;
    $('[data-cart-empty]').hidden = !empty; $('[data-cart-note]').hidden = empty; $('[data-order-form]').hidden = empty;
    $('[data-order-items]').value = c.map(function (i) { var p = bySlug[i.slug]; return i.qty + ' x ' + (p ? p.name + ' (' + money(p.price) + ')' : i.slug); }).join('; ') + (empty ? '' : ' | Subtotal ' + money(sub));
  }
  function money(v) { return '$' + (v || 0).toFixed(2); }

  $$('[data-add]').forEach(function (b) {
    b.addEventListener('click', function () {
      var q = 1;
      if (b.hasAttribute('data-with-qty')) { var inp = $('[data-qty-input]'); q = Math.max(1, Math.min(24, parseInt(inp.value, 10) || 1)); }
      add(b.getAttribute('data-add'), q);
    });
  });
  var qi = $('[data-qty-input]');
  if (qi) {
    $('[data-qty-dec]').addEventListener('click', function () { qi.value = Math.max(1, (parseInt(qi.value, 10) || 1) - 1); });
    $('[data-qty-inc]').addEventListener('click', function () { qi.value = Math.min(24, (parseInt(qi.value, 10) || 1) + 1); });
  }

  /* forms (Netlify Forms; success only on a 2xx response) */
  function encode(form) {
    var fd = new FormData(form), parts = [];
    fd.forEach(function (v, k) { parts.push(encodeURIComponent(k) + '=' + encodeURIComponent(v)); });
    return parts.join('&');
  }
  function wire(form, onOk) {
    if (!form) return;
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var msg = form.querySelector('[data-form-msg]'); msg.className = 'form-msg'; msg.textContent = '';
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var btn = form.querySelector('[type=submit]'); btn.disabled = true;
      fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: encode(form) })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          msg.classList.add('is-ok'); onOk(msg); form.reset();
        })
        .catch(function () { msg.classList.add('is-err'); msg.textContent = 'Sorry, that did not go through. Please email ' + (form.name === 'order-request' ? 'orders@diorshomemade.com' : 'dior@diorshomemade.com') + '.'; })
        .then(function () { btn.disabled = false; });
    });
  }
  wire($('[data-order-form]'), function (msg) {
    msg.textContent = 'Thank you! Your order request was sent. Dior will reply by email with the total and delivery details.';
    store(false, []); setTimeout(render, 2500);
    $$('[data-cart-count]').forEach(function (el) { el.hidden = true; });
  });
  wire($('[data-contact-form]'), function (msg) { msg.textContent = 'Thank you! Your message was sent. We will reply by email.'; });

  /* shop filters */
  var grid = $('[data-grid]');
  if (grid) {
    var heat = 'all';
    function apply() {
      var fams = $$('[data-family-filter]:checked').map(function (c) { return c.value; });
      var shown = 0;
      $$('[data-product]', grid).forEach(function (card) {
        var ok = (heat === 'all' || card.getAttribute('data-heat') === heat) && (!fams.length || fams.indexOf(card.getAttribute('data-family')) > -1);
        card.hidden = !ok; if (ok) shown++;
      });
      $('[data-count]').textContent = shown + (shown === 1 ? ' sauce' : ' sauces');
      $('[data-none]').hidden = shown > 0;
    }
    $$('[data-heat-filter]').forEach(function (b) {
      b.addEventListener('click', function () {
        heat = b.getAttribute('data-heat-filter');
        $$('[data-heat-filter]').forEach(function (x) { x.classList.toggle('is-on', x === b); x.setAttribute('aria-pressed', String(x === b)); });
        apply();
      });
    });
    $$('[data-family-filter]').forEach(function (c) { c.addEventListener('change', apply); });
    $('[data-clear-filters]').addEventListener('click', function () {
      $$('[data-family-filter]').forEach(function (c) { c.checked = false; });
      $('[data-heat-filter="all"]').click();
    });
    $('[data-sort]').addEventListener('change', function (ev) {
      var cards = $$('[data-product]', grid), v = ev.target.value;
      var order = ['diors-classic', 'salma', 'chanah'];
      cards.sort(function (a, b) {
        var ha = +a.getAttribute('data-heat'), hb = +b.getAttribute('data-heat');
        if (v === 'heat-asc') return ha - hb;
        if (v === 'heat-desc') return hb - ha;
        if (v === 'name') return a.getAttribute('data-name').localeCompare(b.getAttribute('data-name'));
        return 0;
      });
      if (v === 'featured') cards.sort(function (a, b) { return order.indexOf(slugOf(a)) - order.indexOf(slugOf(b)); });
      cards.forEach(function (c) { grid.appendChild(c); });
    });
    function slugOf(card) { return card.querySelector('[data-add]').getAttribute('data-add'); }
  }

  /* search */
  var searchEl = $('[data-search]'), sInput = $('[data-search-input]'), sResults = $('[data-search-results]');
  function openSearch() { searchEl.hidden = false; sInput.value = ''; results(''); setTimeout(function () { sInput.focus(); }, 30); }
  function closeSearch() { searchEl.hidden = true; }
  function results(q) {
    q = q.trim().toLowerCase(); sResults.innerHTML = '';
    var extra = { 'diors-classic': 'ginger habanero onion lemon very hot', salma: 'garlic hot', chanah: 'dijon habanero cilantro lemon medium tangy', trio: 'bundle gift pack all three' };
    K.products.filter(function (p) {
      return !q || (p.name + ' ' + p.tagline + ' ' + p.heat_label + ' ' + p.family + ' ' + (extra[p.slug] || '')).toLowerCase().indexOf(q) > -1;
    }).forEach(function (p) {
      var li = document.createElement('li'), a = document.createElement('a');
      a.href = K.base + (p.slug === 'trio' ? 'shop/#trio' : 'shop/' + p.slug + '/');
      a.innerHTML = '<img alt="" src="' + K.base + 'assets/img/' + p.img_card + '"><span><strong></strong><span></span></span>';
      a.querySelector('strong').textContent = p.name; a.querySelector('span span').textContent = p.tagline + ' · ' + p.heat_label;
      a.addEventListener('click', closeSearch);
      li.appendChild(a); sResults.appendChild(li);
    });
    if (!sResults.children.length) { var li = document.createElement('li'); li.className = 'muted'; li.style.padding = '10px'; li.textContent = 'No sauces match "' + q + '".'; sResults.appendChild(li); }
  }
  $$('[data-search-open]').forEach(function (b) { b.addEventListener('click', openSearch); });
  $('[data-search-close]').addEventListener('click', closeSearch);
  searchEl.addEventListener('click', function (ev) { if (ev.target === searchEl) closeSearch(); });
  sInput.addEventListener('input', function () { results(sInput.value); });

  render();
})();
