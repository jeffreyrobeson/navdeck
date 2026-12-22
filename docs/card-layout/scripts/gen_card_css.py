import base64
ROOT = r"C:/Users/dwjiangjian/WorkBuddy/2026-12-21-14-19-58"
SEL = 'html[data-card-layout=vertical]:root'
G = '[class*="grid-cols-[repeat(auto-fill,minmax(72px,1fr))]"]'
css = f'''
/* === Dashy 风格：分类卡片 + 卡片内竖排单列 === */
{SEL} div:has(> section.group){{display:grid!important;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr))!important;gap:14px!important;align-items:start!important;width:100%!important}}
{SEL} section.group{{background:rgba(10,16,30,.55)!important;border:1px solid rgba(45,212,191,.45)!important;border-radius:10px!important;padding:10px 12px 12px!important;margin:0!important;box-shadow:0 4px 18px rgba(0,0,0,.18)!important;min-width:0!important}}
{SEL} section.group h2{{font-size:1rem!important;line-height:1.4rem!important;margin:0!important}}
{SEL} section.group > div:first-child{{margin-bottom:8px!important}}
{SEL} {G}{{display:grid!important;grid-template-columns:minmax(0,1fr)!important;gap:5px!important;max-width:none!important;width:100%!important;flex-wrap:nowrap!important;justify-content:start!important;min-height:0!important}}
{SEL} {G} > div{{width:100%!important;margin-left:0!important;margin-right:0!important}}
{SEL} {G} a.group{{flex-direction:row!important;align-items:center!important;justify-content:flex-start!important;gap:10px!important;width:100%!important;min-width:0!important;padding:5px 10px!important;min-height:36px!important;border-radius:6px!important;background:rgba(255,255,255,.05)!important;border:1px solid rgba(255,255,255,.07)!important;box-shadow:none!important}}
{SEL} {G} a.group:hover{{background:rgba(45,212,191,.14)!important;border-color:rgba(45,212,191,.4)!important}}
{SEL} {G} .widget-card{{width:28px!important;height:28px!important;min-width:28px!important;aspect-ratio:auto!important;background:transparent!important;box-shadow:none!important;border:0!important;translate:none!important;overflow:visible!important}}
{SEL} {G} .widget-card > div{{padding:0!important}}
{SEL} {G} .widget-card span{{width:24px!important;height:24px!important;min-width:24px!important;max-width:24px!important;max-height:24px!important;font-size:11px!important;border-radius:5px!important}}
{SEL} {G} .widget-card img{{width:24px!important;height:24px!important;object-fit:contain!important}}
{SEL} {G} a.group > span[title]{{width:auto!important;flex:1 1 auto!important;min-width:0!important;text-align:left!important;font-size:.8125rem!important;line-height:1.3!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important}}
/* 切换按钮显眼 */
html button[aria-label="切换竖排"],html button[aria-label="切换横排"]{{width:auto!important;min-width:74px!important;padding:0 10px!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;gap:6px!important;border-radius:9999px!important;background:#6366f12e!important;border:1px solid #818cf88c!important}}
html button[aria-label="切换竖排"]::after{{content:"竖排";font-size:12px!important;font-weight:600!important;white-space:nowrap!important;line-height:1!important}}
html button[aria-label="切换横排"]::after{{content:"横排";font-size:12px!important;font-weight:600!important;white-space:nowrap!important;line-height:1!important}}
'''
b64 = base64.b64encode(css.encode('utf-8')).decode()
script = ("(function(){try{var v=localStorage.getItem('navdeck-card-layout');"
          "if(v!=='vertical'&&v!=='horizontal'){v='vertical';localStorage.setItem('navdeck-card-layout',v);}"
          "document.documentElement.dataset.cardLayout=v;"
          "var d=document.getElementById('navdeck-inline-layout');"
          "if(!d){d=document.createElement('style');d.id='navdeck-inline-layout';"
          f"d.textContent=atob('{b64}');document.head.appendChild(d);}}"
          "catch(e){document.documentElement.dataset.cardLayout='vertical';}})();")
open(ROOT + r"\card_css.txt", "w", encoding="utf-8").write(css)
open(ROOT + r"\inline_init_script.txt", "w", encoding="utf-8").write(script)
open(ROOT + r"\inline_css.txt", "w", encoding="utf-8").write(css)
# CSS 文件：原来是 v4 = 旧竖排 CSS + 按钮；现在整体换成新的完整 CSS
for f in ["2lxvvkyraso75-v4.css", "2lxvvkyraso75-v3.css", "2lxvvkyraso75-v2.css", "2lxvvkyraso75.css"]:
    # v4 保留原有基础 CSS 再加新规则更安全；这里仅覆盖独立副本
    pass
print("css len", len(css), "b64", len(b64), "script", len(script))
print(css[:500])
