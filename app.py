from flask import Flask, render_template_string, request, jsonify
from flask_cors import CORS
import uuid, os, json, re, time, hashlib

app = Flask(__name__)
CORS(app)
app.secret_key = str(uuid.uuid4())

for d in ['projects', 'previews', 'exports']:
    os.makedirs(d, exist_ok=True)

import requests

class UltraEngine:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0',
            'Content-Type': 'application/json',
        })
        self.cache = {}
    
    def analyze(self, prompt):
        p = prompt.lower()
        a = {'type':'website','subtype':'landing','features':[],'complexity':'basic','colors':['#6c5ce7','#1a1a2e','#ffffff']}
        
        if any(w in p for w in ['replit','ide','محرر','editor','code','تطوير']):
            a['type']='ide';a['subtype']='code_editor';a['complexity']='extreme'
        elif any(w in p for w in ['متجر','ecommerce','shop','store','بيع']):
            a['type']='website';a['subtype']='ecommerce';a['complexity']='advanced'
        elif any(w in p for w in ['لوحة','dashboard','admin','تحكم']):
            a['type']='website';a['subtype']='dashboard';a['complexity']='advanced'
        elif any(w in p for w in ['شبكة','اجتماعي','social']):
            a['type']='website';a['subtype']='social';a['complexity']='extreme'
        elif any(w in p for w in ['مدونة','blog']):
            a['type']='website';a['subtype']='blog';a['complexity']='medium'
        elif any(w in p for w in ['منصة','platform','marketplace']):
            a['type']='website';a['subtype']='platform';a['complexity']='extreme'
        elif any(w in p for w in ['لعبة','game']):
            a['type']='game'
            if any(w in p for w in ['سيارة','سباق','racing']):a['subtype']='racing'
            elif any(w in p for w in ['ثعبان','snake']):a['subtype']='snake'
            elif any(w in p for w in ['حرب','shooter','space']):a['subtype']='shooter'
            elif any(w in p for w in ['منصة','platform','mario']):a['subtype']='platformer'
            elif any(w in p for w in ['rpg','دور']):a['subtype']='rpg';a['complexity']='extreme'
            elif any(w in p for w in ['3d','ثلاثي']):a['subtype']='3d';a['complexity']='extreme'
            else:a['subtype']='arcade'
        elif any(w in p for w in ['تطبيق','app']):
            a['type']='app'
            if any(w in p for w in ['مونتاج','فيديو','video']):a['subtype']='video_editor'
            elif any(w in p for w in ['رسم','draw']):a['subtype']='drawing'
            elif any(w in p for w in ['دردشة','chat']):a['subtype']='chat'
            else:a['subtype']='todo'
        
        color_map={'أزرق':['#2196F3','#0D47A1'],'أحمر':['#f44336','#b71c1c'],'أخضر':['#4CAF50','#1B5E20'],'أسود':['#212121','#000'],'ذهبي':['#FFD700','#FF6F00'],'بنفسجي':['#9C27B0','#4A148C']}
        for c,co in color_map.items():
            if c in p:a['colors']=co;break
        
        return a
    
    def generate(self, analysis, prompt):
        ck = hashlib.md5(prompt.encode()).hexdigest()
        if ck in self.cache: return self.cache[ck]
        
        # محاولة AI
        try:
            resp = self.session.post('https://api.deepseek.com/chat/completions', json={
                'model':'deepseek-chat','messages':[
                    {'role':'system','content':f"أنت مطور خبير. ابنِ {analysis['type']} {analysis['subtype']}. أعد كود HTML كامل داخل ```html```."},
                    {'role':'user','content':prompt}
                ],'temperature':0.3,'max_tokens':8000
            }, timeout=60)
            if resp.status_code==200:
                data=resp.json()
                content=data['choices'][0]['message']['content']
                code=extract_code(content)
                if code and len(code)>500:
                    self.cache[ck]=code
                    return code
        except: pass
        
        # مولد محلي
        gens={'ide':self._ide,'website':self._website,'game':self._game,'app':self._app}
        gen=gens.get(analysis['type'],self._website)
        code=gen(analysis,prompt)
        self.cache[ck]=code
        return code
    
    def _ide(self,a,p):
        return '''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>🚀 CodeForge IDE</title>
<style>:root{--bg:#0d1117;--surface:#161b22;--border:#30363d;--primary:#58a6ff;--text:#c9d1d9;--text2:#8b949e;--green:#3fb950;--red:#f85149}
*{margin:0;padding:0;box-sizing:border-box}body{font-family:system-ui;background:var(--bg);color:var(--text);height:100vh;display:flex;flex-direction:column;overflow:hidden}
.topbar{background:var(--surface);padding:6px 12px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid var(--border);height:38px}
.logo{font-weight:700;color:var(--primary);font-size:14px}.btn{padding:5px 12px;border:1px solid var(--border);border-radius:6px;background:var(--surface);color:var(--text);cursor:pointer;font-size:12px;font-family:inherit}.btn:hover{background:#1f2937}.btn-primary{background:#238636;border-color:#238636;color:white}.btn-primary:hover{background:#2ea043}
.main{display:flex;flex:1;overflow:hidden}.sidebar{width:200px;background:var(--surface);border-left:1px solid var(--border);overflow-y:auto;padding:8px}
.sidebar h3{font-size:11px;color:var(--text2);text-transform:uppercase;margin-bottom:8px}.file-item{padding:6px 10px;cursor:pointer;font-size:13px;border-radius:4px;color:var(--text2);display:flex;align-items:center;gap:6px}.file-item:hover{background:#1f2937;color:var(--text)}.file-item.active{background:#1f2937;color:var(--text);border-right:2px solid var(--primary)}
.editor-area{flex:1;display:flex;flex-direction:column}.tabs{display:flex;background:var(--surface);border-bottom:1px solid var(--border);height:30px;overflow-x:auto}
.tab{padding:5px 14px;cursor:pointer;font-size:12px;border-left:1px solid var(--border);color:var(--text2);display:flex;align-items:center;gap:4px;white-space:nowrap}.tab.active{background:var(--bg);color:var(--text);border-top:2px solid var(--primary)}
.editor{flex:1;display:flex}textarea.editor-pane{flex:1;background:#0d1117;color:#c9d1d9;border:none;padding:16px;font-family:monospace;font-size:13px;line-height:1.6;resize:none;outline:none;direction:ltr;text-align:left;tab-size:2}
.preview-panel{width:50%;border-right:1px solid var(--border);display:none;flex-direction:column}.preview-panel.open{display:flex}.preview-header{background:var(--surface);padding:4px 10px;font-size:11px;color:var(--text2);display:flex;justify-content:space-between;height:24px;align-items:center}
.preview-frame{flex:1;background:white;border:none}.statusbar{background:var(--surface);border-top:1px solid var(--border);padding:2px 12px;font-size:11px;color:var(--text2);height:20px;display:flex;align-items:center;justify-content:space-between}</style></head>
<body><div class="topbar"><div class="logo">🚀 CodeForge IDE</div><div style="display:flex;gap:4px"><button class="btn" onclick="newFile()">📄 +</button><button class="btn" onclick="save()">💾 حفظ</button><button class="btn btn-primary" onclick="run()">▶ تشغيل</button><button class="btn" onclick="download()">📥</button></div></div>
<div class="main"><div class="sidebar"><h3>📁 الملفات</h3><div id="fileList"></div></div>
<div class="editor-area"><div class="tabs" id="tabs"></div><div class="editor"><textarea class="editor-pane" id="editor" placeholder="// اكتب الكود هنا..." spellcheck="false"></textarea><div class="preview-panel" id="previewPanel"><div class="preview-header"><span>👁 المعاينة</span><button class="btn" onclick="refresh()" style="padding:2px 6px;font-size:10px">🔄</button></div><iframe class="preview-frame" id="previewFrame"></iframe></div></div></div></div>
<div class="statusbar"><span id="fileInfo">index.html | HTML</span><span id="saveInfo">لم يحفظ</span><span>CodeForge v1.0</span></div>
<script>
let files=[{name:'index.html',content:'<!DOCTYPE html>\\n<html lang="ar">\\n<head>\\n<meta charset="UTF-8">\\n<title>مشروعي</title>\\n<style>body{font-family:system-ui;background:#0a0a14;color:white;display:flex;justify-content:center;align-items:center;height:100vh}h1{color:#58a6ff}</style>\\n</head>\\n<body>\\n<h1>🚀 مرحباً!</h1>\\n<script>console.log("CodeForge")</script>\\n</body>\\n</html>',lang:'html'},{name:'style.css',content:'',lang:'css'},{name:'script.js',content:'',lang:'javascript'}];
let active=0;
const editor=document.getElementById('editor'),fileList=document.getElementById('fileList'),tabs=document.getElementById('tabs'),previewPanel=document.getElementById('previewPanel'),previewFrame=document.getElementById('previewFrame');
const icons={html:'🌐',css:'🎨',javascript:'📜',python:'🐍'};
function render(){fileList.innerHTML=files.map((f,i)=>'<div class="file-item '+(i===active?'active':'')+'" onclick="openFile('+i+')">'+(icons[f.lang]||'📄')+' '+f.name+'</div>').join('');tabs.innerHTML=files.map((f,i)=>'<div class="tab '+(i===active?'active':'')+'" onclick="openFile('+i+')">'+f.name+'</div>').join('')}
function openFile(i){active=i;editor.value=files[i].content;document.getElementById('fileInfo').textContent=files[i].name+' | '+files[i].lang.toUpperCase();render()}
function newFile(){const n=prompt('اسم الملف:','new.html');if(!n)return;const ext=n.split('.').pop();const langs={html:'html',css:'css',js:'javascript',py:'python'};files.push({name:n,content:'',lang:langs[ext]||'text'});active=files.length-1;openFile(active)}
editor.addEventListener('input',()=>{files[active].content=editor.value})
function run(){previewPanel.classList.add('open');let html=files.find(f=>f.name.endsWith('.html'))||files[0];let h=html.content;files.forEach(f=>{if(f.name.endsWith('.css'))h=h.replace('</head>','<style>'+f.content+'</style></head>');if(f.name.endsWith('.js'))h=h.replace('</body>','<script>'+f.content+'</script></body>')});previewFrame.srcdoc=h;document.getElementById('saveInfo').textContent='تم التشغيل'}
function refresh(){run()}
function save(){const d={files:files};localStorage.setItem('codeforge',JSON.stringify(d));document.getElementById('saveInfo').textContent='تم الحفظ: '+new Date().toLocaleTimeString('ar-SA')}
function download(){let html=files.find(f=>f.name.endsWith('.html'))||files[0];let h=html.content;files.forEach(f=>{if(f.name.endsWith('.css'))h=h.replace('</head>','<style>'+f.content+'</style></head>');if(f.name.endsWith('.js'))h=h.replace('</body>','<script>'+f.content+'</script></body>')});const b=new Blob([h],{type:'text/html'});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='project.html';a.click()}
const saved=localStorage.getItem('codeforge');if(saved){try{const d=JSON.parse(saved);files=d.files}catch(e){}}
openFile(0);
</script></body></html>'''
    
    def _website(self,a,p):
        c=a['colors']
        st=a['subtype']
        if st=='ecommerce':
            return f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>متجري</title>
