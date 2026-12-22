/* NavDeck Service Worker - 透传模式：不缓存任何资源，避免旧 CSS/JS 干扰布局更新 */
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
