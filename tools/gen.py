"""Static site generator for the Kaani (Dior's Homemade) demo.

Run from the repo root:  python3 tools/gen.py
Writes HTML into site/ (Netlify publish directory). No dependencies.

Products are tagged with a `line` so new lines (juices, spices) can be added later
by appending to PRODUCTS and LINES; nothing about other lines is shown today.
"""
from pathlib import Path
from html import escape as e
import json, hashlib

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'
import os
# Public address of the site. Change to https://diorshomemade.com once the domain is connected.
BASE_URL = os.environ.get('KAANI_URL', 'https://kaanidemo.netlify.app').rstrip('/')
# Demo stays hidden from search engines. Set KAANI_LAUNCH=1 (and BASE_URL) at launch.
LAUNCH = os.environ.get('KAANI_LAUNCH') == '1'
# Shipping (confirmed by Dior, Dec 2026): flat rate per order.
SHIP_RATES = {'US': 14.00, 'INTL': 35.00}
PICKUP = False   # Dior is not sure about local pickup yet; set True to offer it again.
COUNTRIES = [('US', 'United States', 'US'), ('CA', 'Canada', 'INTL')] + [(c, n, 'INTL') for c, n in [
    ('AT', 'Austria'), ('BE', 'Belgium'), ('HR', 'Croatia'), ('CZ', 'Czechia'), ('DK', 'Denmark'), ('FI', 'Finland'), ('FR', 'France'),
    ('DE', 'Germany'), ('GR', 'Greece'), ('HU', 'Hungary'), ('IE', 'Ireland'), ('IT', 'Italy'), ('LU', 'Luxembourg'), ('NL', 'Netherlands'),
    ('NO', 'Norway'), ('PL', 'Poland'), ('PT', 'Portugal'), ('RO', 'Romania'), ('ES', 'Spain'), ('SE', 'Sweden'), ('CH', 'Switzerland'),
    ('GB', 'United Kingdom')]]
US_STATES = 'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()

BRAND = {
    'phone': '+1 (740) 956-3960', 'tel': '+17409563960',
    'whatsapp': 'https://wa.me/17409563960',
    'instagram': 'https://www.instagram.com/diorskaani/', 'ig_handle': '@diorskaani',
    'tiktok': 'https://www.tiktok.com/@diorskaani',
    'company': "Dior's Homemade LLC",
    'domain': 'diorshomemade.com',
    'email': 'dior@diorshomemade.com',
    'orders': 'orders@diorshomemade.com',
}

LINES = {'kaani': {'name': 'Kaani', 'kind': 'Hot sauces'}}

PRODUCTS = [   # Senegal flag order: green, yellow, red (mildest to hottest)
    {
        'slug': 'chanah', 'line': 'kaani', 'name': 'Chanah', 'tagline': 'Tangy Dijon habanero kick',
        'heat': 1, 'heat_label': 'Medium', 'family': 'Habanero', 'theme': 'green',
        'img': 'bottle-chanah.webp', 'img_card': 'bottle-chanah.webp',
        'short': 'Big-sister energy in a bottle: Dijon tang, fresh cilantro and a habanero kick that plays nice.',
        'desc': "Chanah is named after Dior's sister, who still makes the best version of it back home. Dijon brings the tang, cilantro and bell peppers bring the bright, and habanero brings a smooth, friendly heat. One taste and your plain old mustard is officially retired.",
        'notes': 'Tangy and bright up front, herby in the middle, with a warm habanero hug at the end.',
        'ingredients': 'Habanero peppers, bell peppers, fresh garlic, onions, cilantro, Dijon mustard, lemon juice, vinegar, salt and spices.',
        'use': 'Built to upgrade burgers, grilled steak, fried fish and all things veggies. Swap it for your everyday mustard.',
        'nick': 'The Sister Sauce',
        'about': "Named after my sister, who still makes the absolute best version of this Dijon-habanero Kaani (pepper) sauce back home. Built to upgrade burgers, grilled steak, fried fish, and all things veggies. Swap it for your everyday mustard.",
        'pairings': [('Burgers', 'Retire the mustard. Chanah on both buns, and your burger finally has a personality.', 'burger'),
                     ('Grilled steak and fried fish', 'Tangy heat that cuts right through a crispy fish fry or a smoky steak.', None),
                     ('All things veggies', 'The kind of kick that makes you go back for seconds of the vegetables.', None)],
    },
    {
        'slug': 'salma', 'line': 'kaani', 'name': 'Salma', 'tagline': 'Aromatic garlic heat punch',
        'heat': 2, 'heat_label': 'Hot', 'family': 'Garlic', 'theme': 'gold',
        'img': 'bottle-salma.webp', 'img_card': 'bottle-salma.webp',
        'short': "Mom's garlic-habanero recipe, the one she made by the tub for the whole neighborhood.",
        'desc': "Salma is named after Dior's mom, who taught her this recipe. Growing up, Mom made it by the tub and shared it with the neighbors and every visitor who walked through the door. Fresh garlic, onions and habanero with a cayenne punch: this is the bottle that ends up on everything.",
        'notes': 'Garlic first, then a warm build of habanero and cayenne, with a savory finish that keeps you reaching back.',
        'ingredients': 'Habanero peppers, cayenne powder, fresh garlic, onions, lemon juice, vinegar, salt and spices.',
        'use': 'An everyday go-to for wings, pizza, chicken, baked fish and tacos. Drizzle on all meal prep.',
        'nick': "Mom's Recipe",
        'about': "Named after my mom, who taught me this garlic-habanero Kaani (pepper) recipe. Growing up, she made tubs of it to share with our neighbors and every visitor who walked through our door. An everyday go-to for wings, pizza, chicken, baked fish, and tacos. Drizzle on all meal prep.",
        'pairings': [('Wings and chicken', 'Toss, lick your fingers, repeat.', 'wings'),
                     ('Pizza and tacos', 'Pizza night and taco night just got promoted.', 'taco'),
                     ('Meal prep', 'Same chicken and rice, whole new mood. Drizzle on all meal prep.', 'bowl')],
    },
    {
        'slug': 'diors-classic', 'line': 'kaani', 'name': "Dior's Classic", 'tagline': 'Zesty ginger fiery heat',
        'heat': 3, 'heat_label': 'Very hot', 'family': 'Ginger', 'theme': 'red',
        'img': 'bottle-diors-classic.webp', 'img_card': 'bottle-diors-classic-trio.webp',
        'short': 'The happy accident: fiery ginger-habanero heat her friends would not stop asking for.',
        'desc': "Dior created this one completely by accident, fell in love with it, then couldn't make it fast enough once her friends got a taste. Fresh ginger and habanero bring bold, zesty fire. It's the hottest of the three, so start with a few drops. You'll be back for more.",
        'notes': 'Zesty ginger up front, a wave of habanero fire, and a long, warm finish.',
        'ingredients': 'Habanero peppers, sunflower oil, fresh ginger, lemon juice, salt and spices.',
        'use': 'Bring the serious heat to ribs, pulled chicken, rice bowls, empanadas and eggs. A few drops go a long way.',
        'nick': 'The Happy Accident',
        'about': "Named after myself, I created this fiery ginger-habanero Kaani (pepper) recipe completely by accident, fell in love with it, and couldn't keep up once my friends tasted it and kept asking for more. Bring the serious heat to ribs, pulled chicken, rice bowls, empanadas, and eggs. A few drops go a long way.",
        'pairings': [('Ribs and pulled chicken', 'Barbecue night, now with serious heat.', None),
                     ('Rice bowls and empanadas', 'A few drops go a long way. Trust her on this one.', 'bowl'),
                     ('Eggs', 'Breakfast that wakes you up before the coffee does.', 'eggs')],
    },
]
PRICE = 10.99            # confirmed by Dior (Dec 2026)
TRIO_PRICE = 24.99
for _p in PRODUCTS: _p['price'] = PRICE
BY_SLUG = {p['slug']: p for p in PRODUCTS}
def money(v): return f'${v:,.2f}'
ACCENTS = {   # real ingredient cutouts per sauce (assets/img/ingredients/*.webp): (file, width%, left%, bottom%, rotation)
    'diors-classic': [('ginger', 58, 0, 0, -4), ('red-pepper', 46, 52, 8, -12)],
    'salma': [('garlic-bulb', 44, 10, 0, 0), ('garlic-clove', 26, 56, 2, -14)],
    'chanah': [('habanero-bowl', 46, 40, -6, 0), ('garlic-clove-2', 22, 14, 2, 12)],
}
HP_ACC = {   # product hero: ingredients beside the bottle, never over the label
    'diors-classic': [('ginger', 26, -2, 0, -4), ('red-pepper', 20, 78, 2, -12), ('chili-long', 14, 66, 0, 10)],
    'salma': [('garlic-bulb', 22, 0, 0, 0), ('garlic-clove', 11, 20, 0, -14), ('garlic-clove-2', 9, 82, 2, 12)],
    'chanah': [('habanero-bowl', 24, 76, -4, 0), ('garlic-clove-2', 10, 6, 2, 12)],
}
HERO_ACC = [('garlic-bulb', 12, -9, 0, 0), ('ginger', 15, 1, 0, 4), ('garlic-clove', 6, -1, 0, -18),
            ('red-pepper', 11, 86, 1, -10), ('chili-long', 10, 95, 0, 8), ('red-pepper-2', 7, 90, 10, 14)]