<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{font-family:system-ui;background:#0a0a14;color:white}}nav{{background:#1a1a2e;padding:14px 24px;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #2a2a45;position:sticky;top:0;z-index:100}}.logo{{font-size:1.3rem;font-weight:700;color:{c[0]}}}.nav-actions{{display:flex;gap:12px;align-items:center}}input{{padding:8px 14px;background:#0d0d1a;border:1px solid #333;border-radius:20px;color:white;font-family:inherit;width:200px}}.cart-btn{{background:{c[0]};border:none;color:white;padding:8px 16px;border-radius:20px;cursor:pointer;font-weight:600;position:relative}}.cart-count{{position:absolute;top:-6px;right:-6px;background:white;color:black;border-radius:50%;width:18px;height:18px;font-size:10px;display:flex;align-items:center;justify-content:center}}.products-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:20px;padding:30px;max-width:1200px;margin:0 auto}}.product-card{{background:#1a1a2e;border-radius:12px;overflow:hidden;border:1px solid #2a2a45;transition:all 0.3s;cursor:pointer}}.product-card:hover{{border-color:{c[0]};transform:translateY(-4px)}}.product-img{{width:100%;height:200px;background:linear-gradient(135deg,#2a2a45,#1a1a2e);display:flex;align-items:center;justify-content:center;font-size:3rem}}.product-info{{padding:16px}}.product-info h3{{font-size:1rem;margin-bottom:6px}}.product-price{{color:{c[0]};font-weight:700;font-size:1.2rem}}.add-cart{{background:{c[0]};color:white;border:none;padding:8px 16px;border-radius:6px;cursor:pointer;font-weight:600;margin-top:8px;width:100%}}.cart-panel{{position:fixed;top:0;left:-400px;width:380px;height:100vh;background:#1a1a2e;border-right:1px solid #2a2a45;z-index:200;transition:left 0.3s;padding:20px;overflow-y:auto}}.cart-panel.open{{left:0}}.overlay{{position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.6);z-index:199;display:none}}.overlay.open{{display:block}}.cart-item{{display:flex;gap:12px;padding:12px 0;border-bottom:1px solid #2a2a45}}footer{{text-align:center;padding:24px;color:#666;border-top:1px solid #2a2a45}}</style></head>
<body><nav><div class="logo">🛍️ متجري</div><div class="nav-actions"><input placeholder="🔍 بحث..."><button class="cart-btn" onclick="toggleCart()">🛒 <span class="cart-count" id="cartCount">0</span></button></div></nav>
<div class="products-grid" id="productsGrid"></div><div class="overlay" id="overlay" onclick="toggleCart()"></div><div class="cart-panel" id="cartPanel"><h2>🛒 سلة التسوق</h2><div id="cartItems"></div><h3 style="margin-top:16px">الإجمالي: <span id="totalPrice" style="color:{c[0]}">$0</span></h3><button class="add-cart" style="margin-top:16px" onclick="checkout()">💳 إتمام الشراء</button></div>
<footer><p>© 2024 متجري | مبني بواسطة AI Forge</p></footer>
<script>
const products=[{{id:1,name:'منتج 1',price:99,emoji:'📱'}},{{id:2,name:'منتج 2',price:149,emoji:'💻'}},{{id:3,name:'منتج 3',price:79,emoji:'🎧'}},{{id:4,name:'منتج 4',price:199,emoji:'⌚'}},{{id:5,name:'منتج 5',price:49,emoji:'📦'}},{{id:6,name:'منتج 6',price:299,emoji:'🎮'}}];
let cart=JSON.parse(localStorage.getItem('cart')||'[]');
function renderProducts(){{document.getElementById('productsGrid').innerHTML=products.map(p=>'<div class="product-card"><div class="product-img">'+p.emoji+'</div><div class="product-info"><h3>'+p.name+'</h3><div class="product-price">$'+p.price+'</div><button class="add-cart" onclick="addToCart('+p.id+')">🛒 أضف للسلة</button></div></div>').join('')}}
function addToCart(id){{const p=products.find(p=>p.id===id);const e=cart.find(i=>i.id===id);e?e.qty++:cart.push({{...p,qty:1}});saveCart()}}
function saveCart(){{localStorage.setItem('cart',JSON.stringify(cart));updateCartUI()}}
function updateCartUI(){{document.getElementById('cartCount').textContent=cart.reduce((s,i)=>s+i.qty,0);document.getElementById('cartItems').innerHTML=cart.map(i=>'<div class="cart-item"><span>'+i.emoji+'</span><div style="flex:1"><strong>'+i.name+'</strong><br>$'+i.price+' × '+i.qty+'</div><button onclick="removeFromCart('+i.id+')" style="background:transparent;border:none;color:red;cursor:pointer">🗑</button></div>').join('');document.getElementById('totalPrice').textContent='$'+cart.reduce((s,i)=>s+i.price*i.qty,0)}}
function removeFromCart(id){{cart=cart.filter(i=>i.id!==id);saveCart()}}
function toggleCart(){{document.getElementById('cartPanel').classList.toggle('open');document.getElementById('overlay').classList.toggle('open')}}
function checkout(){{if(cart.length>0){{alert('✅ تم الطلب بنجاح!');cart=[];saveCart();toggleCart()}}else{{alert('السلة فارغة')}}}}
renderProducts();updateCartUI();
</script></body></html>'''
        elif st=='dashboard':
            return f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><title>لوحة التحكم</title>
<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{font-family:system-ui;background:#0a0a14;color:white;display:flex;height:100vh}}.sidebar{{width:240px;background:#1a1a2e;padding:20px;border-left:1px solid #2a2a45;display:flex;flex-direction:column;gap:4px}}.sidebar h2{{color:{c[0]};margin-bottom:20px;font-size:1.2rem}}.sidebar a{{color:#aaa;text-decoration:none;padding:10px 14px;border-radius:8px;font-size:14px;display:flex;align-items:center;gap:8px}}.sidebar a:hover,.sidebar a.active{{background:#0d0d1a;color:white}}.main{{flex:1;overflow-y:auto;padding:24px}}.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;margin-bottom:24px}}.stat{{background:#1a1a2e;padding:20px;border-radius:12px;border:1px solid #2a2a45}}.stat h3{{font-size:12px;color:#aaa;margin-bottom:8px}}.stat .value{{font-size:2rem;font-weight:700;color:{c[0]}}}.chart{{background:#1a1a2e;padding:20px;border-radius:12px;border:1px solid #2a2a45;margin-bottom:20px}}.bar{{height:30px;background:{c[0]};border-radius:4px;margin:8px 0;display:flex;align-items:center;padding:0 10px;font-size:12px;font-weight:600}}.table{{width:100%;background:#1a1a2e;border-radius:12px;overflow:hidden}}.table th,.table td{{padding:12px 16px;text-align:right;border-bottom:1px solid #2a2a45;font-size:13px}}.table th{{background:#0d0d1a;color:#aaa;font-size:11px}}.badge{{padding:4px 10px;border-radius:12px;font-size:11px;font-weight:600}}.badge-success{{background:rgba(63,185,80,0.2);color:#3fb950}}</style></head>
<body><div class="sidebar"><h2>📊 لوحة التحكم</h2><a href="#" class="active">📈 الرئيسية</a><a href="#">👥 المستخدمين</a><a href="#">📦 المنتجات</a><a href="#">📋 الطلبات</a><a href="#">⚙️ الإعدادات</a></div>
<div class="main"><h1 style="margin-bottom:20px">مرحباً بك!</h1><div class="stats"><div class="stat"><h3>المستخدمين</h3><div class="value">12,543</div></div><div class="stat"><h3>الإيرادات</h3><div class="value">$45,290</div></div><div class="stat"><h3>الطلبات</h3><div class="value">1,832</div></div><div class="stat"><h3>نسبة النمو</h3><div class="value">+24%</div></div></div>
<div class="chart"><h3 style="margin-bottom:12px">📊 المبيعات الشهرية</h3><div class="bar" style="width:80%">يناير - 80%</div><div class="bar" style="width:65%">فبراير - 65%</div><div class="bar" style="width:90%">مارس - 90%</div><div class="bar" style="width:75%">أبريل - 75%</div><div class="bar" style="width:95%">مايو - 95%</div></div>
<div class="chart"><h3 style="margin-bottom:12px">📋 آخر الطلبات</h3><table class="table"><tr><th>رقم</th><th>العميل</th><th>المبلغ</th><th>الحالة</th></tr><tr><td>#1001</td><td>أحمد</td><td>$199</td><td><span class="badge badge-success">مكتمل</span></td></tr><tr><td>#1002</td><td>سارة</td><td>$149</td><td><span class="badge badge-success">مكتمل</span></td></tr></table></div></div></body></html>'''
        else:
            return f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>موقعي</title>
<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{font-family:system-ui;background:#0a0a14;color:white;line-height:1.6}}nav{{background:#1a1a2e;padding:16px 24px;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #2a2a45;position:sticky;top:0;z-index:100}}.logo{{font-size:1.4rem;font-weight:700;color:{c[0]}}}.nav-links a{{color:#ccc;text-decoration:none;margin:0 12px;font-size:14px}}.nav-links a:hover{{color:{c[0]}}}.hero{{text-align:center;padding:120px 20px;background:linear-gradient(135deg,#1a1a2e,#0f3460)}}.hero h1{{font-size:3.5rem;margin-bottom:16px}}.hero span{{color:{c[0]}}}.hero p{{color:#aaa;font-size:1.3rem;max-width:600px;margin:0 auto 30px}}.btn{{display:inline-block;background:{c[0]};color:white;padding:16px 36px;border-radius:10px;text-decoration:none;font-weight:700;cursor:pointer;border:none;font-size:1.1rem;transition:all 0.3s}}.btn:hover{{transform:translateY(-3px);box-shadow:0 15px 40px {c[0]}44}}.section{{padding:80px 24px;max-width:1100px;margin:0 auto}}.section h2{{text-align:center;font-size:2.5rem;margin-bottom:50px;color:{c[0]}}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:28px}}.card{{background:#1a1a2e;padding:32px;border-radius:16px;border:1px solid #2a2a45;text-align:center;transition:all 0.3s}}.card:hover{{border-color:{c[0]};transform:translateY(-5px)}}.card-icon{{font-size:3rem;margin-bottom:16px}}.card h3{{margin-bottom:10px}}.card p{{color:#aaa}}footer{{text-align:center;padding:30px;color:#666;border-top:1px solid #2a2a45}}@media(max-width:768px){{.hero h1{{font-size:2rem}}}}</style></head>
<body><nav><div class="logo">🚀 موقعي</div><div class="nav-links"><a href="#">الرئيسية</a><a href="#">الميزات</a><a href="#">الأسعار</a><a href="#">اتصل بنا</a></div></nav>
<section class="hero"><h1>مرحباً بكم في <span>موقعي</span></h1><p>نقدم أفضل الحلول الرقمية المتطورة لتنمية أعمالك وتحقيق أهدافك.</p><button class="btn">ابدأ الآن</button></section>
<section class="section"><h2>🎯 لماذا نحن؟</h2><div class="grid"><div class="card"><div class="card-icon">⚡</div><h3>سرعة فائقة</h3><p>أداء استثنائي مع تحميل فوري</p></div><div class="card"><div class="card-icon">🔒</div><h3>أمان كامل</h3><p>حماية متطورة لبياناتك</p></div><div class="card"><div class="card-icon">📱</div><h3>متجاوب</h3><p>يعمل على جميع الأجهزة</p></div></div></section>
<footer><p>© 2024 موقعي | مبني بواسطة AI Forge</p></footer></body></html>'''
    
    def _game(self,a,p):
        st=a['subtype']
        if st=='racing':return '<!DOCTYPE html><html lang="ar"><head><meta charset="UTF-8"><title>🏎️ سباق</title><style>*{margin:0;padding:0}body{background:#111;display:flex;justify-content:center;align-items:center;height:100vh;font-family:system-ui}canvas{border:3px solid #333;border-radius:8px}.hud{position:fixed;top:10px;color:white;font-weight:700;display:flex;gap:20px}</style></head><body><div class="hud"><span>🏆 <span id="s">0</span></span><span>⚡ <span id="sp">1x</span></span></div><canvas id="c" width="400" height="600"></canvas><script>const c=document.getElementById("c"),ctx=c.getContext("2d");let p={x:180,y:520,w:40,h:60},enemies=[],road=[],score=0,speed=3;for(let i=0;i<20;i++)road.push({x:198,y:i*30,w:4,h:20});function update(){road.forEach(r=>{r.y+=speed;if(r.y>600)r.y=-20});if(Math.random()<0.03)enemies.push({x:Math.random()*360,y:-60,w:40,h:60});p.x+=(keys.right?5:0)-(keys.left?5:0);p.x=Math.max(20,Math.min(340,p.x));enemies.forEach(e=>{e.y+=2+speed*0.7;if(e.y>660)e.y=-60;if(Math.abs(e.x-p.x)<35&&Math.abs(e.y-p.y)<55){enemies=[];score=0;speed=3}});enemies=enemies.filter(e=>e.y<660);score++;speed=3+Math.floor(score/200);document.getElementById("s").textContent=score;document.getElementById("sp").textContent=speed.toFixed(1)+"x";ctx.fillStyle="#333";ctx.fillRect(0,0,400,600);ctx.fillStyle="#666";ctx.fillRect(60,0,280,600);road.forEach(r=>{ctx.fillStyle="#fff";ctx.fillRect(r.x,r.y,r.w,r.h)});ctx.strokeStyle="#fff";ctx.setLineDash([30,20]);ctx.beginPath();ctx.moveTo(130,0);ctx.lineTo(130,600);ctx.stroke();ctx.beginPath();ctx.moveTo(270,0);ctx.lineTo(270,600);ctx.stroke();ctx.setLineDash([]);enemies.forEach(e=>{ctx.fillStyle="#e94560";ctx.fillRect(e.x,e.y,e.w,e.h)});ctx.fillStyle="#00d4ff";ctx.shadowBlur=15;ctx.shadowColor="#00d4ff";ctx.fillRect(p.x,p.y,p.w,p.h);ctx.shadowBlur=0}const keys={};document.addEventListener("keydown",e=>{if(e.key==="ArrowLeft")keys.left=!0;if(e.key==="ArrowRight")keys.right=!0});document.addEventListener("keyup",e=>{if(e.key==="ArrowLeft")keys.left=!1;if(e.key==="ArrowRight")keys.right=!1});setInterval(update,30)</script></body></html>'
        elif st=='snake':return '<!DOCTYPE html><html lang="ar"><head><meta charset="UTF-8"><title>🐍 ثعبان</title><style>*{margin:0;padding:0}body{background:#0a0a14;display:flex;justify-content:center;align-items:center;height:100vh}canvas{border:2px solid #4CAF50;border-radius:8px}.score{color:white;text-align:center;font-size:1.2rem;margin-bottom:8px}</style></head><body><div><div class="score">🐍 <span id="s">0</span></div><canvas id="c" width="400" height="400"></canvas></div><script>const c=document.getElementById("c"),ctx=c.getContext("2d");let snake=[{x:200,y:200}],food={x:100,y:100},dir={x:10,y:0},score=0;function update(){const h={x:snake[0].x+dir.x,y:snake[0].y+dir.y};if(h.x<0||h.x>=400||h.y<0||h.y>=400||snake.some(s=>s.x===h.x&&s.y===h.y)){snake=[{x:200,y:200}];score=0;dir={x:10,y:0}}snake.unshift(h);if(h.x===food.x&&h.y===food.y){score+=10;food={x:Math.floor(Math.random()*39)*10,y:Math.floor(Math.random()*39)*10}}else{snake.pop()}document.getElementById("s").textContent=score;ctx.fillStyle="#1a1a2e";ctx.fillRect(0,0,400,400);ctx.fillStyle="#4CAF50";snake.forEach(s=>ctx.fillRect(s.x,s.y,10,10));ctx.fillStyle="#e94560";ctx.fillRect(food.x,food.y,10,10)}document.addEventListener("keydown",e=>{if(e.key==="ArrowUp"&&dir.y===0)dir={x:0,y:-10};if(e.key==="ArrowDown"&&dir.y===0)dir={x:0,y:10};if(e.key==="ArrowLeft"&&dir.x===0)dir={x:-10,y:0};if(e.key==="ArrowRight"&&dir.x===0)dir={x:10,y:0}});setInterval(update,100)</script></body></html>'
        elif st=='shooter':return '<!DOCTYPE html><html lang="ar"><head><meta charset="UTF-8"><title>🚀 حرب فضائية</title><style>*{margin:0;padding:0}body{background:#000;display:flex;justify-content:center;align-items:center;height:100vh}canvas{border:1px solid #333}.hud{position:fixed;top:10px;color:white;display:flex;gap:20px}</style></head><body><div class="hud"><span>🏆 <span id="s">0</span></span><span>❤️ <span id="l">3</span></span></div><canvas id="c" width="400" height="600"></canvas><script>const c=document.getElementById("c"),ctx=c.getContext("2d");let p={x:180,y:530,w:40,h:30},bullets=[],enemies=[],score=0,lives=3;function update(){p.x+=(keys.right?5:0)-(keys.left?5:0);p.x=Math.max(0,Math.min(360,p.x));if(keys.space&&bullets.length<3){bullets.push({x:p.x+18,y:p.y});keys.space=!1}bullets.forEach(b=>b.y-=8);bullets=bullets.filter(b=>b.y>-12);Math.random()<0.03&&enemies.push({x:Math.random()*370,y:-25,w:30,h:25});enemies.forEach(e=>{e.y+=2;bullets.forEach((b,i)=>{if(b.x<e.x+30&&b.x+4>e.x&&b.y<e.y+25&&b.y+12>e.y){enemies.splice(enemies.indexOf(e),1);bullets.splice(i,1);score+=100}});if(e.x<p.x+40&&e.x+30>p.x&&e.y<p.y+30&&e.y+25>p.y){enemies.splice(enemies.indexOf(e),1);lives--;if(lives<=0){enemies=[];score=0;lives=3}}});enemies=enemies.filter(e=>e.y<620);document.getElementById("s").textContent=score;document.getElementById("l").textContent=lives;ctx.fillStyle="#000";ctx.fillRect(0,0,400,600);ctx.fillStyle="#0ff";ctx.fillRect(p.x,p.y,p.w,p.h);ctx.fillStyle="#ff0";bullets.forEach(b=>ctx.fillRect(b.x,b.y,4,12));ctx.fillStyle="#e94560";enemies.forEach(e=>ctx.fillRect(e.x,e.y,e.w,e.h))}const keys={};document.addEventListener("keydown",e=>{if(e.key==="ArrowLeft")keys.left=!0;if(e.key==="ArrowRight")keys.right=!0;if(e.key===" "){keys.space=!0;e.preventDefault()}});document.addEventListener("keyup",e=>{if(e.key==="ArrowLeft")keys.left=!1;if(e.key==="ArrowRight")keys.right=!1});setInterval(update,30)</script></body></html>'
        elif st=='rpg':return '<!DOCTYPE html><html lang="ar"><head><meta charset="UTF-8"><title>⚔️ RPG</title><style>*{margin:0;padding:0}body{background:#0a0a14;display:flex;justify-content:center;align-items:center;height:100vh;font-family:system-ui;color:white}.game{text-align:center}.stats{display:flex;gap:20px;justify-content:center;margin:16px 0}.map{width:400px;height:300px;background:#1a1a2e;border:2px solid #333;border-radius:8px;position:relative;margin:16px auto;overflow:hidden}.player{width:30px;height:30px;background:#e94560;border-radius:50%;position:absolute;transition:all 0.2s}.enemy{width:25px;height:25px;background:#ff9800;border-radius:4px;position:absolute}.log{background:#1a1a2e;padding:10px;border-radius:8px;max-width:400px;margin:0 auto;height:100px;overflow-y:auto;text-align:right;font-size:13px;color:#aaa}button{background:#e94560;color:white;border:none;padding:8px 16px;border-radius:6px;cursor:pointer;margin:4px;font-weight:600}</style></head><body><div class="game"><h2>⚔️ مغامرة RPG</h2><div class="stats"><span>❤️ <span id="hp">100</span></span><span>⚡ <span id="mp">50</span></span><span>🏆 <span id="xp">0</span></span><span>💰 <span id="gold">0</span></span></div><div class="map" id="map"><div class="player" id="player" style="left:185px;top:135px"></div></div><div><button onclick="move(0,-20)">⬆️</button><button onclick="move(-20,0)">⬅️</button><button onclick="move(20,0)">➡️</button><button onclick="move(0,20)">⬇️</button><button onclick="attack()">⚔️ هجوم</button><button onclick="heal()">💚 علاج</button></div><div class="log" id="log"></div></div><script>let hp=100,mp=50,xp=0,gold=0,px=185,py=135;let enemies=[{x:100,y:100,hp:30},{x:250,y:80,hp:40},{x:150,y:200,hp:50}];function log(msg){document.getElementById("log").innerHTML="> "+msg+"<br>"+document.getElementById("log").innerHTML.split("<br>").slice(0,9).join("<br>")}function update(){document.getElementById("hp").textContent=hp;document.getElementById("mp").textContent=mp;document.getElementById("xp").textContent=xp;document.getElementById("gold").textContent=gold;document.getElementById("player").style.left=px+"px";document.getElementById("player").style.top=py+"px";document.getElementById("map").querySelectorAll(".enemy").forEach(e=>e.remove());enemies.forEach(e=>{const d=document.createElement("div");d.className="enemy";d.style.left=e.x+"px";d.style.top=e.y+"px";document.getElementById("map").appendChild(d)})}function move(dx,dy){px=Math.max(0,Math.min(370,px+dx));py=Math.max(0,Math.min(270,py+dy));if(Math.random()<0.3){hp-=5;log("⚠️ تعثرت وخسرت 5 HP")}update()}function attack(){if(mp<10)return log("❌ لا يوجد مانا");mp-=10;const n=enemies.find(e=>Math.abs(e.x-px)<50&&Math.abs(e.y-py)<50);if(n){n.hp-=25;xp+=15;if(n.hp<=0){enemies.splice(enemies.indexOf(n),1);gold+=50;xp+=30;log("✅ قتلت عدواً! +50 ذهب")}else{log("⚔️ ضربت عدواً!")}}else{log("❌ لا يوجد أعداء قريبين")}update()}function heal(){if(gold<20)return log("❌ لا يوجد ذهب");gold-=20;hp=Math.min(100,hp+30);mp=Math.min(50,mp+15);log("💚 تعافيت!");update()}update();log("⚔️ ابدأ مغامرتك!")</script></body></html>'
        else:return '<!DOCTYPE html><html lang="ar"><head><meta charset="UTF-8"><title>🎮 لعبة</title><style>*{margin:0;padding:0}body{background:#0a0a14;display:flex;justify-content:center;align-items:center;height:100vh}canvas{border:2px solid #e94560;border-radius:8px}</style></head><body><canvas id="c" width="400" height="500"></canvas><script>const c=document.getElementById("c"),ctx=c.getContext("2d");let p={x:180,y:440,w:40,h:15},objects=[],score=0;function update(){p.x+=(keys.right?5:0)-(keys.left?5:0);p.x=Math.max(0,Math.min(360,p.x));Math.random()<0.05&&objects.push({x:Math.random()*370,y:-20,w:25,h:25,speed:3+Math.random()*4});objects.forEach(o=>{o.y+=o.speed;if(o.y+o.h>p.y&&o.x+o.w>p.x&&o.x<p.x+p.w){score+=10;objects.splice(objects.indexOf(o),1)}});objects=objects.filter(o=>o.y<500);ctx.fillStyle="#1a1a2e";ctx.fillRect(0,0,400,500);objects.forEach(o=>{ctx.fillStyle="#0ff";ctx.fillRect(o.x,o.y,o.w,o.h)});ctx.fillStyle="#e94560";ctx.fillRect(p.x,p.y,p.w,p.h);ctx.fillStyle="#fff";ctx.font="16px system-ui";ctx.fillText("Score: "+score,10,25)}const keys={};document.addEventListener("keydown",e=>{if(e.key==="ArrowLeft")keys.left=!0;if(e.key==="ArrowRight")keys.right=!0});document.addEventListener("keyup",e=>{if(e.key==="ArrowLeft")keys.left=!1;if(e.key==="ArrowRight")keys.right=!1});setInterval(update,30)</script></body></html>'
    
    def _app(self,a,p):
        st=a['subtype']
        if st=='video_editor':return '<!DOCTYPE html><html lang="ar"><head><meta charset="UTF-8"><title>🎬 محرر فيديو</title><style>*{margin:0;padding:0;box-sizing:border-box}body{font-family:system-ui;background:#0d0d0d;color:white;height:100vh;display:flex;flex-direction:column}.topbar{background:#1a1a1a;padding:10px 20px;display:flex;justify-content:space-between;border-bottom:1px solid #333}.brand{color:#ff3b5c;font-weight:700}.btn{background:#ff3b5c;color:white;border:none;padding:8px 16px;border-radius:6px;cursor:pointer;font-weight:600}.workspace{display:flex;flex:1}.tools{width:240px;background:#1a1a1a;padding:16px;overflow-y:auto}.tools h3{font-size:11px;color:#aaa;margin-bottom:8px}.filter-grid{display:grid;grid-template-columns:1fr 1fr;gap:4px}.filter-item{padding:8px;background:#222;border:2px solid transparent;border-radius:4px;text-align:center;cursor:pointer;font-size:11px}.filter-item.active{border-color:#ff3b5c}.preview{flex:1;display:flex;align-items:center;justify-content:center;background:#000}video{max-width:100%;max-height:100%}input[type=file]{width:100%;padding:8px;background:#222;border:1px dashed #444;border-radius:4px;color:#aaa}select{width:100%;padding:6px;background:#222;color:white;border:1px solid #333;border-radius:4px}</style></head><body><div class="topbar"><div class="brand">🎬 VideoCraft</div><button class="btn">💾 تصدير</button></div><div class="workspace"><div class="tools"><h3>📁 تحميل</h3><input type="file" accept="video/*" onchange="loadV(event)"><h3 style="margin-top:12px">🎨 فلاتر</h3><div class="filter-grid"><div class="filter-item active" onclick="filter(\'none\',this)">عادي</div><div class="filter-item" onclick="filter(\'grayscale(100%)\',this)">أبيض</div><div class="filter-item" onclick="filter(\'sepia(80%)\',this)">قديم</div><div class="filter-item" onclick="filter(\'brightness(130%)\',this)">مشرق</div></div><h3 style="margin-top:12px">⚡ سرعة</h3><select onchange="speed(this.value)"><option value="0.5">0.5x</option><option value="1" selected>1x</option><option value="1.5">1.5x</option><option value="2">2x</option></select></div><div class="preview"><video id="v" controls style="display:none"></video><p id="dz" style="color:#555">اسحب فيديو هنا</p></div></div><script>const v=document.getElementById("v"),dz=document.getElementById("dz");function loadV(e){const f=e.target.files[0];if(f){v.src=URL.createObjectURL(f);v.style.display="block";dz.style.display="none"}}function filter(f,el){v.style.filter=f;document.querySelectorAll(".filter-item").forEach(e=>e.classList.remove("active"));el.classList.add("active")}function speed(s){v.playbackRate=parseFloat(s)}</script></body></html>'
        elif st=='drawing':return '<!DOCTYPE html><html lang="ar"><head><meta charset="UTF-8"><title>🎨 رسم</title><style>*{margin:0;padding:0}body{background:#0a0a14;display:flex;flex-direction:column;height:100vh}.toolbar{background:#1a1a2e;padding:10px;display:flex;gap:8px;align-items:center}.toolbar button{background:#2a2a45;color:white;border:none;padding:8px 14px;border-radius:6px;cursor:pointer}.toolbar button.active{background:#e94560}canvas{flex:1;cursor:crosshair}</style></head><body><div class="toolbar"><button class="active" onclick="tool(\'pen\')">✏️</button><button onclick="tool(\'eraser\')">🧹</button><input type="color" id="color" value="#e94560"><input type="range" id="size" min="1" max="20" value="3"><button onclick="clearAll()">🗑</button><button onclick="save()">💾</button></div><canvas id="c"></canvas><script>const c=document.getElementById("c"),ctx=c.getContext("2d");c.width=window.innerWidth;c.height=window.innerHeight-50;let ct="pen",drawing=!1,sx,sy,color="#e94560",size=3;document.getElementById("color").onchange=e=>color=e.target.value;document.getElementById("size").onchange=e=>size=e.target.value;function tool(t){ct=t;document.querySelectorAll("button").forEach(b=>b.classList.remove("active"));event.target.classList.add("active")}c.onmousedown=e=>{drawing=!0;sx=e.offsetX;sy=e.offsetY;if(ct==="pen"){ctx.beginPath();ctx.moveTo(sx,sy)}};c.onmousemove=e=>{if(!drawing)return;if(ct==="pen"){ctx.strokeStyle=color;ctx.lineWidth=size;ctx.lineCap="round";ctx.lineTo(e.offsetX,e.offsetY);ctx.stroke()}else{ctx.clearRect(e.offsetX-10,e.offsetY-10,20,20)}};c.onmouseup=()=>drawing=!1;function clearAll(){ctx.clearRect(0,0,c.width,c.height)}function save(){const a=document.createElement("a");a.href=c.toDataURL();a.download="drawing.png";a.click()}</script></body></html>'
        else:return '<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><title>📱 تطبيق</title><style>*{margin:0;padding:0}body{font-family:system-ui;background:#0a0a14;color:white;display:flex;justify-content:center;padding:20px;min-height:100vh}.app{max-width:500px;width:100%}h1{color:#e94560;text-align:center;margin-bottom:20px}.input-row{display:flex;gap:8px;margin-bottom:16px}input{flex:1;padding:12px;background:#1a1a2e;border:1px solid #2a2a45;border-radius:8px;color:white;font-size:15px}button{padding:12px 20px;border:none;border-radius:8px;cursor:pointer;font-weight:600;background:#e94560;color:white}.list-item{background:#1a1a2e;padding:14px;border-radius:8px;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;border:1px solid #2a2a45}.list-item.done{opacity:0.5;text-decoration:line-through}</style></head><body><div class="app"><h1>📱 المهام</h1><div class="input-row"><input id="inp" placeholder="مهمة جديدة..." onkeypress="if(event.key===\'Enter\')add()"><button onclick="add()">➕</button></div><ul id="list"></ul></div><script>let tasks=JSON.parse(localStorage.getItem("t")||"[]");function save(){localStorage.setItem("t",JSON.stringify(tasks));render()}function render(){document.getElementById("list").innerHTML=tasks.map((t,i)=>\'<li class="list-item \'+(t.done?"done":"")+\'"><span onclick="toggle(\'+i+\')">\'+t.text+\'</span><button onclick="del(\'+i+\')">🗑</button></li>\').join("")||"لا توجد مهام"}function add(){const t=document.getElementById("inp").value.trim();if(t){tasks.unshift({text:t,done:!1});document.getElementById("inp").value="";save()}}function toggle(i){tasks[i].done=!tasks[i].done;save()}function del(i){tasks.splice(i,1);save()}render()</script></body></html>'

engine = UltraEngine()

def extract_code(text):
    if not text: return ''
    m = re.search(r'(<!DOCTYPE.*?</html>)', text, re.DOTALL|re.IGNORECASE)
    if m: return m.group(1).strip()
    m = re.search(r'```(?:html|python|javascript)?\s*\n(.*?)```', text, re.DOTALL)
    if m: return m.group(1).strip()
    return text.strip()

HOME_PAGE = '''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>🚀 AI Forge Ultimate</title>
<style>:root{--bg:#0a0a14;--surface:#12122a;--surface2:#1a1a35;--primary:#6c5ce7;--primary2:#a855f7;--accent:#00d4ff;--text:#e8e8f0;--text2:#a0a0c0;--border:#2a2a45;--success:#00e676;--radius:16px}
*{margin:0;padding:0;box-sizing:border-box}body{font-family:system-ui;background:var(--bg);color:var(--text);min-height:100vh}
.bg-animation{position:fixed;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:0;opacity:0.1}
.bg-circle{position:absolute;border-radius:50%;background:radial-gradient(circle,var(--primary),transparent);animation:float 20s infinite}
.bg-circle:nth-child(1){width:500px;height:500px;top:-100px;right:-50px}
.bg-circle:nth-child(2){width:350px;height:350px;bottom:-80px;left:-30px;background:radial-gradient(circle,var(--primary2),transparent);animation-delay:-8s}
@keyframes float{0%,100%{transform:translate(0,0) scale(1)}50%{transform:translate(30px,-50px) scale(1.1)}}
.app{position:relative;z-index:1}
.header{background:rgba(10,10,20,0.9);backdrop-filter:blur(20px);padding:16px 28px;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--border);position:sticky;top:0;z-index:100}
.logo{font-size:1.6rem;font-weight:800;background:linear-gradient(135deg,var(--primary),var(--accent));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.status{background:rgba(0,230,118,0.15);color:var(--success);padding:6px 16px;border-radius:20px;font-size:12px;font-weight:600;border:1px solid rgba(0,230,118,0.3)}
.container{max-width:1300px;margin:0 auto;padding:30px 20px}
.hero{text-align:center;padding:50px 20px}
.hero h1{font-size:3.2rem;font-weight:900;margin-bottom:12px;background:linear-gradient(135deg,#fff,#a0a0c0);-webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1.2}
.hero .highlight{background:linear-gradient(135deg,var(--primary),var(--accent));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.hero p{font-size:1.15rem;color:var(--text2);max-width:650px;margin:0 auto 20px;line-height:1.7}
.cards-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px;margin-top:30px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:28px;cursor:pointer;transition:all 0.3s;position:relative;overflow:hidden}
.card:hover{transform:translateY(-4px);border-color:var(--primary);box-shadow:0 8px 32px rgba(0,0,0,0.3),0 0 40px rgba(108,92,231,0.1)}
.card::before{content:'';position:absolute;top:0;left:0;width:100%;height:3px;background:linear-gradient(90deg,var(--primary),var(--accent));transform:scaleX(0);transition:transform 0.3s}
.card:hover::before{transform:scaleX(1)}
.card-icon{font-size:2.8rem;margin-bottom:14px}
.card h3{font-size:1.2rem;margin-bottom:6px}
.card p{color:var(--text2);font-size:0.9rem;line-height:1.5}
.builder{display:none;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:28px;margin-top:16px}
.builder.active{display:block;animation:slideUp 0.3s}
@keyframes slideUp{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}
.builder-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}
.back-btn{background:var(--surface2);border:1px solid var(--border);color:var(--text);padding:8px 18px;border-radius:8px;cursor:pointer;font-family:inherit}
textarea{width:100%;padding:18px;background:var(--surface2);border:2px solid var(--border);border-radius:12px;color:var(--text);font-family:inherit;font-size:15px;resize:vertical;min-height:120px;outline:none}
textarea:focus{border-color:var(--primary)}
.build-btn{width:100%;padding:15px;margin-top:14px;background:linear-gradient(135deg,var(--primary),var(--primary2));color:white;border:none;border-radius:12px;font-size:17px;font-weight:700;cursor:pointer}
.build-btn:disabled{opacity:0.5;cursor:not-allowed}
.result{display:none;margin-top:18px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);overflow:hidden}
.result.active{display:block;animation:slideUp 0.3s}
.result-tabs{display:flex;background:var(--surface2)}
.tab{padding:12px 22px;cursor:pointer;font-weight:600;font-size:14px;color:var(--text2)}
.tab.active{color:white;border-bottom:2px solid var(--primary)}
.code-view{background:#0d0d1a;padding:20px;font-family:monospace;font-size:13px;direction:ltr;text-align:left;max-height:500px;overflow:auto;white-space:pre-wrap;color:#e0e0e0;display:none}
.code-view.active{display:block}
.preview-frame{width:100%;height:550px;border:none;background:white;display:none}
.preview-frame.active{display:block}
.actions{display:flex;gap:10px;padding:16px;flex-wrap:wrap}
.btn{padding:10px 22px;border-radius:8px;font-size:14px;font-weight:600;cursor:pointer;border:none;font-family:inherit}
.btn-copy{background:var(--surface2);color:var(--text);border:1px solid var(--border)}
.btn-preview{background:var(--accent);color:#000}
.btn-download{background:var(--success);color:#000}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:var(--surface);border:1px solid var(--border);padding:12px 24px;border-radius:10px;z-index:1000;animation:toastIn 0.3s;box-shadow:0 8px 32px rgba(0,0,0,0.3)}
@keyframes toastIn{from{opacity:0;transform:translateX(-50%) translateY(20px)}to{opacity:1;transform:translateX(-50%) translateY(0)}}
@media(max-width:768px){.hero h1{font-size:2rem}.cards-grid{grid-template-columns:1fr}}</style></head>
<body><div class="bg-animation"><div class="bg-circle"></div><div class="bg-circle"></div></div><div class="app"><header class="header"><div class="logo">🚀 AI Forge Ultimate</div><div class="status">🟢 متصل | أقوى محرك بناء</div></header><div class="container"><div class="hero" id="heroSection"><h1>ابنِ <span class="highlight">أي شيء</span> تتخيله</h1><p>أقوى منصة بناء بالذكاء الاصطناعي. مواقع، تطبيقات، ألعاب، وحتى بيئة تطوير كاملة.</p></div><div class="cards-grid" id="cardsGrid"><div class="card" onclick="openBuilder(\'website\')"><div class="card-icon">🌐</div><h3>مواقع احترافية</h3><p>متاجر، مدونات، منصات، لوحات تحكم</p></div><div class="card" onclick="openBuilder(\'app\')"><div class="card-icon">📱</div><h3>تطبيقات ويب</h3><p>محرر فيديو، رسم، دردشة، والمزيد</p></div><div class="card" onclick="openBuilder(\'game\')"><div class="card-icon">🎮</div><h3>ألعاب متقدمة</h3><p>سباق، حرب فضائية، RPG، 3D</p></div><div class="card" onclick="openBuilder(\'ide\')"><div class="card-icon">💻</div><h3>بيئة تطوير IDE</h3><p>مثل Replit - محرر أكواد كامل</p></div></div><div class="builder" id="builderSection"><div class="builder-header"><h2 id="builderTitle">🎯 ماذا تريد أن تبني؟</h2><button class="back-btn" onclick="closeBuilder()">↩ رجوع</button></div><textarea id="promptInput" placeholder="صف مشروعك بالتفصيل..."></textarea><button class="build-btn" id="buildBtn" onclick="build()">⚡ توليد المشروع</button></div><div class="result" id="resultArea"><div class="result-tabs"><div class="tab active" onclick="showTab(\'code\')">📝 الكود</div><div class="tab" onclick="showTab(\'preview\')">👁 المعاينة</div></div><div class="code-view active" id="codeView"></div><iframe class="preview-frame" id="previewFrame"></iframe><div class="actions"><button class="btn btn-copy" onclick="copyCode()">📋 نسخ</button><button class="btn btn-preview" onclick="openPreview()">🔍 معاينة</button><button class="btn btn-download" onclick="downloadCode()">💾 تحميل</button></div></div></div></div>
<script>
let currentMode='',generatedCode='',projectId='';
function openBuilder(mode){currentMode=mode;document.getElementById('heroSection').style.display='none';document.getElementById('cardsGrid').style.display='none';document.getElementById('builderSection').classList.add('active');document.getElementById('resultArea').classList.remove('active');const t={'website':'🌐 ابنِ موقعاً','app':'📱 ابنِ تطبيقاً','game':'🎮 ابنِ لعبة','ide':'💻 ابنِ بيئة تطوير'};const e={'website':'موقع متجر إلكتروني كامل','app':'تطبيق محرر فيديو','game':'لعبة سباق سيارات','ide':'بيئة تطوير مثل Replit'};document.getElementById('builderTitle').textContent=t[mode];document.getElementById('promptInput').placeholder='مثال: '+e[mode];document.getElementById('promptInput').value='';document.getElementById('promptInput').focus()}
function closeBuilder(){document.getElementById('heroSection').style.display='block';document.getElementById('cardsGrid').style.display='grid';document.getElementById('builderSection').classList.remove('active');document.getElementById('resultArea').classList.remove('active')}
async function build(){const p=document.getElementById('promptInput').value.trim();if(!p)return showToast('⚠️ اكتب وصفاً');const b=document.getElementById('buildBtn');b.disabled=true;b.textContent='⏳ جاري البناء...';document.getElementById('resultArea').classList.remove('active');try{const r=await fetch('/api/build',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mode:currentMode,prompt:p})});const d=await r.json();if(d.error){showToast('❌ '+d.message)}else{generatedCode=d.code;projectId=d.project_id;document.getElementById('codeView').textContent=generatedCode;document.getElementById('codeView').classList.add('active');document.getElementById('previewFrame').classList.remove('active');document.querySelectorAll('.tab')[0].classList.add('active');document.querySelectorAll('.tab')[1].classList.remove('active');document.getElementById('resultArea').classList.add('active');document.getElementById('resultArea').scrollIntoView({behavior:'smooth'});showToast('✅ تم البناء!')}}catch(e){showToast('❌ فشل')}finally{b.disabled=false;b.textContent='⚡ توليد المشروع'}}
function showTab(t){document.querySelectorAll('.tab').forEach((tab,i)=>{tab.classList.toggle('active',(t==='code'&&i===0)||(t==='preview'&&i===1))});document.getElementById('codeView').classList.toggle('active',t==='code');document.getElementById('previewFrame').classList.toggle('active',t==='preview');if(t==='preview')document.getElementById('previewFrame').srcdoc=generatedCode}
function copyCode(){navigator.clipboard.writeText(generatedCode);showToast('📋 تم النسخ!')}
function openPreview(){if(projectId)window.open('/preview/'+projectId,'_blank')}
function downloadCode(){const blob=new Blob([generatedCode],{type:'text/html'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='project-'+Date.now()+'.html';a.click();showToast('💾 تم التحميل!')}
function showToast(m){const t=document.createElement('div');t.className='toast';t.textContent=m;document.body.appendChild(t);setTimeout(()=>t.remove(),3000)}
</script></body></html>'''

@app.route('/')
def home():return render_template_string(HOME_PAGE)

@app.route('/api/build', methods=['POST'])
def build():
    data=request.json
    mode=data.get('mode','website')
    prompt=data.get('prompt','')
    if not prompt:return jsonify({'error':True,'message':'اكتب وصفاً'})
    analysis=engine.analyze(prompt)
    if mode!='website':analysis['type']=mode
    code=engine.generate(analysis,prompt)
    if not code or len(code)<100:return jsonify({'error':True,'message':'فشل التوليد. حاول بوصف أدق.'})
    pid=str(uuid.uuid4())[:8]
    with open(f'previews/{pid}.html','w',encoding='utf-8') as f:f.write(code)
    return jsonify({'error':False,'code':code,'project_id':pid})

@app.route('/preview/<pid>')
def preview(pid):
    try:
        with open(f'previews/{pid}.html','r',encoding='utf-8') as f:return f.read()
    except:return 'المشروع غير موجود',404

if __name__=='__main__':
    import os
    port=int(os.environ.get('PORT',3000))
    print("🚀 AI Forge Ultimate | Port:",port)
    app.run(host='0.0.0.0',port=port,debug=False)
