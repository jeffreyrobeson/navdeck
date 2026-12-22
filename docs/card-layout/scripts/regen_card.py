import os, base64, re, subprocess
ROOT = r"C:/Users/dwjiangjian/WorkBuddy/2026-12-21-14-19-58"
D = os.path.join(ROOT, "patch_files")
p = os.path.join(ROOT, "card_css.txt")
s = open(p, encoding="utf-8").read()
s = s.replace('background:rgba(10,16,30,.55)!important', 'background:rgba(10,16,30,.82)!important')
s = s.replace('background:rgba(255,255,255,.05)!important;border:1px solid rgba(255,255,255,.07)!important',
              'background:rgba(255,255,255,.075)!important;border:1px solid rgba(255,255,255,.1)!important')
open(p,"w",encoding="utf-8").write(s)
b64 = base64.b64encode(s.encode("utf-8")).decode()
GOOD = ("(function(){try{var v=localStorage.getItem('navdeck-card-layout');"
        "if(v!=='vertical'&&v!=='horizontal'){v='vertical';localStorage.setItem('navdeck-card-layout',v);}"
        "document.documentElement.dataset.cardLayout=v;"
        "var d=document.getElementById('navdeck-inline-layout');"
        "if(!d){d=document.createElement('style');d.id='navdeck-inline-layout';"
        "d.textContent=atob('" + b64 + "');document.head.appendChild(d);}"
        "}catch(e){document.documentElement.dataset.cardLayout='vertical';}})();")
open(os.path.join(ROOT,"inline_init_script.txt"),"w",encoding="utf-8").write(GOOD)
open(os.path.join(ROOT,"inline_css.txt"),"w",encoding="utf-8").write(s)
open("check_init.js","w",encoding="utf-8").write(GOOD)
r=subprocess.run(['node','--check','check_init.js'],capture_output=True,text=True)
print('script len',len(GOOD),'node --check',r.returncode)
assert r.returncode==0
nf=open(os.path.join(D,"nf.html"),encoding="utf-8",errors="replace").read()
m=re.search(r'<script id="card-layout-init"[^>]*>(.*?)</script>',nf,re.S)
BAD=m.group(1); print('BAD len',len(BAD),'diff',BAD!=GOOD)
for f in sorted(os.listdir(D)):
    q=os.path.join(D,f); t=open(q,encoding="utf-8",errors="replace").read()
    n1=t.count(BAD); n2=t.count(BAD.replace("'","\\'"))
    if n1:t=t.replace(BAD,GOOD)
    if n2:t=t.replace(BAD.replace("'","\\'"),GOOD.replace("'","\\'"))
    if n1 or n2:
        open(q,"w",encoding="utf-8").write(t); print('  %-18s %d/%d'%(f,n1,n2))
# CSS 副本 = 基础 + 新 CSS
base=open(os.path.join(ROOT,"navdeck-src",".next","static","chunks","2lxvvkyraso75-v4.css"),encoding="utf-8").read()
# 去掉上一轮追加的旧 card css（从 '/* === Dashy 风格' 起）
i=base.find('/* === Dashy 风格')
if i>0: base=base[:i]
out=base+"\n"+s
for f in ["2lxvvkyraso75-v4.css","2lxvvkyraso75-v3.css","2lxvvkyraso75-v2.css","2lxvvkyraso75.css"]:
    open(os.path.join(ROOT,"navdeck-src",".next","static","chunks",f),"w",encoding="utf-8").write(out)
print('css copies',len(out))