def accents(slug, cls='acc', items=None):
    out = []
    for name, w, left, bottom, rot in (items or ACCENTS[slug]):
        out.append(f'<img src="{rel("assets/img/ingredients/" + name + ".webp")}" alt="" class="{cls}__i" style="width:{w}%;left:{left}%;bottom:{bottom}%;transform:rotate({rot}deg)" loading="lazy" decoding="async">')
    return f'<span class="{cls}" aria-hidden="true">{"".join(out)}</span>'

THEMES = {'red': ('#8E1A1F', '#5E0F13'), 'gold': ('#E8A623', '#C17E0E'), 'green': ('#1F4A2C', '#12301C')}

RECIPES = [
    {'id': 'wings', 'title': 'Saucy oven wings', 'sauce': 'salma', 'food': 'wings',
     'steps': ['Season 2 lb of wings with salt, pepper and a little oil.',
               'Bake at 425°F for about 40 minutes, turning once, until crisp and cooked through.',
               "Toss hot wings with 3 tablespoons of Salma and a squeeze of lemon."]},
    {'id': 'shrimp', 'title': 'Garlic heat shrimp', 'sauce': 'salma', 'food': 'shrimp',
     'steps': ['Melt a tablespoon of butter in a hot pan.',
               'Add 1 lb of peeled shrimp and cook 2 minutes per side.',
               'Off the heat, stir in 2 tablespoons of Salma. Serve over rice.']},
    {'id': 'tacos', 'title': 'Weeknight tacos', 'sauce': 'salma', 'food': 'taco',
     'steps': ['Brown 1 lb of ground beef or chicken with onion, garlic and cumin.',
               'Warm tortillas and fill with the meat, lettuce, tomato and a little cheese.',
               'Finish each taco with a drizzle of Salma.']},
    {'id': 'burger', 'title': 'Tangy burger upgrade', 'sauce': 'chanah', 'food': 'burger',
     'steps': ['Grill your burgers and toast the buns.',
               'Skip the mustard: spread Chanah on the buns instead.',
               'Stack with lettuce, tomato and cheese.']},
    {'id': 'bowl', 'title': 'Fiery rice bowl', 'sauce': 'diors-classic', 'food': 'bowl',
     'steps': ['Grill or bake seasoned chicken breast and slice it.',
               'Divide over rice and greens in meal-prep containers.',
               "Add a few drops of Dior's Classic to each bowl. A few drops go a long way."]},
    {'id': 'eggs', 'title': 'Fiery breakfast eggs', 'sauce': 'diors-classic', 'food': 'eggs',
     'steps': ['Fry two eggs in butter until the whites are set.',
               'Serve over toast or leftover rice.',
               "Top with a few drops of Dior's Classic."]},
]
def photo(name):
    return (SITE / 'assets/img/photos' / (name + '.webp')).exists()
def food_photo(name, alt, cls='fphoto'):
    return (f'<img src="{rel("assets/img/photos/" + name + "-800.webp")}" srcset="{rel("assets/img/photos/" + name + "-800.webp")} 800w, '
            f'{rel("assets/img/photos/" + name + ".webp")} 1600w" sizes="(max-width: 860px) 50vw, 400px" alt="{e(alt)}" class="{cls}" loading="lazy" decoding="async">')
def food(name, cls='food'):
    return ''
    return f'<img src="{rel("assets/img/food/" + name + ".svg")}" alt="" class="{cls}" width="200" height="140" loading="lazy" decoding="async">'

# ------------------------------------------------------------------ helpers
def ver(path):
    return hashlib.md5((SITE / path).read_bytes()).hexdigest()[:8]

