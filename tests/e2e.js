// Run: (cd site && python3 -m http.server 8770) then NODE_PATH=$(npm root -g) node tests/e2e.js
const {chromium}=require('playwright');
const B='http://localhost:8770/'; let pass=0, fail=0;
const ok=(c,m)=>{if(c){pass++;console.log('PASS',m)}else{fail++;console.log('FAIL',m)}};
(async()=>{const b=await chromium.launch();
for(const [w,h,tag] of [[1440,900,'desktop'],[390,844,'mobile']]){
 const p=await b.newPage({viewport:{width:w,height:h}}); const errs=[];
 p.on('pageerror',e=>errs.push(e.message));
 let posted=null; await p.route('**/',async (r)=>{ if(r.request().method()==='POST'){posted=r.request().postData(); return r.fulfill({status:200,body:'ok'});} return r.continue(); });
 await p.goto(B+'shop/diors-classic/'); await p.click('[data-qty-inc]'); await p.click('[data-add="diors-classic"][data-with-qty]');
 ok(await p.textContent('[data-cart-count]')==='2', tag+': adds quantity 2 to cart');
 await p.goto(B+'shop/'); await p.click('[data-add="salma"]'); await p.click('[data-add="trio"]');
 ok(await p.textContent('[data-cart-count]')==='4', tag+': cart persists across pages (4 items)');
 ok(await p.textContent('[data-cart-subtotal]')==='$62.96', tag+': subtotal $62.96 (3 sauces + Trio)');
 ok((await p.textContent('.pcard .price'))==='$10.99', tag+': shop shows prices');
 await p.click('[data-heat-filter="1"]'); const vis=await p.$$eval('[data-product]',els=>els.filter(e=>!e.hidden).length);
 ok(vis===1, tag+': heat filter Medium shows 1 sauce');
 await p.click('[data-clear-filters]'); ok(await p.$$eval('[data-product]',els=>els.filter(e=>!e.hidden).length)===3, tag+': clear filters');
 await p.selectOption('[data-sort]','heat-asc'); const first=await p.$eval('[data-grid] [data-product]',e=>e.getAttribute('data-name')); ok(first==='Chanah', tag+': sort mild to hot');
 await p.click('[data-cart-open]'); await p.waitForTimeout(300);
 ok(await p.$$eval('.cart-item',e=>e.length)===3, tag+': drawer lists 3 lines');
 await p.click('.cart-item .qty button[aria-label="Increase"]'); ok(await p.textContent('[data-cart-count]')==='5', tag+': increase in drawer');
 await p.fill('#o-name','Test Customer'); await p.fill('#o-email','test@example.com'); await p.click('[data-order-form] [type=submit]'); await p.waitForTimeout(500);
 ok(/Thank you/.test(await p.textContent('[data-order-form] [data-form-msg]')), tag+': order request success message');
 ok(posted && /form-name=order-request/.test(posted) && /items=/.test(posted) && /Dior/.test(decodeURIComponent(posted)), tag+': order payload includes items');
 await p.keyboard.press('Escape');
 await p.goto(B); await p.click('[data-search-open]'); await p.fill('[data-search-input]','garlic'); ok((await p.$$eval('[data-search-results] a',e=>e.map(x=>x.textContent))).join().includes('Salma'), tag+': search finds Salma by garlic');
 await p.keyboard.press('Escape');
 if(tag==='mobile'){ await p.click('[data-menu]'); ok(await p.isVisible('#mnav'), 'mobile: menu opens'); }
 await p.goto(B+'contact/'); await p.fill('#c-name','A'); await p.fill('#c-email','a@example.com'); await p.fill('#c-msg','Hi'); await p.click('[data-contact-form] [type=submit]'); await p.waitForTimeout(400);
 ok(/Thank you/.test(await p.textContent('[data-contact-form] [data-form-msg]')), tag+': contact form success');
 for(const u of ['','shop/','shop/salma/','shop/chanah/','flavors/','story/','recipes/','contact/']){ await p.goto(B+u); const ov=await p.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth+1); ok(!ov, tag+': no horizontal overflow on /'+u); }
 ok(errs.length===0, tag+': no JS errors '+errs.join(';'));
}
// failed POST shows error
const p=await b.newPage(); await p.route('**/',r=>r.request().method()==='POST'?r.fulfill({status:500}):r.continue());
await p.goto(B+'contact/'); await p.fill('#c-name','A'); await p.fill('#c-email','a@example.com'); await p.fill('#c-msg','Hi'); await p.click('[data-contact-form] [type=submit]'); await p.waitForTimeout(400);
ok(/did not go through/.test(await p.textContent('[data-contact-form] [data-form-msg]')), 'server error shows a fallback message');
// broken local refs
const bad=[]; p.on('response',r=>{if(r.url().startsWith(B)&&r.status()>=400)bad.push(r.url())});
for(const u of ['','shop/','shop/diors-classic/','story/','recipes/','flavors/','contact/','missing-page/']){await p.goto(B+u);await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=500){scrollTo(0,y);await new Promise(r=>setTimeout(r,40))}});}
ok(bad.filter(u=>!u.includes('missing-page')).length===0, 'no broken local requests '+bad.join(' '));
await b.close(); console.log(`\n${pass}/${pass+fail} checks passed`); process.exit(fail?1:0);})();
