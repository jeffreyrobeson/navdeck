# NavDeck 卡片布局自定义：Dashy 风格「分类卡片式竖排」

本文档记录对 NavDeck v0.12.1 的一次完整定制：**在首页增加横排 / 竖排切换按钮，竖排采用 Dashy 风格**——每个分类是一张带边框的卡片，卡片内项目竖排成单列长条（图标在左、文字在右），分类卡片随窗口宽度自适应分列。同时给出源码改动、编译产物补丁方法与完整部署过程。

配套资源在 [`docs/card-layout/`](./card-layout/) 目录：改动后的源码、最终 CSS、首帧脚本、Service Worker、部署脚本与效果截图。

---

## 1. 背景与目标

NavDeck 原生首页为每个分类内铺开 72px 的小方块卡片（图标在上、文字在下），在分类多、卡片多时偏松散。参考 [Lissy93/dashy](https://github.com/Lissy93/dashy) 的「分类卡片 + 卡片内竖排列表」观感后，目标定为：

- 每个分类（`section`）成为一张独立卡片：深色底、青绿色描边、圆角；
- 分类内项目改为**单列竖排**的横向长条，图标左、文字右、超长省略；
- 分类卡片本身**随窗口宽度自适应分列**（宽屏 4 列、窄屏 1 列）；
- 右上角工具栏提供切换按钮，可随时回到原生横排；
- 偏好记在 `localStorage`，刷新不跳动、容器重建不丢失。

### 与 Dashy 实现机制的差别

Dashy 的 `Section.vue` 用 `ResizeObserver` 读 `clientWidth`，`Item.vue` 的 `makeColumnCount()` 按 `380/520/730/1000/1300` 阈值分档返回 1~5 列并写成 `span-N` class；`gridStyle` 仅在显式 `itemCountX` 时输出 `grid-template-columns: repeat(N, minmax(0,1fr))`。即 **JS 实测容器宽度 + 阈值分档**。

本项目改用纯 CSS `repeat(auto-fill, minmax(min(300px,100%), 1fr))`，**连续计算列数、无档位跳变、不需要 ResizeObserver**，布局目标一致但实现更轻。

---

## 2. 最终效果

![效果截图](./card-layout/screenshot.png)

实测列数（Chromium CDP，`Emulation.setDeviceMetricsOverride`）：

| 窗口宽度 | 1920 | 1440 | 1280 | 1024 | 800 | 640 | 420 |
|---|---|---|---|---|---|---|---|
| 分类卡片列数 | 4 | 4 | 3 | 3 | 2 | 1 | 1 |

分类内项目网格**始终单列**；卡片长条约 36px 高、图标 28px、文字省略号；刷新后仍竖排，点按钮可切回横排。

---

## 3. 环境与版本

| 项 | 值 |
|---|---|
| 上游 | `wavesbig/navdeck` v0.12.1，`ghcr.io/wavesbig/navdeck:latest` |
| 框架 | Next.js 16（standalone 输出）、React 19、Tailwind v4、Prisma 7 |
| 部署 | 飞牛 NAS / Docker Compose，宿主端口 `23000:3000` |
| 镜像 | 本地固化 `navdeck-layout:0.12.6`（`docker commit`） |
| 认证 | NextAuth，`AUTH_SECRET` / `AUTH_USERNAME` / `AUTH_PASSWORD` |
| 数据库 | `DATABASE_URL=file:./data/navdeck.db`，挂载 `./data` |

`compose.yaml` 关键片段（仅 image 行被改）：

```yaml
services:
  navdeck:
    image: navdeck-layout:0.12.6     # 原为 ghcr.nju.edu.cn/wavesbig/navdeck:latest
    container_name: navdeck
    restart: unless-stopped
    ports: ["23000:3000"]
    volumes:
      - ./data:/app/data
      - ./data/uploads:/app/uploads
      - /var/run/docker.sock:/var/run/docker.sock
```

---

## 4. 源码改动清单

共 5 个文件，完整副本在 [`card-layout/src/`](./card-layout/src/)。

### 4.1 新增 `src/lib/card-layout.ts`

定义偏好 key 与首帧脚本常量：

```ts
export type CardLayout = 'horizontal' | 'vertical';
export const CARD_LAYOUT_KEY = 'navdeck-card-layout';

// CARD_LAYOUT_SCRIPT_CODE：见 card-layout/init-script.js（含 base64 CSS）
```

首帧脚本逻辑（**默认竖排**）：

```js
(function(){
  try{
    var v = localStorage.getItem('navdeck-card-layout');
    if (v !== 'vertical' && v !== 'horizontal') {
      v = 'vertical';
      localStorage.setItem('navdeck-card-layout', v);   // 写回，保证 hook 初值与 DOM 一致
    }
    document.documentElement.dataset.cardLayout = v;
    var d = document.getElementById('navdeck-inline-layout');
    if (!d) {
      d = document.createElement('style');
      d.id = 'navdeck-inline-layout';
      d.textContent = atob('<base64 编码的完整 CSS>');
      document.head.appendChild(d);
    }
  } catch(e) {
    document.documentElement.dataset.cardLayout = 'vertical';
  }
})();
```

> 关键点：把布局 CSS 用 base64 编码后由首帧脚本注入 `<style>`，而不是只放在 `/_next/static/` 的 CSS 文件里。原因见第 6 节。

### 4.2 新增 `src/hooks/useCardLayout.ts`

`useState` 初值与首帧脚本一致设为 `'vertical'`；`useEffect` 读取 `localStorage`；`toggle()` 写入偏好并同步 `document.documentElement.dataset.cardLayout`。

```ts
const [layout, setLayout] = useState<CardLayout>('vertical');
useEffect(() => {
  try { setLayout(localStorage.getItem(CARD_LAYOUT_KEY) === 'horizontal' ? 'horizontal' : 'vertical'); } catch {}
}, []);
```

### 4.3 `src/app/layout.tsx`

在 `<head>` 里注入 inline script（`id="card-layout-init"`），与主题初始化脚本同样的思路，**hydration 前执行**，避免竖排偏好下先渲染横排再跳动：

```tsx
import { CARD_LAYOUT_SCRIPT_CODE } from '@/lib/card-layout';
// ...
<script id="card-layout-init" dangerouslySetInnerHTML={{ __html: CARD_LAYOUT_SCRIPT_CODE }} />
```

### 4.4 `src/components/layout/FloatingToolbar.tsx`

`viewActions` 新增一项，接入 `useCardLayout()`：

```tsx
{
  id: 'card-layout',
  label: cardLayout === 'vertical' ? '切换横排' : '切换竖排',
  icon: cardLayout === 'vertical' ? <LayoutGrid size={16} /> : <Rows3 size={16} />,
  tooltip: cardLayout === 'vertical'
    ? '卡片布局：竖排（点击切换为横排）'
    : '卡片布局：横排（点击切换为 Dashy 风格自适应竖排）',
  'aria-pressed': cardLayout === 'vertical',
  onClick: toggleCardLayout,
}
```

按钮的 `aria-label` 同时被 CSS 用来显示可见文字（见 4.5）。

### 4.5 `src/app/globals.css`

追加「卡片布局」段，完整可读版本见 `src/globals.css` 末尾，压缩版见 [`card-layout.css`](./card-layout/card-layout.css)。核心规则：

```css
/* 分类容器：多列自适应 */
html[data-card-layout="vertical"] div:has(> section.group) {
  display: grid !important;
  grid-template-columns: repeat(auto-fill, minmax(min(300px, 100%), 1fr)) !important;
  gap: 14px !important;
  align-items: start !important;
}

/* 分类卡片 */
html[data-card-layout="vertical"] section.group {
  background: rgba(10, 16, 30, .82) !important;
  border: 1px solid rgba(45, 212, 191, .45) !important;
  border-radius: 10px !important;
  padding: 10px 12px 12px !important;
}

/* 分类内项目网格：单列 */
html[data-card-layout="vertical"] [class*="grid-cols-[repeat(auto-fill,minmax(72px,1fr))]"] {
  display: grid !important;
  grid-template-columns: minmax(0, 1fr) !important;
  gap: 5px !important;
}

/* 项目长条：图标左、文字右 */
html[data-card-layout="vertical"] [class*="..."] a.group {
  flex-direction: row !important;
  align-items: center !important;
  min-height: 36px !important;
  padding: 5px 10px !important;
  border-radius: 6px !important;
  background: rgba(255, 255, 255, .075) !important;
}
```

另有三类细节规则：

- `.widget-card` 缩到 28px、去背景/阴影/位移；内部 `img` 与首字母 `span` 缩到 24px；
- 首字母占位 `span` 改为青绿徽章（`rgba(45,212,191,.18)` 底 + 同色描边 + `#7ff3e1` 字），避免无 favicon 时显示成空心小框；
- `html button[aria-label="切换竖排"|"切换横排"]` 高亮为 74px 带文字按钮，`::after { content: "竖排" / "横排" }`，避免淹没在一排 32px 图标里。

### DOM 结构说明

选择器依赖的结构（Next.js 16 + Tailwind v4 编译后）：

```
div                                   ← 18 个分类的公共容器，用 div:has(> section.group) 选中（唯一）
└── section.group                     ← 单个分类（标题 h2 + 卡片网格）
    └── div[class*="grid-cols-[repeat(auto-fill,minmax(72px,1fr))]"]
        └── div.relative             ← dnd-kit 包裹层
            └── ...
                └── a.group          ← 卡片链接
                    ├── .widget-card → img / span(首字母占位)
                    └── span[title]  ← 卡片标题
```

- `div:has(> section.group)` 在现代 Chromium / Safari / Firefox 均支持，实测唯一命中；
- 用**属性选择器** `[class*="grid-cols-[...]"]` 而非具体类名，避免 Tailwind 原子类组合变动；
- `a.group` 精确匹配卡片链接，避免误伤同样带 `.group` 的 `section`；
- 用**后代选择器**而非直接子选择器，绕过 dnd-kit 的多层包裹。

---

## 5. 为什么必须内联注入 CSS

Next.js 对 `/_next/static/` 资源返回 `Cache-Control: public, max-age=31536000, immutable`。一旦浏览器缓存了某个 CSS 文件，**即使服务端文件内容变了，浏览器也不会重新请求**。此外容器自带官方 `public/sw.js`，其 `fetch` 处理里 `CACHE_FIRST_PREFIXES = ['/_next/static/']` 是**缓存优先**，会持续返回旧 chunk。

曾出现的典型症状：同一 CSS 文件里末尾追加的「按钮文字」规则生效了，但前面的竖排规则仍是缓存旧版，即「部分新、部分旧」；用户 `Ctrl+F5` 也未必能绕过 SW。

两层解决：

1. **内联注入**（主）：完整 CSS base64 编码，由 HTML 里的首帧脚本 `atob` 解码写入 `<style id="navdeck-inline-layout">`。HTML 本身是 `Cache-Control: private, no-cache, no-store, max-age=0, must-revalidate`，不受 immutable 缓存影响；选择器额外带 `:root` 提高特异性，防止旧 CSS 覆盖。
2. **SW 透传**（辅）：把 `public/sw.js` 换成 [`sw-noop.js`](./card-layout/sw-noop.js)——不注册任何 `fetch` 拦截，install/activate 时清空所有 caches 并 `clients.claim()`，让浏览器彻底走网络：

```js
const CACHE = 'navdeck-v3';
async function clearAll() {
  const names = await caches.keys();
  await Promise.all(names.map((n) => caches.delete(n)));
}
self.addEventListener('install',  e => e.waitUntil((async () => { await clearAll(); await self.skipWaiting(); })()));
self.addEventListener('activate', e => e.waitUntil((async () => { await clearAll(); await self.clients.claim(); })()));
/* 不注册 fetch 拦截 */
```

> 现象解释：改完 sw.js 后浏览器不会立刻生效——浏览器按间隔在后台检查 SW 更新，拉到新版并 install 清缓存后才切换，因此可能「过几分钟才出现，刷新一次就恢复正常」。属于一次性过渡，之后稳定。

另外保留 4 份同内容 CSS 副本（`2lxvvkyraso75.css`、`-v2`、`-v3`、`-v4`），17 处 server 产物引用指向 `v4`，任何缓存旧页面都不会拿到 404。

---

## 6. 编译产物补丁方法

本地从源码完整构建曾遇到 Google 字体下载失败、Prisma hash 不匹配等问题，因此采用**在一次性成功构建的 standalone 产物上打补丁**的方式。补丁对象共 10 个文件：

```
/app/.next/server/chunks/ssr/[root-of-the-server]__0tnvi6q._.js   ← 首帧脚本常量
/app/.next/server/chunks/ssr/_0ea6hpd._.js                        ← hook 默认值
/app/.next/server/chunks/ssr/_1r6n1jb._.js                        ← hook 默认值
/app/.next/static/chunks/2z_6d4p12dwu0.js                        ← 客户端 hook
/app/.next/server/app/_not-found.html
/app/.next/server/app/_not-found.rsc
/app/.next/server/app/_not-found.segments/_full.segment.rsc
/app/.next/server/app/_not-found.segments/_not-found/__PAGE__.segment.rsc
/app/.next/server/app/_not-found.segments/_tree.segment.rsc
/app/.next/server/pages/404.html
```

替换内容：

- 所有含旧首帧脚本的产物 → 换成新的 inline 脚本（含 base64 CSS）。RSC payload 里是转义形式，需要同时处理 `'` → `\'` 的转义版本；
- `useState("horizontal")` → `useState("vertical")`（编译后形如 `(0,F.useState)("vertical")`）；
- `localStorage.getItem(...) === 'vertical' ? 'vertical' : 'horizontal'` 的极性反转；
- `/app/.next/static/chunks/2lxvvkyraso75-v4.css` 及其 3 个兼容副本 → 基础 CSS + 新卡片规则；
- `/app/public/sw.js` → 透传版。

流程由 [`scripts/regen_card.py`](./card-layout/scripts/regen_card.py)（本地生成 + 精确替换）与 [`scripts/deploy_card.py`](./card-layout/scripts/deploy_card.py)（上传 + `docker cp` + 重启）完成。

> **生成脚本时务必做语法校验**：曾因少写一个闭合 `}`，首帧脚本报 `Unexpected token 'catch'` 而整体不执行，导致「按钮变了但布局没变」的假象。用 [`scripts/check_init_script.py`](./card-layout/scripts/check_init_script.py) 从服务端 HTML 正则提取 `<script id="card-layout-init">` 后跑 `node --check`。

---

## 7. 部署过程

前置：SSH 密钥登录 NAS（`~/.ssh/id_ed25519_nas`），`docker` 需 sudo。

```bash
# 1. 环境变量（脚本已脱敏，不硬编码凭据）
export NAVDECK_NAS_SUDO_PASSWORD='<NAS sudo 密码>'
export NAVDECK_NAS_HOST=192.168.50.115

# 2. 本地：由最终 CSS 生成 base64 首帧脚本，并替换本地产物副本
python scripts/regen_card.py
node --check check_init.js          # 必须返回 0

# 3. 上传并写回容器，重启
python scripts/deploy_card.py
#    内部动作：sftp 上传 10 个产物 + 4 个 CSS + sw-noop.js
#              docker cp 到对应路径
#              docker exec 同步 4 个 CSS 副本
#              docker restart navdeck
#              curl /api/health 期望 200

# 4. 校验服务端 HTML 中的首帧脚本
python scripts/check_init_script.py  # 期望 node --check: 0

# 5. 浏览器验证（需带登录态 cookie）
python scripts/verify_card.py 'authjs.session-token=<值>'
#    检查：attr=vertical、inline 样式 16 条规则、分类容器 display=grid、
#          分类内网格单列、a.group flex-direction=row、多窗口列数、刷新保持、可切回横排

# 6. 固化镜像并重建验证
python scripts/finalize_card.py
#    docker commit navdeck navdeck-layout:<新版本>
#    sed -i 改 compose.yaml 的 image 行
#    docker compose up -d --force-recreate
#    再查 health / CSS 规则 / inline 脚本
```

版本演进：`0.12.1`（两列竖排）→ `0.12.2`（响应式多列项目网格）→ `0.12.3`（默认竖排 + 按钮显眼）→ `0.12.4`（内联注入 + Dashy 对照）→ `0.12.5`（分类卡片式竖排）→ `0.12.6`（首字母占位徽章 + 最终固化）。

---

## 8. 升级官方镜像后如何重新应用

`compose.yaml` 指向本地 `navdeck-layout:*`，**升级官方 `latest` 会覆盖全部改动**。升级后按序重跑：

1. `python scripts/regen_card.py`（若官方产物文件名变化，先更新 `deploy_card.py` 里的 `PULL` 清单与 CSS 文件名）
2. `python scripts/deploy_card.py`
3. `python scripts/check_init_script.py`
4. `python scripts/verify_card.py '<cookie>'`
5. `python scripts/finalize_card.py`（commit 新版本并改 compose）

若官方版本已把布局逻辑重构（DOM 类名变化），需重新用 CDP 诊断 `section.group` / `[class*="grid-cols-..."]` / `a.group` 结构，再调整 `card-layout.css` 的选择器。

---

## 9. 踩坑记录

| 现象 | 根因 | 处理 |
|---|---|---|
| 覆盖 CSS 文件后不生效 | `immutable` 强缓存 + SW 缓存优先 | 内联注入 + sw.js 透传 |
| 「按钮变了但卡片没变」 | 首帧脚本少一个 `}`，`node --check` 报 `Unexpected token 'catch'` | 补齐括号，加语法校验步骤 |
| 竖排 1.3 秒后失效 | `stagger-cards` 入场动画结束后移除类名 | 改用稳定属性选择器，不依赖动画类 |
| 直接子选择器不生效 | dnd-kit 多层包裹 `div.relative` | 全部改后代选择器 |
| 竖排固定 2 列 | 早期写死 `repeat(2)` + `max-width:480px` | 改 `auto-fill`，`max-width:none` |
| 用户「看不到竖排」 | 首页默认横排 + 按钮只是 32px 图标 | 默认竖排 + 按钮带可见文字 |
| `content:/横排/` 无效 | `python -c` 生成 CSS 时 shell 吞掉引号 | 写脚本文件生成，避免 shell 引号陷阱 |
| `/tmp/ndpatch` 权限拒绝 | sudo 创建 root 所有目录，sftp 用普通用户上传 | 改上传到 `/tmp/` 根再 sudo cp |
| 旧页面 404 | 删除了旧 CSS 文件 | 保留 4 份同内容副本 |
| 无 favicon 时显示空心小框 | 图标组件降级为首字母 `span`，缩到 24px 后成空框 | 青绿徽章样式（底 + 描边 + 字色） |
| 改完几分钟才生效 | 浏览器按间隔检查 SW 更新 + `loading="lazy"` 外链图标走代理较慢 | 刷新一次即稳定 |

---

## 10. 文件清单

```
docs/card-layout-customization.md       本说明文档
docs/card-layout/
├── card-layout.css                     最终竖排规则（压缩版，供 base64 编码）
├── init-script.js                       首帧脚本（含 base64 CSS），服务端 HTML 中注入
├── sw-noop.js                          透传版 Service Worker
├── screenshot.png                      最终效果截图
├── src/                                改动后的完整源码副本
│   ├── card-layout.ts
│   ├── useCardLayout.ts
│   ├── layout.tsx
│   ├── FloatingToolbar.tsx
│   └── globals.css
└── scripts/
    ├── gen_card_css.py                  由 CSS 生成首帧脚本
    ├── regen_card.py                    重新生成并精确替换本地产物副本
    ├── deploy_card.py                   上传产物、docker cp、重启、健康检查
    ├── verify_card.py                   CDP 多窗口与交互验证
    ├── finalize_card.py                 docker commit + compose + force-recreate
    └── check_init_script.py             提取服务端 HTML 首帧脚本并 node --check
```

**安全提示**：脚本不硬编码任何凭据，通过 `NAVDECK_NAS_SUDO_PASSWORD` / `NAVDECK_NAS_HOST` 环境变量提供；`verify_card.py` 的登录 cookie 由命令行参数传入，请勿提交真实值。
