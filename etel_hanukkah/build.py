WOMAN='''<svg class="woman" viewBox="0 0 600 700" xmlns="http://www.w3.org/2000/svg">
<defs>
<filter id="wc" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="3" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="16"/><feGaussianBlur stdDeviation="1.2"/></filter>
<filter id="soft" x="-60%" y="-80%" width="220%" height="260%"><feGaussianBlur stdDeviation="14"/></filter>
</defs>
<g filter="url(#wc)">
<path d="M300 100 C165 100 120 250 145 385 C160 470 135 560 110 650 L490 650 C465 560 440 470 455 385 C480 250 435 100 300 100Z" fill="#7A5448" opacity=".85"/>
<path d="M255 440 L255 545 C255 575 200 585 150 625 L128 700 L472 700 L450 625 C400 585 345 575 345 545 L345 440Z" fill="#EBC5AE" opacity=".95"/>
<path d="M128 700 L150 622 C200 588 255 575 300 604 C345 575 400 588 450 622 L472 700Z" fill="#E4B7AC"/>
<path d="M300 150 C392 150 422 240 412 322 C402 412 352 472 300 482 C248 472 198 412 188 322 C178 240 208 150 300 150Z" fill="#F4D3BE"/>
<path d="M205 200 C245 148 335 138 398 192 C355 176 300 188 258 232 C238 255 226 305 216 345 C198 290 194 240 205 200Z" fill="#6A483D"/>
<path d="M392 200 C420 250 424 300 412 350 C405 300 395 255 372 222Z" fill="#6A483D" opacity=".9"/>
</g>
<g filter="url(#soft)" opacity=".75"><ellipse cx="238" cy="385" rx="38" ry="26" fill="#E99A94"/><ellipse cx="364" cy="385" rx="38" ry="26" fill="#E99A94"/></g>
<g fill="none" stroke="#5A3E36" stroke-width="5" stroke-linecap="round" filter="url(#wc)">
<path d="M233 312 Q261 335 289 312"/><path d="M311 312 Q339 335 367 312"/>
<path d="M230 285 Q261 268 292 282" stroke-width="4"/><path d="M308 282 Q339 268 370 285" stroke-width="4"/>
<path d="M301 332 Q292 374 308 382" stroke-width="3" opacity=".6"/>
</g>
<g filter="url(#wc)"><path d="M258 414 Q300 458 344 414 Q300 430 258 414Z" fill="#D9707A"/><path d="M266 418 Q300 442 336 418 Q300 428 266 418Z" fill="#fff"/></g>
<g fill="#D9B97C" opacity=".9"><path d="M95 220 l7 -22 l7 22 l22 7 l-22 7 l-7 22 l-7 -22 l-22 -7z"/><path d="M505 330 l5 -16 l5 16 l16 5 l-16 5 l-5 16 l-5 -16 l-16 -5z"/><circle cx="470" cy="150" r="6"/><circle cx="120" cy="460" r="5"/></g>
</svg>'''
MEN='''<svg class="men" viewBox="0 0 620 360" fill="none" stroke="#B8935A" stroke-width="8" stroke-linecap="round"><path d="M30 80 V170 Q30 230 70 230 H310 M100 80 V170 Q100 230 140 230 H310 M170 80 V170 Q170 230 210 230 H310 M240 80 V170 Q240 230 280 230 H310 M590 80 V170 Q590 230 550 230 H310 M520 80 V170 Q520 230 480 230 H310 M450 80 V170 Q450 230 410 230 H310 M380 80 V170 Q380 230 340 230 H310"/><path d="M310 100 V330 M235 330 H385 M265 305 H355"/><g fill="#E9B04A" stroke="none">'''+''.join(f'<ellipse cx="{x}" cy="50" rx="10" ry="18"/>' for x in [30,100,170,240,310,380,450,520,590])+'''</g></svg>'''
LOGO='<img class="logo" src="logomain-opt.png">'
def slide(n,body,cls=''):
    bg=''
    return f'''<section class="s {cls}" id="s{n}">{bg}<div class="w w1"></div><div class="w w2"></div><div class="w w3"></div><div class="fr"></div><div class="in">{LOGO}{body}</div><div class="ft">etel-clinic.com · מפי 5, מתחם SOHO, נתניה</div><div class="dots">{''.join('<i class="on"></i>' if i==n else '<i></i>' for i in range(1,6))}</div></section>'''
