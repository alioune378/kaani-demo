# Kaani by Dior's Homemade — demo website

Static site for **Dior's Homemade LLC** (diorshomemade.com), featuring the **Kaani** hot sauce line:
Dior's Classic (very hot), Salma (hot) and Chanah (medium), plus the Kaani Trio Pack.

- `site/` — the published website (Netlify publish directory, no build step).
- `tools/gen.py` — regenerates every HTML page from the product data at the top of the file. Run `python3 tools/gen.py` after edits.
- `tools/cutout.py` — cuts the bottles out of Dior's real product photos.
- `tests/e2e.js` — browser checks (cart, filters, search, forms, layout).

## Demo status
- Prices are not set: products show "Price coming soon" and the cart sends an **order request** (Netlify Forms: `order-request`), not a payment. Dior replies by email with the total and delivery.
- Contact form: Netlify Forms `contact`. Enable form detection and add email notifications to orders@diorshomemade.com in Netlify.
- Product photos are cut out of Dior's own bottle photos. Replace with her cutting-board photos when they arrive.
- New product lines (juices, spices): add products with a new `line` in `PRODUCTS` and a menu entry. Nothing about other lines is shown today.
- `noindex` is set (robots + headers) until launch on diorshomemade.com.

Website by Dalal Technologies.