ICONS = {
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2Z"/>',
    'whatsapp': '<path d="M4 20l1.3-4A8 8 0 1 1 8.4 19Z"/><path d="M9 8.5c0 3 2.5 6 6 6.5l1.2-1.4-1.9-1-1 .8a4 4 0 0 1-2.2-2.2l.8-1-1-1.9Z"/>',
    'instagram': '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1" fill="currentColor" stroke="none"/>',
    'tiktok': '<path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5"/><path d="M14 3c.5 2.6 2.4 4.3 5 4.5"/>',
    'search': '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    'cart': '<path d="M3 4h2l2.4 11.2a2 2 0 0 0 2 1.6h7.7a2 2 0 0 0 2-1.5L21 8H6.2"/><circle cx="10" cy="20" r="1.3"/><circle cx="17" cy="20" r="1.3"/>',
    'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
    'close': '<path d="M6 6l12 12M18 6 6 18"/>',
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'flame': '<path d="M12 3c1 3 4 5 4 9a4 4 0 0 1-8 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-5 0-8Z"/>',
    'leaf': '<path d="M5 19c0-8 6-14 14-14 0 8-6 14-14 14Z"/><path d="M5 19 14 10"/>',
    'gift': '<rect x="4" y="9" width="16" height="11" rx="1"/><path d="M3 9h18M12 9v11M12 9c-2-4-6-4-6-1s6 1 6 1Zm0 0c2-4 6-4 6-1s-6 1-6 1Z"/>',
    'bowl': '<path d="M3 11h18a9 9 0 0 1-18 0Z"/><path d="M8 7c0-1 1-2 1-3M12 7c0-1 1-2 1-3M16 7c0-1 1-2 1-3"/>',
    'pan': '<circle cx="10" cy="13" r="6"/><path d="M16 13h6"/>',
    'notes': '<path d="M5 9h14l-2 9H7Z"/><path d="M9 6c0-1 1-1 1-2M12 6c0-1 1-1 1-2M15 6c0-1 1-1 1-2"/>',
    'ginger': '<path d="M7 17c-2-1-2-4 0-5 0-3 3-4 5-3 1-2 4-2 5 0 2 0 3 3 1 4 1 2-1 4-3 3-1 2-4 2-5 1-1 1-2 1-3 0Z"/>',
    'utensils': '<path d="M7 3v8a2 2 0 0 0 2 2v8M5 3v5M9 3v5M17 3c-2 0-3 3-3 6s1 4 3 4v8"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
}
def icon(name, size=22, cls=''):
    return (f'<svg class="ico {cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')

PEPPER = '<path d="M14.5 4.5c.8-1.2 2.1-1.8 3.3-1.5-.9.4-1.5 1.1-1.7 2 2.3 1 3 3.8 1.6 6.6-2 4-6.5 8.4-12.2 9.7-1 .2-1.4-.9-.7-1.5 4.2-3.2 6.1-7.3 6.6-10.5.4-2.6 1.6-4.4 3.1-4.8Z"/>'
def peppers(n, total=3, light=False):
    out = []
    for i in range(total):
        on = i < n
        out.append(f'<svg class="pep {"pep--on" if on else "pep--off"}{" pep--light" if light else ""}" width="20" height="20" viewBox="0 0 24 24" aria-hidden="true">{PEPPER}</svg>')
    return f'<span class="peps" role="img" aria-label="Heat {n} of {total}">{"".join(out)}</span>'

SWASH = '<svg class="swash" viewBox="0 0 220 24" aria-hidden="true"><path d="M4 18C60 6 140 2 216 8" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round"/></svg>'

class Ctx: depth = 0
ctx = Ctx()
def rel(path=''):
    if ctx.depth is None:
        return '/' + path
    return '../' * ctx.depth + path

def img(src, alt, cls='', w=None, h=None, eager=False):
    wh = f' width="{w}" height="{h}"' if w and h else ''
    return f'<img src="{rel("assets/img/" + src)}" alt="{e(alt)}" class="{cls}"{wh}{" fetchpriority=\"high\"" if eager else " loading=\"lazy\""} decoding="async">'

def btn(label, href, kind='gold', arrow=True, extra=''):
    return f'<a class="btn btn--{kind}" href="{href}"{extra}>{e(label)}{icon("arrow", 18) if arrow else ""}</a>'

def heading(text, tag='h2', cls='sec-title'):
    return f'<div class="sec-head"><span class="rule" aria-hidden="true"></span><{tag} class="{cls}">{e(text)}</{tag}><span class="rule" aria-hidden="true"></span></div>'

def bottle_dims(name):
    from PIL import Image
    return Image.open(SITE / 'assets/img' / name).size

# ------------------------------------------------------------------ layout
NAV = [('Home', ''), ('Shop', 'shop/'), ('Flavors', 'flavors/'), ('Our Story', 'story/'), ('Recipes', 'recipes/'), ('Contact', 'contact/')]