def cards(items):
    return '<div class="grid">'+''.join(f'<div class="c"><b>{a}</b><span>{b}</span></div>' for a,b in items)+'</div>'
s1=slide(1,f'''<div class="pill">הטבה מיוחדת לרגל חג החנוכה</div><h1>חנוכה <span>שמח</span></h1><img class="ph" src="woman-watercolor.jpg"><div class="menw">{MEN}</div><div class="swipe">החליקו לגלות ←</div>''','cover')
s2=slide(2,'<h2>הזרקות ורפואה אסתטית</h2><p class="lead2">התאמה אישית לכל פנים</p>'+cards([('בוטוקס','רענון וחידוד'),('Nefertiti Lift','הרמת קו לסת'),('Masseter Botox','עיצוב לסת'),('מילוי קמטים','חומצה היאלורונית'),('עיצוב שפתיים','נפח ועיצוב טבעי'),('פיסול קו לסת','הגדרה ועיצוב'),('עיצוב סנטר','הרמוניה לפנים'),('ריינופלסטי','ללא ניתוח')]))
s3=slide(3,'<h2>איכות עור וחידוש</h2><p class="lead2">עור רענן, לח וזוהר</p>'+cards([('Skin Boosters','חידוש ולחות'),('מזותרפיה','הזנה עמוקה'),('פולינוקלאוטידים','הדור החדש'),('ביוסטימולטורים','ייצור קולגן ואלסטין'),('PRP','שיקום ביולוגי'),('טיפולי קוסמטיקה','טיפולי פנים'),('עיסוי פנים','עיסוי מקצועי'),('Underarm Botox','הזעת יתר')]))
s4=slide(4,'<h2>למה ETEL CLINIC</h2><p class="lead2">דיוק. טבעיות. רמה גבוהה.</p><div class="why"><div><b>התאמה אישית</b>תוכנית טיפול לפי מבנה הפנים, איכות העור והמטרות שלך</div><div><b>חומרים איכותיים בלבד</b>Restylane · Juvéderm · Sculptra · Stylage · Belotero מקוריים ומאושרים</div><div><b>תוצאות טבעיות</b>מראה רענן ואלגנטי שנראה כמוך, רק טוב יותר</div><div><b>צוות מקצועי</b>ד״ר קרין סולודר, יוליה סלקוב ואילינה סוחוביצקי</div></div>')
s5=slide(5,f'<div class="pill">חג החנוכה</div><h1 class="h5">הטבה מיוחדת<br><span>לרגל חג החנוכה</span></h1><p class="lead">לפרטים ולקביעת תור, דברו איתנו בוואטסאפ</p><img class="ph" src="woman-watercolor.jpg"><span class="btn">055-771-7525</span>','cta')
css='''*{margin:0;padding:0;box-sizing:border-box}body{background:#ddd;font-family:'Assistant',sans-serif;color:#5C4A46}
.s{width:1080px;height:1920px;position:relative;overflow:hidden;background:#F8F1E8;margin-bottom:20px}
.w{position:absolute;border-radius:50%;filter:blur(70px)}.w1{width:700px;height:700px;background:#EBCFC6;top:-200px;right:-150px;opacity:.85}.w2{width:620px;height:620px;background:#E9D3A8;bottom:-160px;left:-180px;opacity:.7}.w3{width:480px;height:480px;background:#CDB6AE;top:520px;right:-200px;opacity:.5}
.fr{position:absolute;inset:34px;border:1.5px solid #C9A66B;border-radius:28px;opacity:.8}
.logo{position:absolute;top:80px;left:50%;transform:translateX(-50%);width:210px}
.ft{position:absolute;bottom:62px;width:100%;text-align:center;font-size:24px;letter-spacing:1px;color:#8A6D68;z-index:3}
.dots{position:absolute;bottom:105px;width:100%;text-align:center;z-index:3}.dots i{display:inline-block;width:12px;height:12px;border-radius:50%;background:#D8C7B8;margin:0 6px}.dots i.on{background:#B8935A;width:34px;border-radius:8px}
h1{position:absolute;top:270px;width:100%;text-align:center;font-size:150px;font-weight:800;color:#6B524E;line-height:1}h1 span{color:#B8935A}
.pill{position:absolute;top:215px;left:50%;transform:translateX(-50%);white-space:nowrap;background:#6B524E;color:#FAF7F4;font-size:34px;font-weight:700;padding:14px 46px;border-radius:50px;box-shadow:0 8px 22px rgba(0,0,0,.2);z-index:3}
.lead{position:absolute;top:445px;width:100%;text-align:center;font-size:42px;font-weight:400;color:#6B524E}
.cover .men{position:absolute;top:610px;left:40px;width:290px;opacity:.95}
.woman{position:absolute;left:50%;transform:translateX(-50%);bottom:-40px;width:900px;-webkit-mask-image:linear-gradient(#000 78%,transparent 97%);mask-image:linear-gradient(#000 78%,transparent 97%)}
.cover .men{z-index:2}
.swipe{position:absolute;bottom:150px;left:80px;font-size:30px;font-weight:700;color:#8A6D68;z-index:3}
h2{position:absolute;top:240px;width:100%;text-align:center;font-size:80px;font-weight:800;color:#6B524E}
.lead2{position:absolute;top:350px;width:100%;text-align:center;font-size:36px;color:#B8935A;font-weight:600}
.grid{position:absolute;top:450px;left:110px;right:110px;display:grid;grid-template-columns:1fr 1fr;gap:22px}
.c{background:rgba(255,255,255,.75);border:1.5px solid #E4D3BE;border-radius:22px;padding:26px 22px;text-align:center;box-shadow:0 8px 22px rgba(107,82,78,.1)}
.c b{display:block;font-size:38px;font-weight:800;color:#6B524E}.c span{font-size:27px;color:#8A6D68}
.why{position:absolute;top:450px;left:110px;right:110px;display:flex;flex-direction:column;gap:24px}
.why div{background:rgba(255,255,255,.78);border-right:8px solid #C9A66B;border-radius:20px;padding:26px 34px;font-size:30px;line-height:1.4;color:#5C4A46}.why b{display:block;font-size:42px;font-weight:800;color:#6B524E;margin-bottom:4px}
.cta .pill{top:215px}.h5{top:290px;font-size:104px;line-height:1.1}.cta .lead{top:560px;font-size:36px;padding:0 120px}
.btn{position:absolute;top:650px;left:50%;transform:translateX(-50%);background:#6B524E;color:#FAF7F4;font-size:50px;font-weight:800;padding:20px 70px;border-radius:60px;box-shadow:0 10px 28px rgba(0,0,0,.25);z-index:3;white-space:nowrap}
.addr{position:absolute;top:790px;width:100%;text-align:center;font-size:30px;color:#8A6D68}
.cta .woman{opacity:1}
.ph{position:absolute;height:auto;-webkit-mask-image:linear-gradient(transparent 0,#000 14%,#000 80%,transparent 100%);mask-image:linear-gradient(transparent 0,#000 14%,#000 80%,transparent 100%)}
.cover .ph{top:430px;width:1000px;left:40px}
.cta .ph{top:720px;width:760px;left:160px}
.cover .menw{top:470px;left:0;right:auto;width:360px}.cover .menw .men{width:230px;position:static}
.bgp{opacity:.16}
.ph{-webkit-mask-image:linear-gradient(transparent 0,#000 16%);mask-image:linear-gradient(transparent 0,#000 16%)}
.cover .ph{top:290px}.cta .ph{top:700px}
.cover .menw{position:absolute;top:455px;left:0;right:0;width:auto;text-align:center}
.cover .menw .men{display:inline-block;width:230px;position:static}
.cover::after,.cta::after{content:'';position:absolute;left:0;right:0;bottom:0;height:300px;background:linear-gradient(transparent,#F8F1E8 78%);z-index:2}
.cover .swipe{display:none}
h1,.lead,.logo,.pill,.btn{z-index:3}.cover .menw{top:440px;z-index:3}.cover .ph{z-index:1}.cta .ph{top:520px;width:1080px;left:0;z-index:1}
.ft,.dots{z-index:3}
/* 9:16 overrides */
.c{padding:62px 22px}.grid{gap:32px;top:480px}.c b{font-size:44px}.c span{font-size:30px}
.why{top:480px;gap:36px}.why div{padding:56px 40px;font-size:34px}.why b{font-size:48px;margin-bottom:10px}
'''
html=f'<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Assistant:wght@300;400;600;700;800&display=swap" rel="stylesheet"><style>{css}</style></head><body>{s1}{s2}{s3}{s4}{s5}</body></html>'
open('carousel.html','w').write(html)
