// Full QA: every link, cart + order flows (ship/pickup), forms, 3 viewports, a11y + SEO basics, page weight.
// Run: (cd site && python3 -m http.server 8770) then NODE_PATH=$(npm root -g) node tests/full.js
const {chromium}=require('playwright');
const B='http://localhost:8770/'; let pass=0, fail=0; const notes=[];
const ok=(c,m)=>{if(c){pass++}else{fail++;console.log('FAIL',m)}};
const PAGES=['','shop/','shop/diors-classic/','shop/salma/','shop/chanah/','flavors/','story/','recipes/','contact/'];
(async()=>{const b=await chromium.launch();
// 1. crawl links + per-page checks (desktop)
{const p=await b.newPage({viewport:{width:1440,height:900}}); const bad=[]; p.on('response',r=>{if(r.url().startsWith(B)&&r.status()>=400&&!r.url().includes('missing'))bad.push(r.status()+' '+r.url())});
 const seen=new Set();
 for(const u of PAGES){ await p.goto(B+u,{waitUntil:'networkidle'});
  const links=await p.$$eval('a[href]',a=>a.map(x=>x.getAttribute('href')));
  for(const h of links){ if(/^(mailto:|tel:|https?:)/.test(h)) continue; const abs=new URL(h,B+u).href.split('#')[0]; seen.add(abs); }
  // a11y + SEO basics
  const r=await p.evaluate(()=>{const q=s=>document.querySelectorAll(s);
   const imgsNoAlt=[...q('img')].filter(i=>!i.hasAttribute('alt')).length;
   const h1=q('h1').length;
   const ids=[...q('[id]')].map(e=>e.id); const dupIds=ids.filter((x,i)=>ids.indexOf(x)!==i);
   const unlabeled=[...q('input:not([type=hidden]):not([name=company_website]),select,textarea')].filter(el=>!(el.labels&&el.labels.length)&&!el.getAttribute('aria-label')).map(e=>e.name||e.id);
   const btnNoName=[...q('button,a')].filter(el=>!(el.textContent.trim()||el.getAttribute('aria-label')||el.querySelector('img[alt]:not([alt=""])'))).length;
   const title=document.title; const desc=(document.querySelector('meta[name=description]')||{}).content||'';
   const canon=!!document.querySelector('link[rel=canonical]'); const lang=document.documentElement.lang;
   const ld=[...q('script[type="application/ld+json"]')].map(s=>{try{JSON.parse(s.textContent);return true}catch(e){return false}});
   return {imgsNoAlt,h1,dupIds,unlabeled,btnNoName,title,desc,canon,lang,ldOk:ld.every(Boolean)};});
  ok(r.imgsNoAlt===0,`/${u} all images have alt`); ok(r.h1===1,`/${u} exactly one h1 (${r.h1})`); ok(!r.dupIds.length,`/${u} unique ids ${r.dupIds}`);
  ok(!r.unlabeled.length,`/${u} form fields labeled ${r.unlabeled}`); ok(r.btnNoName===0,`/${u} links/buttons have names`);
  ok(r.title.length>10&&r.title.length<=70,`/${u} title length ${r.title.length}`); ok(r.desc.length>=50&&r.desc.length<=170,`/${u} description length ${r.desc.length}`);
  ok(r.canon&&r.lang==='en'&&r.ldOk,`/${u} canonical, lang, valid JSON-LD`);
 }
 for(const l of seen){ const res=await p.request.get(l); ok(res.status()===200,'link 200: '+l); }
 notes.push(`checked ${seen.size} internal links`);
 ok(!bad.length,'no failed asset requests '+bad.join(', '));
 for(const f of ['sitemap.xml','robots.txt','og-image.jpg','favicon.png']) ok((await p.request.get(B+f)).status()===200, f+' served');
 await p.close();}
// 2. flows on 3 viewports
for(const [w,h,tag] of [[390,844,'mobile'],[820,1180,'tablet'],[1440,900,'desktop']]){
 const p=await b.newPage({viewport:{width:w,height:h}}); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 let posts=[]; await p.route('**/',async r=>{ if(r.request().method()==='POST'){posts.push(new URLSearchParams(r.request().postData())); return r.fulfill({status:200,body:'ok'});} return r.continue(); });
 for(const u of PAGES){ await p.goto(B+u); ok(!(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1)),`${tag}: no overflow /${u}`); }
 // nav
 await p.goto(B);
 if(w<1000){ await p.click('[data-menu]'); ok(await p.isVisible('#mnav'),`${tag}: menu opens`);
   const n=await p.$$eval('#mnav ul a',a=>a.length); ok(n===6,`${tag}: menu has 6 links`);
   const sz=await p.$eval('#mnav ul a',a=>parseFloat(getComputedStyle(a).fontSize)); ok(sz>=20,`${tag}: menu text >= 20px (${sz})`);
   const hgt=await p.$eval('#mnav ul a',a=>a.getBoundingClientRect().height); ok(hgt>=44,`${tag}: menu tap target >= 44px (${hgt})`);
   await p.click('#mnav ul a[href*="story"]'); await p.waitForURL('**/story/'); ok(true,`${tag}: menu link navigates`); await p.goto(B); }
 else { for(const t of ['Shop','Flavors','Our Story','Recipes','Contact']){ await p.goto(B); await p.click(`.hdr__nav a:text-is("${t}")`); ok(await p.$('h1')!==null,`${tag}: nav ${t}`);} await p.goto(B); }
 // add from home: flavor card -> product page, trio, qty
 await p.click('#trio [data-add="trio"]'); ok(await p.textContent('[data-cart-count]')==='1',`${tag}: Trio added from home`);
 await p.keyboard.press('Escape');
 await p.goto(B+'shop/chanah/'); await p.click('[data-qty-inc]'); await p.click('[data-qty-inc]'); await p.click('[data-add="chanah"][data-with-qty]');
 ok(await p.textContent('[data-cart-count]')==='4',`${tag}: product page qty 3 added`);
 await p.goto(B+'shop/'); await p.click('[data-add="diors-classic"]'); await p.click('[data-cart-open]'); await p.waitForTimeout(300);
 ok(await p.textContent('[data-cart-subtotal]')==='$68.95',`${tag}: subtotal 24.99+3x10.99+10.99 = $68.95 (${await p.textContent('[data-cart-subtotal]')})`);
 // qty +/- and remove
 
 await p.click('[aria-label="Decrease Chanah"]'); ok(await p.textContent('[data-cart-subtotal]')==='$57.96',`${tag}: decrease updates subtotal`);
 await p.click('[aria-label="Remove Dior\'s Classic"]'); ok(await p.$$eval('.cart-item',e=>e.length)===2 && await p.textContent('[data-cart-subtotal]')==='$46.97',`${tag}: remove updates lines + subtotal`);
 await p.fill('[aria-label="Chanah quantity"]','4'); await p.dispatchEvent('[aria-label="Chanah quantity"]','change'); ok(await p.textContent('[data-cart-subtotal]')==='$68.95',`${tag}: typed qty updates subtotal`);
 // shipping requires address
 await p.fill('#o-name','Test Buyer'); await p.fill('#o-email','buyer@example.com');
 ok(await p.isVisible('#o-street'),`${tag}: address shown for shipping`);
 await p.click('[data-order-form] [type=submit]'); await p.waitForTimeout(200); ok(posts.length===0,`${tag}: blocked without address`);
 await p.fill('#o-street','123 Main St'); await p.fill('#o-city','Columbus'); await p.selectOption('#o-state','OH'); await p.fill('#o-zip','4320');
 await p.click('[data-order-form] [type=submit]'); await p.waitForTimeout(200); ok(posts.length===0,`${tag}: bad ZIP rejected`);
 await p.fill('#o-zip','43215'); await p.click('[data-order-form] [type=submit]'); await p.waitForTimeout(600);
 const d=posts[0]||new URLSearchParams();
 ok(d.get('form-name')==='order-request' && /4 x Chanah/.test(d.get('items')) && /Trio/.test(d.get('items')) && d.get('subtotal')==='$68.95',`${tag}: payload items + subtotal (${d.get('items')} | ${d.get('subtotal')})`);
 ok(d.get('address_street')==='123 Main St'&&d.get('address_state')==='OH'&&d.get('address_zip')==='43215'&&d.get('delivery')==='Shipping',`${tag}: payload address`);
 ok(await p.isVisible('[data-order-done]') && /Order request sent/.test(await p.textContent('[data-order-done]')) && /Columbus/.test(await p.textContent('[data-order-done]')),`${tag}: confirmation with summary + address`);
 ok(await p.isHidden('[data-cart-count]'),`${tag}: cart cleared after order`);
 ok(await p.textContent('[data-order-done]').then(t=>/Total\$82\.95/.test(t.replace(/\s/g,''))),`${tag}: confirmation total 68.95 + 14 = $82.95`);
 ok(d.get('shipping').startsWith('$14.00')&&d.get('total')==='$82.95'&&d.get('address_country')==='US',`${tag}: payload US shipping + total`);
 // international: Canada $35, province required, no ZIP pattern
 await p.keyboard.press('Escape'); await p.goto(B+'shop/salma/'); await p.click('[data-add="salma"][data-with-qty]'); await p.click('[data-cart-open]'); await p.waitForTimeout(300);
 ok(await p.isHidden('[data-order-done]'),`${tag}: new cart hides old confirmation`);
 ok(await p.$('input[value=Pickup]')===null,`${tag}: pickup not offered`);
 ok(await p.textContent('[data-cart-shipping]')==='$14.00'&&await p.textContent('[data-cart-total]')==='$24.99',`${tag}: US shipping shown before checkout`);
 await p.selectOption('#o-country','CA'); ok(await p.textContent('[data-cart-shipping]')==='$35.00'&&await p.textContent('[data-cart-total]')==='$45.99',`${tag}: Canada $35 updates total`);
 ok(await p.isHidden('#o-state')&&await p.isVisible('#o-region'),`${tag}: province field for Canada`);
 await p.fill('#o-name','Can Buyer'); await p.fill('#o-email','c@example.com'); await p.fill('#o-street','1 Rue Test'); await p.fill('#o-city','Montreal'); await p.fill('#o-zip','H2X 1Y4');
 await p.click('[data-order-form] [type=submit]'); await p.waitForTimeout(200); ok(posts.length===1,`${tag}: Canada needs province`);
 await p.fill('#o-region','QC'); await p.click('[data-order-form] [type=submit]'); await p.waitForTimeout(600);
 const d2=posts[1]||new URLSearchParams(); ok(d2.get('address_country')==='CA'&&d2.get('address_zip')==='H2X 1Y4'&&d2.get('total')==='$45.99'&&!d2.get('address_state'),`${tag}: Canada payload (${d2.get('total')})`);
 ok(/Canada/.test(await p.textContent('[data-order-done]')),`${tag}: Canada confirmation`);
 await p.keyboard.press('Escape'); await p.goto(B+'shop/'); await p.click('[data-add="chanah"]'); await p.click('[data-cart-open]'); await p.waitForTimeout(200);
 await p.selectOption('#o-country','FR'); ok(await p.textContent('[data-cart-total]')==='$45.99' && /optional/.test(await p.textContent('label[for=o-region]')),`${tag}: France $35, region optional`);
 // contact form + search
 await p.keyboard.press('Escape'); await p.goto(B+'contact/'); await p.fill('#c-name','A'); await p.fill('#c-email','a@example.com'); await p.fill('#c-msg','Hello'); await p.click('[data-contact-form] [type=submit]'); await p.waitForTimeout(400);
 ok(/Thank you/.test(await p.textContent('[data-contact-form] [data-form-msg]')) && posts[2] && posts[2].get('form-name')==='contact',`${tag}: contact form`);
 await p.goto(B); await p.click('[data-search-open]'); await p.fill('[data-search-input]','ginger'); ok((await p.textContent('[data-search-results]')).includes("Dior's Classic"),`${tag}: search`);
 ok(!errs.length,`${tag}: no JS errors ${errs}`); await p.close();
}
// 2b. brand video plays (home + story)
for(const u of ['','story/']){const p=await b.newPage(); await p.goto(B+u);
 const r=await p.evaluate(async()=>{const v=document.querySelector('.reel__video'); if(!v) return null; v.muted=true; try{await v.play()}catch(e){return 'err'} await new Promise(r=>setTimeout(r,1200)); return [v.currentTime, v.videoWidth, v.getAttribute('preload'), !!v.getAttribute('poster')];});
 ok(r && r[0]>0.3 && r[1]===720 && r[2]==='none' && r[3], `/${u} brand video plays (preload none, poster) ${JSON.stringify(r)}`); await p.close();}
// 3. weight
{const p=await b.newPage({viewport:{width:390,height:844}}); let bytes=0; p.on('response',async r=>{if(r.url().startsWith(B)){try{bytes+=(await r.body()).length}catch(e){}}});
 const t0=Date.now(); await p.goto(B,{waitUntil:'load'}); notes.push(`home (mobile, first screen) local bytes: ${(bytes/1024).toFixed(0)} KB, load ${Date.now()-t0} ms`);}
// 4. netlify forms present in static HTML
{const p=await b.newPage(); const html=await (await p.request.get(B)).text(); ok(/name="order-request"[^>]*data-netlify="true"/.test(html)&&/name="contact"/.test(await (await p.request.get(B+'contact/')).text()),'Netlify forms detectable in HTML');
 ok(/name="address_street"/.test(html)&&/name="subtotal"/.test(html),'address + subtotal fields registered for Netlify');}
await b.close(); console.log(notes.join('\n')); console.log(`${pass}/${pass+fail} checks passed`); process.exit(fail?1:0);})();