def header(active):
    links = ''.join(f'<li><a href="{rel(h)}"{" aria-current=\"page\"" if h == active else ""}>{e(t)}</a></li>' for t, h in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="announce"><p>Handcrafted in small batches · Try all three with the <a href="{rel('shop/#trio')}">Kaani Trio Pack</a></p></div>
<header class="hdr">
  <div class="wrap hdr__in">
    <button class="icon-btn hdr__menu" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mnav" data-menu>{icon('menu', 26)}</button>
    <a class="hdr__logo" href="{rel()}" aria-label="Kaani by Dior's Homemade, home">{img('kaani-lockup-dark.png', "Kaani by Dior's Homemade", '', *bottle_dims('kaani-lockup-dark.png'), eager=True)}</a>
    <nav class="hdr__nav" aria-label="Main"><ul>{links}</ul></nav>
    <div class="hdr__tools">
      <button class="icon-btn" type="button" aria-label="Search sauces" data-search-open>{icon('search', 24)}</button>
      <button class="icon-btn cart-btn" type="button" aria-label="Open cart" data-cart-open>{icon('cart', 26)}<span class="cart-count" data-cart-count hidden>0</span></button>
    </div>
  </div>
  <nav class="mnav" id="mnav" aria-label="Mobile" hidden><ul>{links}</ul>
    <div class="mnav__foot"><a class="btn btn--gold btn--block" href="{rel('shop/#trio')}">Kaani Trio Pack · {money(TRIO_PRICE)}</a>
      <p>Orders: <a href="mailto:{BRAND['orders']}">{BRAND['orders']}</a></p></div></nav>
</header>'''

def footer():
    prod = ''.join(f'<li><a href="{rel("shop/" + p["slug"] + "/")}">{e(p["name"])}</a></li>' for p in PRODUCTS)
    nav = ''.join(f'<li><a href="{rel(h)}">{e(t)}</a></li>' for t, h in NAV[1:])
    return f'''<footer class="ftr">
  <div class="wrap ftr__grid">
    <div class="ftr__brand">{img('kaani-lockup-dark.png', "Kaani by Dior's Homemade", '', *bottle_dims('kaani-lockup-dark.png'))}
      <p>Handcrafted hot sauces by {e(BRAND['company'])}.</p></div>
    <div><h2 class="ftr__h">Sauces</h2><ul class="ftr__list">{prod}<li><a href="{rel('shop/#trio')}">Kaani Trio Pack</a></li></ul></div>
    <div><h2 class="ftr__h">Explore</h2><ul class="ftr__list">{nav}</ul></div>
    <div><h2 class="ftr__h">Contact</h2><ul class="ftr__list">
      <li><a href="mailto:{BRAND['orders']}">{BRAND['orders']}</a><span>Orders</span></li>
      <li><a href="mailto:{BRAND['email']}">{BRAND['email']}</a><span>Everything else</span></li>
      <li><a href="tel:{BRAND['tel']}">{BRAND['phone']}</a><span>Call or text</span></li></ul>
      <ul class="social" aria-label="Kaani on social media">
        <li><a href="{BRAND['whatsapp']}" rel="noopener" target="_blank" aria-label="WhatsApp">{icon('whatsapp', 22)}</a></li>
        <li><a href="{BRAND['instagram']}" rel="noopener" target="_blank" aria-label="Instagram {BRAND['ig_handle']}">{icon('instagram', 22)}</a></li>
        <li><a href="{BRAND['tiktok']}" rel="noopener" target="_blank" aria-label="TikTok {BRAND['ig_handle']}">{icon('tiktok', 22)}</a></li></ul></div>
  </div>
  <div class="wrap ftr__base">
    <p>© 2026 {e(BRAND['company'])}. All rights reserved.</p>
    <p>Website by <a href="https://dalaltechnologies.com/en/" rel="noopener">Dalal Technologies</a></p>
  </div>
</footer>'''

def drawers():
    STATE_OPTS = ''.join(f'<option>{st}</option>' for st in US_STATES)
    COUNTRY_OPTS = ''.join(f'<option value="{c}" data-zone="{z}">{e(n)}</option>' for c, n, z in COUNTRIES)
    DELIVERY = ('''<fieldset class="field"><legend>Delivery</legend>
        <label class="radio"><input type="radio" name="delivery" value="Shipping" checked data-delivery> Ship to me</label>
        <label class="radio"><input type="radio" name="delivery" value="Pickup" data-delivery> Local pickup</label></fieldset>''' if PICKUP
        else '<input type="hidden" name="delivery" value="Shipping">')
    return f'''<div class="scrim" data-scrim hidden></div>
<aside class="drawer" id="cart" aria-label="Your cart" aria-hidden="true" data-cart>
  <div class="drawer__head"><h2 class="drawer__title">Your cart</h2><button class="icon-btn" type="button" aria-label="Close cart" data-cart-close>{icon('close', 24)}</button></div>
  <div class="drawer__body">
    <div class="confirm" role="status" aria-live="polite" tabindex="-1" data-order-done hidden></div>
    <div data-cart-empty><p class="muted">Your cart is empty.</p>{btn('Shop the sauces', rel('shop/'), 'red')}</div>
    <ul class="cart-list" data-cart-list></ul>
    <div class="cart-note" data-cart-note hidden>
      <dl class="cart-sum">
        <div><dt>Subtotal</dt><dd data-cart-subtotal>$0.00</dd></div>
        <div><dt>Shipping <span class="muted" data-ship-label></span></dt><dd data-cart-shipping>$0.00</dd></div>
        <div class="cart-sum__total"><dt>Total</dt><dd data-cart-total>$0.00</dd></div>
      </dl>
      <p>Flat-rate shipping: {money(SHIP_RATES['US'])} in the U.S., {money(SHIP_RATES['INTL'])} to Canada and Europe. No payment is taken now: Dior confirms your order by email with how to pay.</p>
    </div>
    <form class="order-form" name="order-request" method="POST" data-netlify="true" netlify-honeypot="company_website" data-order-form hidden>
      <input type="hidden" name="form-name" value="order-request">
      <input type="hidden" name="items" data-order-items>
      <input type="hidden" name="subtotal" data-order-subtotal>
      <input type="hidden" name="shipping" data-order-shipping>
      <input type="hidden" name="total" data-order-total>
      <p class="hp"><label>Leave empty <input name="company_website" tabindex="-1" autocomplete="off"></label></p>
      <div class="field"><label for="o-name">Full name</label><input id="o-name" name="name" required autocomplete="name"></div>
      <div class="field"><label for="o-email">Email</label><input id="o-email" name="email" type="email" required autocomplete="email"></div>
      <div class="field"><label for="o-phone">Phone <span class="opt">optional</span></label><input id="o-phone" name="phone" type="tel" autocomplete="tel"></div>
      {DELIVERY}
      <fieldset class="field addr" data-addr><legend>Shipping address</legend>
        <div class="field"><label for="o-country">Country</label><select id="o-country" name="address_country" autocomplete="country" required data-addr-req data-country>{COUNTRY_OPTS}</select></div>
        <div class="field"><label for="o-street">Street address</label><input id="o-street" name="address_street" autocomplete="address-line1" required data-addr-req></div>
        <div class="field"><label for="o-apt">Apt, suite, unit <span class="opt">optional</span></label><input id="o-apt" name="address_unit" autocomplete="address-line2"></div>
        <div class="field"><label for="o-city">City</label><input id="o-city" name="address_city" autocomplete="address-level2" required data-addr-req></div>
        <div class="addr__row">
          <div class="field" data-us-only><label for="o-state">State</label><select id="o-state" name="address_state" autocomplete="address-level1" required data-addr-req data-us-req><option value="">Select</option>{STATE_OPTS}</select></div>
          <div class="field" data-intl-only hidden><label for="o-region">Province / region <span class="opt" data-region-opt>optional</span></label><input id="o-region" name="address_region" autocomplete="address-level1"></div>
          <div class="field"><label for="o-zip" data-zip-label>ZIP code</label><input id="o-zip" name="address_zip" autocomplete="postal-code" maxlength="12" required data-addr-req data-zip></div>
        </div>
      </fieldset>
      <p class="addr__note" data-pickup-note hidden>Dior will email you the pickup location and a time that works.</p>
      <div class="field"><label for="o-note">Note <span class="opt">optional</span></label><textarea id="o-note" name="note" rows="3" placeholder="Gift note, delivery instructions or questions"></textarea></div>
      <button class="btn btn--gold btn--block" type="submit">Send order request{icon('arrow', 18)}</button>
      <p class="form-msg" role="status" aria-live="polite" data-form-msg></p>
    </form>
  </div>
</aside>
<div class="search" role="dialog" aria-modal="true" aria-label="Search sauces" data-search hidden>
  <div class="search__box">
    <label class="visually-hidden" for="q">Search sauces</label>
    <input id="q" type="search" placeholder="Search: ginger, garlic, habanero, very hot…" autocomplete="off" data-search-input>
    <button class="icon-btn" type="button" aria-label="Close search" data-search-close>{icon('close', 24)}</button>
    <ul class="search__results" data-search-results></ul>
  </div>
</div>
<div class="toast" role="status" aria-live="polite" data-toast hidden></div>'''

def page(path, title, desc, body, active=None, schema=''):
    canon = BASE_URL + '/' + ('' if path in ('', '404.html') else path)
    if path != '404.html': SITEMAP.append(canon)
    ctx.depth = None if path == '404.html' else path.count('/')
    css, js = ver('assets/css/site.css'), ver('assets/js/site.js')
    data = json.dumps([{k: p[k] for k in ('slug', 'name', 'tagline', 'heat', 'heat_label', 'family', 'img_card', 'line', 'price')} for p in PRODUCTS]
                      + [{'slug': 'trio', 'name': 'Kaani Trio Pack', 'tagline': "Chanah, Salma and Dior's Classic", 'heat': 0, 'heat_label': 'All three', 'family': 'Bundle', 'img_card': 'bottles-trio.webp', 'line': 'kaani', 'price': TRIO_PRICE}])
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'' if LAUNCH else '<meta name="robots" content="noindex">'}
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#140F0D">
<meta property="og:type" content="website"><meta property="og:site_name" content="Kaani by Dior's Homemade">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{BASE_URL}/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">{schema}
<link rel="icon" href="{rel('favicon.png')}" type="image/png">
<link rel="apple-touch-icon" href="{rel('apple-touch-icon.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,600;0,700;1,600;1,700&family=Lato:wght@400;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel('assets/css/site.css')}?v={css}">
</head>
<body>
{header(active)}
<main id="main">
{body}
</main>
{footer()}
{drawers()}
<script>window.KAANI = {{ base: "{rel()}", products: {data}, ship: {json.dumps(SHIP_RATES)} }};</script>
<script src="{rel('assets/js/site.js')}?v={js}" defer></script>
</body>
</html>'''
    out = SITE / path / 'index.html' if path else SITE / 'index.html'
    if path.endswith('.html'):
        out = SITE / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)

