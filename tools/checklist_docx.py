from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
RED=RGBColor(0x9B,0x1C,0x24)
d=Document()
st=d.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(11)
d.add_picture('/mnt/user-data/uploads/23e98067-image.jpg', width=Pt(130)); d.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
h=d.add_heading('Website Demo Checklist',0); h.alignment=WD_ALIGN_PARAGRAPH.CENTER
for r in h.runs: r.font.color.rgb=RED
d.add_paragraph('Please type your answers under each question (or answer by voice note). Short answers are fine. Skip anything you don\'t know yet.')
p=d.add_paragraph(); p.add_run('Already received: ').bold=True; p.add_run("the Kaani logo and photos of the three sauces: Dior's Classic (Very hot), Salma (Hot), Chanah (Medium).")
def sec(t):
    h=d.add_heading(t,1)
    for r in h.runs: r.font.color.rgb=RED
def q(t):
    p=d.add_paragraph(); p.add_run(t).bold=True
    d.add_paragraph('Answer: ')
sec('1. Your story')
for t in ['How did you start making sauces? When, and who taught you?','What does "Kaani" mean, and why the lioness and pepper logo?','Where do the recipes come from (family, Senegal, your own)?','Are Salma and Chanah named after people? Who?','Your mission in one or two sentences.','Three words that describe your brand.']: q(t)
sec('2. Products')
d.add_paragraph('Fill in one row per sauce. Add rows for other sauces or spice blends.')
tb=d.add_table(rows=1,cols=6); tb.style='Table Grid'
for i,c in enumerate(['Product','Heat','Key ingredients','Allergens','Price ($)','Best with']):
    tb.rows[0].cells[i].text=c; tb.rows[0].cells[i].paragraphs[0].runs[0].bold=True
for n,hh in [("Dior's Classic",'Very hot'),('Salma','Hot'),('Chanah','Medium'),('',''),('','')]:
    r=tb.add_row().cells; r[0].text=n; r[1].text=hh
d.add_paragraph()
for t in ['Full ingredient list for each sauce (from the back label).','Shelf life and storage (refrigerate after opening?).','Bundle or gift-box price (e.g. all three bottles).','Spice blends you sell now: names, sizes, prices.','Juices coming soon: flavors and rough launch date.','Other product lines you plan to add.']: q(t)
sec('3. Photos and video')
d.add_paragraph('Send original photos (not screenshots). Phone photos in daylight are fine. Send by WhatsApp, email or Google Drive.')
for t in ['Each bottle alone, front-facing, plain background','Food with the sauces: burgers, wings, chicken, eggs, rice bowls','Gym-style shots: meal prep or protein bowl with sauce','Making the sauce: peppers, ginger, garlic, kitchen (short videos welcome)','Packaging / boxing photos, when ready','Customer photos or reviews you can use','A photo of you for the About page (optional)']:
    d.add_paragraph('☐ '+t)
sec('4. Customers and style')
for t in ['Main customers today are men 25–35 who go to the gym, and their friends. Is that right? Anything to add?','Why do they buy: flavor on healthy meals, low calories, the heat, something else?','Nutrition facts per serving (calories, sugar, sodium), if you have them.','Where do you find customers now: gyms, Instagram, TikTok, markets, word of mouth?','What feel do you want: bold and energetic, warm and homemade, or both?','Any websites or brands whose look you like?']: q(t)
sec('5. Selling and ordering')
for t in ['How do people buy today (Instagram DM, Cash App/Zelle, markets, stores)?','Do you want online ordering on the site now, or later?','Shipping: which states, and how much?','Local pickup or delivery? Where?','Stores, gyms or restaurants that carry your sauces.','Do you want wholesale/bulk orders from gyms or restaurants?','Upcoming markets or pop-up events.']: q(t)
sec('6. Business details')
for t in ['Business name to show (Dior\'s Homemade LLC?).','City and state. Show a street address: yes or no?','Phone and business email to show.','Instagram, TikTok, Facebook, WhatsApp links.','Return / refund policy for orders.']: q(t)
sec('7. Domain')
for t in ['The domain name you bought.','Where you bought it (GoDaddy, Namecheap, Squarespace, other).']: q(t)
d.add_paragraph('The domain is only needed when the site goes live, not for the demo.')
sec('To start the demo, I only need:')
for t in ['Your story in a few sentences','Prices and ingredients for the three sauces','5 to 10 food photos with the sauces','How customers will order']:
    d.add_paragraph(t, style='List Bullet')
d.save('Kaani Website Checklist.docx')

# Dalal Technologies branding
from docx.shared import RGBColor as C
NAVY=C(0x1B,0x2A,0x4A); GOLD=C(0xC9,0xA2,0x4D)
def brand(par, size):
    r=par.add_run('DALAL '); r.bold=True; r.font.color.rgb=NAVY; r.font.size=Pt(size)
    r=par.add_run('TECHNOLOGIES'); r.bold=True; r.font.color.rgb=GOLD; r.font.size=Pt(size)
sec_=d.sections[0]
hp=sec_.header.paragraphs[0]; hp.alignment=WD_ALIGN_PARAGRAPH.RIGHT
r=hp.add_run('Prepared by  '); r.font.size=Pt(8); r.font.color.rgb=NAVY
brand(hp,9)
fp=sec_.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
brand(fp,9)
f2=sec_.footer.add_paragraph(); f2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=f2.add_run('dalaltechnologies.com  ·  info@dalaltechnologies.com  ·  +1 (614) 589-2962\n228 Park Ave S, PMB 473086, New York, NY 10003'); r.font.size=Pt(8); r.font.color.rgb=NAVY
d.save('Kaani Website Checklist.docx')
