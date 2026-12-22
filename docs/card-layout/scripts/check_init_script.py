import urllib.request, re, subprocess, base64
COOKIE=None
for l in open('nd.cookie.local',encoding='utf-8'):
    p=l.strip().split('\t')
    if len(p)>=7 and p[5]=='authjs.session-token': COOKIE='authjs.session-token='+p[6]
b=urllib.request.urlopen(urllib.request.Request('http://192.168.50.115:23000/',headers={'Cookie':COOKIE}),timeout=15).read().decode('utf-8','replace')
m=re.search(r'<script id="card-layout-init"[^>]*>(.*?)</script>', b, re.S)
print('found', bool(m))
s=m.group(1)
print('len',len(s),'HEAD',repr(s[:120]),'TAIL',repr(s[-180:]))
open('check_init.js','w',encoding='utf-8').write(s)
r=subprocess.run(['node','--check','check_init.js'],capture_output=True,text=True,timeout=20)
print('node --check:',r.returncode,r.stderr.strip()[:500])
# 提取 b64 解码看 CSS
mb=re.search(r"atob\('([^']+)'\)", s)
print('b64 found',bool(mb))
if mb:
    css=base64.b64decode(mb.group(1)).decode('utf-8')
    print('css len',len(css),'first',css[:160].replace('\n','|'))
    print('has section.group rule:', 'section.group{' in css)