SITEMAP = []
def ld(obj):
    return '\n<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace('</', '<\\/') + '</script>'

# ------------------------------------------------------------------ sections
def hero(title, sub, cta_label, cta_href, bottles='bottles-trio.webp', h1=True, alt="Kaani Chanah, Salma and Dior's Classic sauce bottles"):
    w, h = bottle_dims(bottles)
    tag = 'h1' if h1 else 'p'
    return f'''<section class="hero">
  <div class="wrap hero__in">
    <div class="hero__copy">
      <{tag} class="hero__title">{title}</{tag}>{SWASH}
      <p class="hero__sub">{e(sub)}</p>
      {btn(cta_label, cta_href)}
    </div>
    <div class="hero__art"><span class="board" aria-hidden="true"></span>
      {img(bottles, alt, 'hero__bottles', w, h, eager=True)}<span class="hero__shadow" aria-hidden="true"></span>
      {accents('', 'hacc2', HERO_ACC)}
    </div>
  </div>
</section>'''

def flavor_card(p, big=False):
    w, h = bottle_dims(p['img_card'])
    return f'''<a class="flav flav--{p['theme']}" href="{rel('shop/' + p['slug'] + '/')}">
  <span class="flav__bottle">{img(p['img_card'], p['name'] + ' bottle', '', w, h)}</span>
  <span class="flav__copy">
    <span class="flav__name">{e(p['name'])}</span>
    <span class="flav__tag">{e(p['tagline'])}</span>
    <span class="flav__heat">{peppers(p['heat'], light=True)}<span class="pill pill--line">{e(p['heat_label'])}</span></span>
  </span>
  {accents(p['slug'], 'facc')}
  <span class="flav__go" aria-hidden="true">{icon('arrow', 18)}</span>
</a>'''

def product_card(p):
    w, h = bottle_dims(p['img_card'])
    return f'''<article class="pcard" data-product data-heat="{p['heat']}" data-family="{e(p['family'])}" data-name="{e(p['name'])}">
  <a class="pcard__top pcard__top--{p['theme']}" href="{rel('shop/' + p['slug'] + '/')}">
    <span class="pcard__bottle">{img(p['img_card'], p['name'] + ' bottle', '', w, h)}</span>
    <span class="pcard__copy"><span class="pcard__name">{e(p['name'])}</span>
    <span class="pcard__desc">{e(p['short'])}</span>
    <span class="pcard__heat">{peppers(p['heat'], light=True)}<span class="pill pill--line">{e(p['heat_label'])}</span></span></span>
    {accents(p['slug'], 'pacc')}
  </a>
  <div class="pcard__foot">
    <div><p class="price">{money(p['price'])}</p><p class="muted small">5.2 oz (155 g)</p></div>
    <div class="pcard__btns"><a class="btn btn--outline btn--sm" href="{rel('shop/' + p['slug'] + '/')}">View details</a>
    <button class="btn btn--red btn--sm" type="button" data-add="{p['slug']}">{icon('cart', 16)}Add to cart</button></div>
  </div>
</article>'''

def trio_band():
    w, h = bottle_dims('bottles-trio.webp')
    return f'''<section class="trio" id="trio" aria-labelledby="trio-h">
  <div class="wrap">
    <div class="trio__card">
      <div class="trio__copy">
        <h2 id="trio-h" class="trio__title">The Kaani Trio Pack</h2>
        <p>The whole family in one box: the sister sauce, Mom's recipe and Dior's happy accident. Chanah, Salma and Dior's Classic, from medium to very hot.</p>
        <ul class="trio__feats">
          <li>{icon('flame', 26)}<span>Three signature flavors</span></li>
          <li>{icon('leaf', 26)}<span>Handcrafted quality</span></li>
          <li>{icon('gift', 26)}<span>Perfect gift or pantry essential</span></li>
        </ul>
      </div>
      <div class="trio__art">{img('bottles-trio.webp', 'The three Kaani sauces together', '', w, h)}</div>
      <div class="trio__buy"><span class="trio__badge"><small>Bundle &amp; save</small><b>{money(TRIO_PRICE)}</b><small>({money(PRICE*3)} value)</small></span>
        <button class="btn btn--gold" type="button" data-add="trio">Add Trio Pack to cart{icon('arrow', 18)}</button></div>
    </div>
  </div>
</section>'''

