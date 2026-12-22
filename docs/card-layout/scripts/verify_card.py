import base64,json,os,socket,struct,subprocess,sys,time,urllib.request,shutil
EDGE=r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
PORT=9376; PROFILE=r"C:/Users/dwjiangjian/WorkBuddy/2026-12-21-14-19-58/.edge-card-v"
shutil.rmtree(PROFILE,ignore_errors=True)
URL="http://192.168.50.115:23000/"
def hg(u):return urllib.request.urlopen(u,timeout=10).read()
def wc(w):
    r=w.split("://",1)[1];hp,p=r.split("/",1);h,x=hp.split(":")
    s=socket.create_connection((h,int(x)),timeout=15);k=base64.b64encode(os.urandom(16)).decode()
    s.sendall(("GET /%s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n"%(p,hp,k)).encode())
    b=b""
    while b"\r\n\r\n" not in b:b+=s.recv(4096)
    return s
def sd(s,o):
    d=json.dumps(o).encode();m=os.urandom(4);n=len(d)
    hd=bytes([0x81,0x80|n]) if n<126 else (bytes([0x81,0x80|126])+struct.pack("!H",n) if n<65536 else bytes([0x81,0x80|127])+struct.pack("!Q",n))
    s.sendall(hd+m+bytes(v^m[i%4] for i,v in enumerate(d)))
def rv(s):
    def rn(n):
        b=b""
        while len(b)<n:
            c=s.recv(n-len(b))
            if not c:raise EOFError
            b+=c
        return b
    h=rn(2);n=h[1]&0x7f
    if n==126:n=struct.unpack("!H",rn(2))[0]
    elif n==127:n=struct.unpack("!Q",rn(8))[0]
    return json.loads(rn(n).decode("utf-8","replace"))
def cl(s,c,m,p=None):
    sd(s,{"id":c,"method":m,"params":p or {}})
    while True:
        x=rv(s)
        if x.get("id")==c:return x
def ev(s,c,e):return cl(s,c,"Runtime.evaluate",{"expression":e,"returnByValue":True}).get("result",{}).get("result",{}).get("value")
ck=sys.argv[1]
pr=subprocess.Popen([EDGE,"--headless=new","--disable-gpu","--no-sandbox","--no-proxy-server",f"--user-data-dir={PROFILE}",f"--remote-debugging-port={PORT}","--window-size=1440,1000","about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    w=None
    for _ in range(40):
        try:
            for t in json.loads(hg(f"http://127.0.0.1:{PORT}/json/list")):
                if t.get("type")=="page":w=t["webSocketDebuggerUrl"];break
            if w:break
        except Exception:pass
        time.sleep(0.25)
    s=wc(w);c=1
    cl(s,c,"Page.enable");c+=1;cl(s,c,"Network.enable");c+=1
    n,v=ck.split("=",1);cl(s,c,"Network.setCookie",{"name":n,"value":v,"url":URL});c+=1
    cl(s,c,"Page.navigate",{"url":URL});c+=1;time.sleep(4)
    for _ in range(30):
        if ev(s,c,"!!document.querySelector('.stagger-cards')"):break
        c+=1;time.sleep(0.5)
    R="""(()=>{const wrap=document.querySelector('div:has(> section.group)');
      const sec=wrap?wrap.querySelector('section.group'):null;
      const g=document.querySelector('[class*="grid-cols-[repeat(auto-fill,minmax(72px,1fr))]"]');
      const a=g?g.querySelector('a.group'):null;
      const ic=a?a.querySelector('.widget-card'):null;
      const wcs=wrap?getComputedStyle(wrap):null, scs=sec?getComputedStyle(sec):null, gcs=g?getComputedStyle(g):null, acs=a?getComputedStyle(a):null;
      return JSON.stringify({win:innerWidth,attr:document.documentElement.dataset.cardLayout,
        wrapDisp:wcs?wcs.display:'NA',wrapCols:wcs?wcs.gridTemplateColumns.split(' ').length:'NA',wrapSpec:wcs?wcs.gridTemplateColumns.slice(0,90):'NA',
        secBorder:scs?scs.borderTopColor.slice(0,30)+' '+scs.borderTopWidth:'NA',secRadius:scs?scs.borderRadius:'NA',
        gridCols:gcs?gcs.gridTemplateColumns.split(' ').length:'NA',gridSpec:gcs?gcs.gridTemplateColumns.slice(0,60):'NA',
        linkDir:acs?acs.flexDirection:'NA',linkW:acs?Math.round(a.getBoundingClientRect().width):'NA',linkH:acs?Math.round(a.getBoundingClientRect().height):'NA',
        iconW:ic?Math.round(ic.getBoundingClientRect().width):'NA',
        inline:!!document.getElementById('navdeck-inline-layout'),inlineRules:document.getElementById('navdeck-inline-layout')?.sheet.cssRules.length||0,
        sections:document.querySelectorAll('section.group').length},null,1);})()"""
    print("=== 首次打开（默认竖排）===");print(ev(s,c,R));c+=1
    print("=== 窗口宽度 -> 分类列数 ===")
    for W in [1920,1440,1280,1024,800,640,420]:
        cl(s,c,"Emulation.setDeviceMetricsOverride",{"width":W,"height":1000,"deviceScaleFactor":1,"mobile":False});c+=1
        time.sleep(0.45)
        print(W, ev(s,c,"(()=>{const w=document.querySelector('div:has(> section.group)');return JSON.stringify({cols:getComputedStyle(w).gridTemplateColumns.split(' ').length,spec:getComputedStyle(w).gridTemplateColumns.slice(0,80)});})()"));c+=1
    cl(s,c,"Emulation.clearDeviceMetricsOverride");c+=1;time.sleep(0.4)
    print("=== 刷新保持 ===")
    cl(s,c,"Page.reload",{"ignoreCache":True});c+=1;time.sleep(4)
    print(ev(s,c,R));c+=1
    r=cl(s,c,"Page.captureScreenshot",{"format":"png","captureBeyondViewport":False});c+=1
    open("card_vertical_result.png","wb").write(base64.b64decode(r["result"]["data"]))
    print("saved card_vertical_result.png")
    print("=== 切回横排 ===")
    ev(s,c,"(()=>{const b=[...document.querySelectorAll('button')].find(x=>(x.getAttribute('aria-label')||'').includes('切换'));if(b)b.click();return b?b.getAttribute('aria-label'):'NONE';})()");c+=1
    time.sleep(1.2)
    print(ev(s,c,"(()=>{const w=document.querySelector('div:has(> section.group)');return JSON.stringify({attr:document.documentElement.dataset.cardLayout,wrapDisp:getComputedStyle(w).display});})()"));c+=1
    s.close()
finally:
    pr.terminate()
    try:pr.wait(timeout=5)
    except:pr.kill()
