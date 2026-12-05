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

  var orderDone = false;
  function shipping() {
    var f = $('[data-order-form]'); if (!f) return { cost: 0, label: '' };
    var del = f.querySelector('[name=delivery]:checked') || f.querySelector('[name=delivery]');
    if (del && del.value === 'Pickup') return { cost: 0, label: 'pickup' };
    var sel = $('[data-country]'), opt = sel && sel.options[sel.selectedIndex];
    var zone = opt ? opt.getAttribute('data-zone') : 'US';
    return { cost: (K.ship || {})[zone] || 0, label: zone === 'US' ? 'U.S. flat rate' : 'Canada & Europe flat rate' };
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
      li.querySelector('.qty button').setAttribute('aria-label', 'Decrease ' + p.name);
      li.querySelectorAll('.qty button')[1].setAttribute('aria-label', 'Increase ' + p.name);
      inp.setAttribute('aria-label', p.name + ' quantity');
      li.querySelector('.remove').setAttribute('aria-label', 'Remove ' + p.name);
      var btns = li.querySelectorAll('.qty button');
      btns[0].addEventListener('click', function () { setQty(i.slug, i.qty - 1); });
      btns[1].addEventListener('click', function () { setQty(i.slug, Math.min(24, i.qty + 1)); });
      inp.addEventListener('change', function () { setQty(i.slug, Math.max(0, Math.min(24, parseInt(inp.value, 10) || 0))); });
      li.querySelector('.remove').addEventListener('click', function () { setQty(i.slug, 0); });
      list.appendChild(li);
    });
    var sub = c.reduce(function (a, i) { var p = bySlug[i.slug]; return a + (p && p.price ? p.price * i.qty : 0); }, 0);
    $$('[data-cart-subtotal]').forEach(function (el) { el.textContent = money(sub); });
    var ship = shipping(); var total = sub + ship.cost;
    $$('[data-cart-shipping]').forEach(function (el) { el.textContent = money(ship.cost); });
    $$('[data-ship-label]').forEach(function (el) { el.textContent = ship.label ? '(' + ship.label + ')' : ''; });
    $$('[data-cart-total]').forEach(function (el) { el.textContent = money(total); });
    var shEl = $('[data-order-shipping]'); if (shEl) shEl.value = money(ship.cost) + (ship.label ? ' (' + ship.label + ')' : '');
    var toEl = $('[data-order-total]'); if (toEl) toEl.value = money(total);
    var empty = c.length === 0;
    if (!empty) { orderDone = false; $('[data-order-done]').hidden = true; }
    $('[data-cart-empty]').hidden = !empty || orderDone; $('[data-cart-note]').hidden = empty; $('[data-order-form]').hidden = empty;
    var subEl = $('[data-order-subtotal]'); if (subEl) subEl.value = money(sub);
    $('[data-order-items]').value = c.map(function (i) { var p = bySlug[i.slug]; return i.qty + ' x ' + (p ? p.name + ' (' + money(p.price) + ')' : i.slug); }).join('; ') + (empty ? '' : ' | Subtotal ' + money(sub));
  }
  function esc(t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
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
          var data = new FormData(form); msg.classList.add('is-ok'); onOk(msg, data); form.reset(); syncDelivery();
        })
        .catch(function () { msg.classList.add('is-err'); msg.textContent = 'Sorry, that did not go through. Please email ' + (form.name === 'order-request' ? 'orders@diorshomemade.com' : 'dior@diorshomemade.com') + '.'; })
        .then(function () { btn.disabled = false; });
    });
  }
  /* delivery: address only for shipping */
  function syncDelivery() {
    var f = $('[data-order-form]'); if (!f) return;
    var ship = (f.querySelector('[data-delivery]:checked') || {}).value !== 'Pickup';
    $('[data-addr]').hidden = !ship; $('[data-pickup-note]').hidden = ship;
    $$('[data-addr-req]').forEach(function (el) { el.required = ship; el.disabled = !ship; });
    var sel = $('[data-country]'); var c = sel ? sel.value : 'US', us = c === 'US';
    $('[data-us-only]').hidden = !us; $('[data-intl-only]').hidden = us;
    var st = $('[data-us-req]'); st.required = ship && us; st.disabled = !ship || !us;
    var rg = $('#o-region'); rg.required = ship && c === 'CA'; $('[data-region-opt]').hidden = c === 'CA';
    var z = $('[data-zip]'); $('[data-zip-label]').textContent = us ? 'ZIP code' : 'Postal code';
    if (us) { z.setAttribute('pattern', '[0-9]{5}(-[0-9]{4})?'); z.setAttribute('inputmode', 'numeric'); }
    else { z.removeAttribute('pattern'); z.removeAttribute('inputmode'); }
    if (typeof render === 'function') render();
  }
  var cSel = $('[data-country]'); if (cSel) cSel.addEventListener('change', syncDelivery);
  $$('[data-delivery]').forEach(function (r) { r.addEventListener('change', syncDelivery); });
  syncDelivery();
  wire($('[data-order-form]'), function (msg, data) {
    var lines = cart().map(function (i) { var p = bySlug[i.slug]; return p ? '<li><span>' + i.qty + ' × ' + esc(p.name) + '</span><span>' + money(p.price * i.qty) + '</span></li>' : ''; }).join('');
    var cs = $('[data-country]'), cname = cs ? cs.options[cs.selectedIndex].text : '';
    var where = data.get('delivery') === 'Pickup' ? 'Local pickup' : 'Ship to ' + esc([data.get('address_street'), data.get('address_unit'), data.get('address_city'), ((data.get('address_state') || data.get('address_region') || '') + ' ' + data.get('address_zip')).trim(), cname].filter(Boolean).join(', '));
    var done = $('[data-order-done]'); msg.textContent = '';
    done.innerHTML = '<h3>Order request sent</h3><p><strong>Thank you, ' + esc(data.get('name')) + '! Your order request was sent.</strong></p>' +
      '<ul class="confirm__list">' + lines + '<li><span>Subtotal</span><span>' + esc(data.get('subtotal')) + '</span></li>' +
      '<li><span>Shipping</span><span>' + esc((data.get('shipping') || '').replace(/ \(.*\)/, '')) + '</span></li>' +
      '<li class="confirm__sub"><span>Total</span><span>' + esc(data.get('total')) + '</span></li></ul>' +
      '<p>' + where + '</p><p>Dior will email <b>' + esc(data.get('email')) + '</b> to confirm your order' + (data.get('delivery') === 'Pickup' ? ' and pickup details' : '') + ' and how to pay. Nothing has been charged.</p>' +
      '<a class="btn btn--red" href="' + K.base + 'shop/">Continue shopping</a>';
    store(false, []); orderDone = true; render(); done.hidden = false; done.focus();
  });
  wire($('[data-contact-form]'), function (msg) { msg.textContent = 'Thank you! Your message was sent. We will reply by email.'; });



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