def recipe_tiles(compact=True):
    out = []
    for r in RECIPES:
        p = BY_SLUG[r['sauce']]
        has = photo(r['food'])
        media = food_photo(r['food'], r['title'] + ', serving suggestion', 'rtile__photo') if has else f'<span class="rtile__food">{food(r["food"])}</span>'
        out.append(f'''<a class="rtile rtile--{p['theme']}{' rtile--photo' if has else ''}" href="{rel('recipes/#' + r['id'])}">
  {media}
  <span class="rtile__title">{e(r['title'])}</span>
  <span class="rtile__with">with {e(p['name'])}</span>
  <span class="rtile__go" aria-hidden="true">{icon('arrow', 18)}</span></a>''')
    return ''.join(out)

def reel_section():
    return f'''<section class="reel" aria-labelledby="reel-h">
  <div class="wrap reel__in">
    <div class="reel__phone"><video class="reel__video" controls playsinline preload="none" poster="{rel('assets/video/kaani-reel-poster.webp')}" width="720" height="1280" aria-describedby="reel-desc">
      <source src="{rel('assets/video/kaani-reel.mp4')}" type="video/mp4">
      <source src="{rel('assets/video/kaani-reel.webm')}" type="video/webm">
      <a href="{rel('assets/video/kaani-reel.mp4')}">Watch the Kaani video</a></video></div>
    <div class="reel__copy">
      <p class="reel__kicker">From Dior's kitchen</p>
      <h2 id="reel-h" class="reel__title">Watch how Kaani is made</h2>{SWASH}
      <p id="reel-desc">From the market bowl to the blender to the bottle. Meet Dior and the three family recipes she makes by hand in small batches.</p>
      <div class="reel__btns">{btn('Shop the sauces', rel('shop/'), 'gold')}
        <a class="text-link text-link--light" href="{BRAND['instagram']}" rel="noopener" target="_blank">More on Instagram {BRAND['ig_handle']}{icon('arrow', 16)}</a></div>
    </div>
  </div>
</section>'''

def cta_band():
    return f'''<section class="cta">
  <div class="wrap cta__in">
    <h2 class="cta__title">Explore the Kaani Collection</h2>
    <span class="cta__rule" aria-hidden="true"></span>
    <p>Three bold, handcrafted sauces. One flavorful experience.</p>
    {btn('Shop the collection', rel('shop/'))}
  </div>
</section>'''

STORY_SHORT = ("Kaani means pepper, and every bottle is a family story. One sauce is named after Dior's sister, one after her mom, and one after Dior herself, "
               "the recipe she created by accident and her friends kept asking for. Made in small batches in her kitchen in Columbus, Ohio.")

# ------------------------------------------------------------------ pages
def build_home():
    ctx.depth = 0
    flav = ''.join(flavor_card(p) for p in PRODUCTS)
    body = f'''{hero('Bold Homemade <em>Flavor</em>', 'Three family recipes, bottled by hand. Named after a sister, a mom and Dior herself. Pick your heat.', 'Shop now', rel('shop/'))}
<section class="perks" aria-label="Why Kaani"><ul class="wrap perks__list">
  <li>{icon('leaf', 24)}<span><b>Real ingredients</b>Fresh peppers, ginger, garlic and herbs</span></li>
  <li>{icon('flame', 24)}<span><b>Three heat levels</b>Medium, hot and very hot</span></li>
  <li>{icon('bowl', 24)}<span><b>Small batches</b>Made by hand in Dior's kitchen</span></li>
  <li>{icon('gift', 24)}<span><b>Gift-ready</b>The Kaani Trio Pack, {money(TRIO_PRICE)}</span></li>
</ul></section>
<section class="sec sec--cream" id="flavors" aria-labelledby="flav-h">
  <div class="wrap">{heading('Our Signature Flavors').replace('<h2 class="sec-title">', '<h2 id="flav-h" class="sec-title">')}
    <div class="flavs">{flav}</div></div>
</section>
{trio_band()}
{reel_section()}
<section class="story-band" aria-labelledby="story-h">
  <div class="wrap story-band__in">
    <div class="story-band__logo">{img('kaani-logo-red.png', "Kaani by Dior's Homemade", '', *bottle_dims('kaani-logo-red.png'))}</div>
    <div class="story-band__copy"><h2 id="story-h" class="script-h">Our Story</h2>
      <p>{e(STORY_SHORT)}</p>
      <a class="text-link" href="{rel('story/')}">Learn more{icon('arrow', 16)}</a></div>
    <div class="story-band__photo"><figure class="owner-photo"><img src="{rel('assets/img/dior-600.webp')}" srcset="{rel('assets/img/dior-600.webp')} 600w, {rel('assets/img/dior.webp')} 1000w" sizes="(max-width: 860px) 90vw, 440px" width="1000" height="1251" alt="Dior, founder of Dior's Homemade" loading="lazy" decoding="async"><figcaption>Dior, founder of Dior's Homemade</figcaption></figure></div>
  </div>
</section>
<section class="sec sec--paper" aria-labelledby="rec-h">
  <div class="wrap rec-row">
    <div class="rec-row__intro"><h2 id="rec-h" class="script-h">Recipe Inspiration</h2><p>Delicious ways to enjoy Kaani at home.</p>
      {btn('Explore recipes', rel('recipes/'), 'outline-red')}</div>
    <div class="rtiles">{recipe_tiles()}</div>
  </div>
</section>
{cta_band()}'''
    page('', "Kaani by Dior's Homemade | Handcrafted Hot Sauces",
         "Kaani handcrafted hot sauces by Dior's Homemade: Chanah, Salma and Dior's Classic. Bold homemade flavor made with real ingredients.",
         body, active='', schema=ld({'@context': 'https://schema.org', '@type': 'Organization', 'name': BRAND['company'], 'brand': 'Kaani',
             'url': BASE_URL + '/', 'logo': BASE_URL + '/assets/img/kaani-logo-red.png', 'email': BRAND['email'],
             'telephone': BRAND['tel'], 'sameAs': [BRAND['instagram'], BRAND['tiktok']]}))

def build_shop():
    ctx.depth = 1
    cards = ''.join(product_card(p) for p in PRODUCTS)
    body = f'''{hero('Shop the <em>Collection</em>', "Three handcrafted sauces, three levels of heat. Pick your favorite or try them all with the Trio Pack.", 'See the sauces', '#sauces')}
<section class="sec sec--cream" id="sauces" aria-labelledby="shop-h">
  <div class="wrap">{heading('Our Signature Sauces').replace('<h2 class="sec-title">', '<h2 id="shop-h" class="sec-title">')}
    <div class="pgrid pgrid--3" data-grid>{cards}</div>
  </div>
</section>
{trio_band()}'''
    page('shop/', "Shop Kaani Hot Sauces | Dior's Homemade",
         "Shop Kaani hot sauces: Chanah (medium), Salma (hot) and Dior's Classic (very hot), plus the Kaani Trio Pack.", body, active='shop/')

