import os, time, paramiko
ROOT = r"C:/Users/dwjiangjian/WorkBuddy/2026-12-21-14-19-58"
PASS = os.environ.get("NAVDECK_NAS_SUDO_PASSWORD", "")
CHUNKS = os.path.join(ROOT, "navdeck-src", ".next", "static", "chunks")
CSSFILES = ["2lxvvkyraso75-v4.css", "2lxvvkyraso75-v3.css", "2lxvvkyraso75-v2.css", "2lxvvkyraso75.css"]
PULL = [
    ("/app/.next/server/chunks/ssr/[root-of-the-server]__0tnvi6q._.js", "ssr_root.js"),
    ("/app/.next/server/chunks/ssr/_0ea6hpd._.js", "ssr_0.js"),
    ("/app/.next/server/chunks/ssr/_1r6n1jb._.js", "ssr_1.js"),
    ("/app/.next/static/chunks/2z_6d4p12dwu0.js", "cli.js"),
    ("/app/.next/server/app/_not-found.html", "nf.html"),
    ("/app/.next/server/app/_not-found.rsc", "nf.rsc"),
    ("/app/.next/server/app/_not-found.segments/_full.segment.rsc", "seg_full.rsc"),
    ("/app/.next/server/app/_not-found.segments/_not-found/__PAGE__.segment.rsc", "seg_page.rsc"),
    ("/app/.next/server/app/_not-found.segments/_tree.segment.rsc", "seg_tree.rsc"),
    ("/app/.next/server/pages/404.html", "404.html"),
]
SW = """/* NavDeck Service Worker - 透传模式：不缓存任何资源，避免旧 CSS/JS 干扰布局更新 */
const CACHE = 'navdeck-v3';
async function clearAll() {
  const names = await caches.keys();
  await Promise.all(names.map((n) => caches.delete(n)));
}
self.addEventListener('install', (event) => {
  event.waitUntil((async () => { await clearAll(); await self.skipWaiting(); })());
});
self.addEventListener('activate', (event) => {
  event.waitUntil((async () => { await clearAll(); await self.clients.claim(); })());
});
/* 不注册 fetch 拦截：所有请求直接走网络 */
"""
sw_local = os.path.join(ROOT, "sw_noop.js")
open(sw_local, "w", encoding="utf-8").write(SW)

c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(os.environ.get("NAVDECK_NAS_HOST", "192.168.50.115"), username="fnhass",
          pkey=paramiko.Ed25519Key.from_private_key_file(os.path.expanduser("~/.ssh/id_ed25519_nas")), timeout=20)
def run(cmd, timeout=600):
    full = "echo '%s' | sudo -S bash -c '%s'" % (PASS, cmd.replace("'", "'\\''"))
    i, o, e = c.exec_command(full, timeout=timeout)
    out = o.read().decode("utf-8","replace").strip(); err = e.read().decode("utf-8","replace").strip()
    if out: print(out)
    if err and "password for" not in err: print("ERR:", err)
    return out
print("=== 上传 ===")
sftp = c.open_sftp()
for remote, name in PULL:
    sftp.put(os.path.join(ROOT, "patch_files", name), "/tmp/nd-" + name)
for f in CSSFILES:
    sftp.put(os.path.join(CHUNKS, f), "/tmp/nd-" + f)
sftp.put(sw_local, "/tmp/nd-sw.js")
sftp.close()
print("=== 写回容器 ===")
for remote, name in PULL:
    run("docker cp /tmp/nd-%s navdeck:%s" % (name, remote))
for f in CSSFILES:
    run("docker cp /tmp/nd-%s navdeck:/app/.next/static/chunks/%s" % (f, f))
run("docker cp /tmp/nd-sw.js navdeck:/app/public/sw.js")
print("=== 校验 ===")
run("docker exec navdeck sh -c 'grep -c navdeck-inline-layout /app/.next/server/chunks/ssr/*0tnvi6q._.js; grep -c \"dashy\\|section.group\" /app/.next/static/chunks/2lxvvkyraso75-v4.css | head -1'")
run("docker exec navdeck sh -c 'head -3 /app/public/sw.js'")
print("=== 重启 ===")
run("docker restart navdeck")
time.sleep(15)
run("docker ps --filter name=navdeck --format '{{.Names}} {{.Status}} {{.Image}}'")
run("curl -s --noproxy '*' -o /dev/null -w 'health=%{http_code}\\n' --max-time 10 http://127.0.0.1:23000/api/health")
c.close()