def build_product(p):
    ctx.depth = 2
    w, h = bottle_dims(p['img'])
    others = ''.join(flavor_card(o) for o in PRODUCTS if o is not p)
    pair = ''.join(f'<li class="pair pair--{p["theme"]}{"" if f and photo(f) else " pair--text"}">{food_photo(f, "", "pair__photo") if f and photo(f) else ""}<h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d, f in p['pairings'])
    body = f'''<section class="phero">
  <div class="phero__art phero__art--{p['theme']}"><span class="board board--p" aria-hidden="true"></span>{img(p['img'], p['name'] + ' by Kaani, 5.2 oz bottle', 'phero__bottle', w, h, eager=True)}<span class="hero__shadow" aria-hidden="true"></span>{accents(p['slug'], 'hpacc', HP_ACC[p['slug']])}</div>
  <div class="phero__copy">
    <p class="phero__brand"><span class="rule" aria-hidden="true"></span>KAANI <span>by Dior's Homemade</span><span class="rule" aria-hidden="true"></span></p>
    <h1 class="phero__name">{e(p['name'])}</h1>
    <p class="phero__tag">{e(p['tagline'])}</p>{SWASH}
    <div class="phero__heat">{peppers(p['heat'])}<span class="pill pill--red">{e(p['heat_label'])}</span></div>
    <p class="phero__desc">{e(p['desc'])}</p>
    <div class="phero__price"><span class="price price--big">{money(p['price'])}</span><span class="muted">Net Wt. 5.2 oz (155 g)</span></div>
    <p class="phero__ship">Flat-rate shipping: {money(SHIP_RATES['US'])} U.S. · {money(SHIP_RATES['INTL'])} Canada &amp; Europe</p>
    <div class="buy">
      <div class="qty" data-qty><button type="button" aria-label="Decrease quantity" data-qty-dec>−</button><input type="number" min="1" max="24" value="1" aria-label="Quantity" data-qty-input><button type="button" aria-label="Increase quantity" data-qty-inc>+</button></div>
      <button class="btn btn--gold btn--lg" type="button" data-add="{p['slug']}" data-with-qty>{icon('cart', 20)}Add to cart</button>
    </div>
  </div>
</section>
<section class="facts">
  <div class="wrap facts__grid">
    <div class="fact"><span class="fact__ico">{icon('notes', 40)}</span><div><h2>Tasting notes</h2><p>{e(p['notes'])}</p></div></div>
    <div class="fact"><span class="fact__ico">{icon('ginger', 40)}</span><div><h2>Ingredients</h2><p>{e(p['ingredients'])}</p></div></div>
    <div class="fact"><span class="fact__ico">{icon('utensils', 40)}</span><div><h2>How to use it</h2><p>{e(p['use'])}</p><p class="fact__care">Shake well · Keep refrigerated</p></div></div>
  </div>
</section>
<section class="about-sauce about-sauce--{p['theme']}" aria-labelledby="about-h"><div class="wrap about-sauce__in">
  <figure class="about-sauce__fig"><img src="{rel('assets/img/dior-600.webp')}" width="600" height="750" alt="Dior" loading="lazy" decoding="async"></figure>
  <div><p class="about-sauce__nick">{e(p['nick'])}</p><h2 id="about-h" class="about-sauce__h">About {e(p['name'])}</h2>
    <blockquote class="about-sauce__q"><p>{e(p['about'])}</p><footer>Dior, founder · <span class="about-sauce__made">Made in Columbus, Ohio</span></footer></blockquote></div>
</div></section>
<section class="sec sec--paper"><div class="wrap">{heading("Dior's Pairings")}<ul class="pairs">{pair}</ul></div></section>
<section class="sec sec--cream"><div class="wrap">{heading('Other Flavors in the Kaani Collection')}<div class="flavs flavs--two">{others}</div></div></section>'''
    page(f'shop/{p["slug"]}/', f"{p['name']}: {p['tagline']} | Kaani Hot Sauce",
         f"Kaani {p['name']}, {p['heat_label'].lower()}: {p['short']}", body, active='shop/',
         schema=ld({'@context': 'https://schema.org', '@type': 'Product', 'name': f"{p['name']} Hot Sauce",
             'brand': {'@type': 'Brand', 'name': 'Kaani'}, 'description': p['desc'], 'image': f"{BASE_URL}/assets/img/{p['img']}",
             'size': '5.2 oz (155 g)', 'url': f"{BASE_URL}/shop/{p['slug']}/",
             'offers': {'@type': 'Offer', 'price': f"{p['price']:.2f}", 'priceCurrency': 'USD', 'availability': 'https://schema.org/InStock',
                        'seller': {'@type': 'Organization', 'name': BRAND['company']}}}))

def build_flavors():
    ctx.depth = 1
    flav = ''.join(flavor_card(p) for p in PRODUCTS)
    rows = ''.join(f'<tr><th scope="row"><a href="{rel("shop/" + p["slug"] + "/")}">{e(p["name"])}</a></th><td>{peppers(p["heat"])} {e(p["heat_label"])}</td><td>{e(p["tagline"])}</td><td>{e(p["ingredients"])}</td></tr>' for p in PRODUCTS)
    body = f'''<section class="page-hero"><div class="wrap"><h1 class="page-hero__title">Our Flavors</h1>{SWASH}<p>Three sauces, three kinds of heat. Find yours.</p></div></section>
<section class="sec sec--cream"><div class="wrap"><div class="flavs">{flav}</div></div></section>
<section class="sec sec--paper"><div class="wrap">{heading('Heat guide')}
  <div class="table-wrap"><table class="heat-table"><thead><tr><th scope="col">Sauce</th><th scope="col">Heat</th><th scope="col">Flavor</th><th scope="col">Key ingredients</th></tr></thead><tbody>{rows}</tbody></table></div></div></section>
{cta_band()}'''
    page('flavors/', "Kaani Flavors and Heat Guide | Dior's Homemade", "Compare Kaani's three hot sauces by heat and flavor: Chanah, Salma and Dior's Classic.", body, active='flavors/')

def build_story():
    ctx.depth = 1
    vals = [('flame', 'Bold, balanced heat', 'Heat you can taste through, with flavor that comes first.'),
            ('leaf', 'Real ingredients', 'Fresh peppers, ginger, garlic, herbs and citrus.'),
            ('bowl', 'Made to share', 'Sauces for everyday meals and the people around the table.')]
    v = ''.join(f'<li><span class="val__ico">{icon(i, 30)}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, t, d in vals)
    body = f'''<section class="page-hero"><div class="wrap"><h1 class="page-hero__title">Our Story</h1>{SWASH}<p>Homemade flavor, bottled with care.</p></div></section>
<section class="sec sec--cream"><div class="wrap story">
  <div class="story__photo"><figure class="owner-photo"><img src="{rel('assets/img/dior-600.webp')}" srcset="{rel('assets/img/dior-600.webp')} 600w, {rel('assets/img/dior.webp')} 1000w" sizes="(max-width: 860px) 90vw, 440px" width="1000" height="1251" alt="Dior, founder of Dior's Homemade" loading="lazy" decoding="async"><figcaption>Dior, founder of Dior's Homemade</figcaption></figure></div>
  <div class="story__copy">
    {img('kaani-logo-red.png', '', 'story__logo', *bottle_dims('kaani-logo-red.png'))}
    <p class="lead">{e(STORY_SHORT)}</p>
    <p><b>Chanah</b> is for her sister, who still makes the best version of it back home. <b>Salma</b> is Mom's recipe, the one she made by the tub to share with the neighbors and every visitor who came through the door. And <b>Dior's Classic</b>? A happy accident in her own kitchen that her friends wouldn't stop asking for.</p>
    <p>Every bottle starts with whole habanero peppers and fresh ingredients, blended in small batches and bottled by hand.</p>
    {btn('Shop the sauces', rel('shop/'), 'red')}
  </div></div></section>
{reel_section()}
<section class="sec sec--paper"><div class="wrap">{heading('What goes into every bottle')}<ul class="vals">{v}</ul></div></section>
{cta_band()}'''
    page('story/', "Our Story | Kaani by Dior's Homemade", "The story behind Kaani handcrafted hot sauces by Dior's Homemade.", body, active='story/')

def build_recipes():
    ctx.depth = 1
    cards = []
    for r in RECIPES:
        p = BY_SLUG[r['sauce']]
        steps = ''.join(f'<li>{e(s)}</li>' for s in r['steps'])
        cards.append(f'''<article class="recipe" id="{r['id']}">
  {('<figure class="recipe__photo">' + food_photo(r['food'], r['title'] + ', serving suggestion', '') + '<figcaption>Serving suggestion</figcaption></figure>') if photo(r['food']) else ''}
  <div class="recipe__head recipe__head--{p['theme']}">{'' if photo(r['food']) else '<span class="recipe__food">' + food(r['food']) + '</span>'}
    <div><h2>{e(r['title'])}</h2><p>with <a href="{rel('shop/' + p['slug'] + '/')}">{e(p['name'])}</a> · {e(p['heat_label'])}</p></div></div>
  <ol class="recipe__steps">{steps}</ol>
  <button class="btn btn--outline-red btn--sm" type="button" data-add="{p['slug']}">{icon('cart', 16)}Add {e(p['name'])} to cart</button>
</article>''')
    body = f'''<section class="page-hero"><div class="wrap"><h1 class="page-hero__title">Recipe Inspiration</h1>{SWASH}<p>Simple, delicious ways to enjoy Kaani at home.</p></div></section>
<section class="sec sec--cream"><div class="wrap recipes">{''.join(cards)}</div></section>
{cta_band()}'''
    page('recipes/', "Recipes with Kaani Hot Sauce | Dior's Homemade", 'Easy recipes with Kaani hot sauces: wings, garlic shrimp, tacos, burgers, rice bowls and eggs.', body, active='recipes/')

def build_contact():
    ctx.depth = 1
    opts = ''.join(f'<option>{e(t)}</option>' for t in ['General question', 'Order question', 'Wholesale or events', 'Feedback'])
    body = f'''<section class="page-hero"><div class="wrap"><h1 class="page-hero__title">Contact</h1>{SWASH}<p>Questions, orders, events or wholesale. We would love to hear from you.</p></div></section>
<section class="sec sec--cream"><div class="wrap contact">
  <div class="contact__info">
    <div class="cinfo">{icon('mail', 26)}<div><h2>Orders</h2><a href="mailto:{BRAND['orders']}">{BRAND['orders']}</a></div></div>
    <div class="cinfo">{icon('mail', 26)}<div><h2>Everything else</h2><a href="mailto:{BRAND['email']}">{BRAND['email']}</a></div></div>
    <div class="cinfo">{icon('phone', 26)}<div><h2>Phone</h2><a href="tel:{BRAND['tel']}">{BRAND['phone']}</a></div></div>
    <div class="cinfo">{icon('whatsapp', 26)}<div><h2>WhatsApp</h2><a href="{BRAND['whatsapp']}" rel="noopener" target="_blank">Message us on WhatsApp</a></div></div>
    <div class="cinfo">{icon('instagram', 26)}<div><h2>Follow Kaani</h2><a href="{BRAND['instagram']}" rel="noopener" target="_blank">Instagram {BRAND['ig_handle']}</a><br><a href="{BRAND['tiktok']}" rel="noopener" target="_blank">TikTok {BRAND['ig_handle']}</a></div></div>
    {img('kaani-logo-red.png', '', 'contact__logo', *bottle_dims('kaani-logo-red.png'))}
  </div>
  <form class="cform" name="contact" method="POST" data-netlify="true" netlify-honeypot="company_website" data-contact-form>
    <input type="hidden" name="form-name" value="contact">
    <p class="hp"><label>Leave empty <input name="company_website" tabindex="-1" autocomplete="off"></label></p>
    <div class="field-row"><div class="field"><label for="c-name">Name</label><input id="c-name" name="name" required autocomplete="name"></div>
    <div class="field"><label for="c-email">Email</label><input id="c-email" name="email" type="email" required autocomplete="email"></div></div>
    <div class="field"><label for="c-topic">Topic</label><select id="c-topic" name="topic">{opts}</select></div>
    <div class="field"><label for="c-msg">Message</label><textarea id="c-msg" name="message" rows="6" required></textarea></div>
    <button class="btn btn--red" type="submit">Send message{icon('arrow', 18)}</button>
    <p class="form-msg" role="status" aria-live="polite" data-form-msg></p>
  </form></div></section>'''
    page('contact/', "Contact | Kaani by Dior's Homemade", "Contact Dior's Homemade about Kaani hot sauce orders, events and wholesale.", body, active='contact/')

def build_404():
    ctx.depth = None
    body = f'''<section class="page-hero"><div class="wrap"><h1 class="page-hero__title">Page not found</h1>{SWASH}<p>That page is not on the menu.</p>{btn('Back to home', '/')}</div></section>'''
    page('404.html', "Page not found | Kaani", "Page not found.", body)

if __name__ == '__main__':
    build_home(); build_shop(); build_flavors(); build_story(); build_recipes(); build_contact(); build_404()
    for p in PRODUCTS: build_product(p)
    (SITE / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + ''.join(f'  <url><loc>{u}</loc></url>\n' for u in SITEMAP) + '</urlset>\n')
    (SITE / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n' if LAUNCH else 'User-agent: *\nDisallow: /\n')
    print('built', len(list(SITE.rglob('*.html'))), 'pages')
