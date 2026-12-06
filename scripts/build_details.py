#!/usr/bin/env python3
"""Generate the detail page of every project that has no intro page of its own: /<slug>/index.html.

Text comes from the i18n keys already used by the product cards (app.js), so cards and detail pages never disagree.
Projects with their own intro page are routed instead: /os and /ai (Worker workers/paths) and /vrc-m (Worker vrc-m-intro)."""
import html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
GH = "https://github.com/QwQdoge/"
PROJECTS = [
    # slug, name, badge key, badge fallback, description key, desc fallback, image (src, w, h) or None, install command or None, github repo, back_href, docs_href
    ("omnistore", "OmniStore", "badge.preview", "开发预览", "p.store", "应用商店：发现软件来源，管理软件的安装与更新；原生 Qt/QML + MeoUI 客户端，Python 后端。", ("assets/img/omnistore.webp", 1280, 862), "yay -Syu omnistore-bin", "OmniStore", "/#products", "/docs/guide/omnistore.html"),
    ("meo-settings", "Meo Settings", "badge.beta", "Beta", "p.settings", "日常系统设置：基于 MeoUI，使用 KDE 和 Linux 已验证的系统组件，不取代 NetworkManager、BlueZ、PipeWire 等。", ("assets/img/settings.webp", 1280, 820), "yay -Syu meo-settings", "MeoSettings", "/#products", "/docs/guide/meo-settings.html"),
    ("meoui", "MeoUI", "badge.beta", "Beta", "p.ui", "MeoArch 共用的 Qt Quick / QML Material Design 3 设计系统：主题、组件和模式，让各个应用保持一致。MIT 许可。", ("assets/img/meoui.webp", 1280, 800), "yay -Syu meoui-qml", "MeoUI", "/#products", "/docs/meoui/index.html"),
    ("meo-login", "Meo Login", "badge.beta", "Beta", "p.login", "MeoArch 的登录与显示管理器：在 KDE Plasma Login Manager 6.8 之上只改外观，认证和会话逻辑保持上游。", None, "yay -Syu meo-plasma-login-manager", "meo-login-manager", "/#products", "/docs/guide/meo-login.html"),
    ("meokde", "MeoKDE", "badge.stable", "Stable 通道", "p.kde", "MeoArch 的 KDE Plasma 6 原生集成：Shell、Plasmoid、主题、默认配置和 KDE/Qt 桥接，打包为 meo-desktop。", ("assets/img/os-lock.webp", 1280, 720), "yay -Syu meo-desktop", "meo-kde", "/#products", "/docs/guide/meo-desktop.html"),
    ("meo-repo", "Meo Repo", "badge.stable", "Stable 通道", "p.repo", "已签名的 pacman 软件源和发布流程：配方、发布清单、校验工具，分 Stable 和 Beta 两个通道。", None, None, "meo-repo", "/#products", "/docs/guide/meo-repo.html"),
    ("kde-widgets", "KDE Plasma 6 Widgets", None, "", "ws.widgets", "一组自制的 KDE Plasma 6 小部件：时钟、系统监视器、媒体工具等。GPL-3.0。", None, None, "kde-plasma6-widgets", "/#workshop", None),
]

def page(slug, name, badge, badge_zh, desc, desc_zh, image, install, repo, back_href, docs_href):
    esc = html.escape
    img = (f'<figure class="detail-shot"><img src="/{image[0]}" alt="{esc(name)}" width="{image[1]}" height="{image[2]}"></figure>'
           if image else '<div class="detail-art" aria-hidden="true"><img src="/assets/icons/Logo.svg" alt="" width="96" height="96"></div>')
    code = (f'<code class="install">{esc(install)}</code>' if install else "")
    badge_html = f'<span class="badge" data-i18n="{badge}">{esc(badge_zh)}</span>' if badge else ""
    docs_btn = f'<a class="button secondary" href="{docs_href}" data-i18n="d.docs">查看文档</a>' if docs_href else ""
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(name)} · MeoArch</title>
  <meta name="theme-color" content="#7451c7">
  <link rel="canonical" href="https://meoarch.org/{slug}/">
  <link rel="icon" href="/assets/icons/Logo.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/styles.css">
</head>
<body>
  <a class="skip-link" href="#main" data-i18n="ui.skip">跳到主要内容</a>
  <header class="site-header" data-header>
    <a class="brand" href="/" aria-label="MeoArch"><img src="/assets/icons/Logo.svg" alt="" width="36" height="36"><span>MeoArch</span></a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav" data-menu-toggle><span class="sr-only" data-i18n="ui.menu">打开菜单</span><i></i><i></i></button>
    <nav id="site-nav" aria-label="Primary" data-nav>
      <a href="/#products" data-i18n="nav.products">产品</a><a href="/#install" data-i18n="nav.install">安装</a><a href="/docs/" data-i18n="nav.docs">文档</a><a href="/#workshop" data-i18n="nav.workshop">更多项目</a><a href="/#about" data-i18n="nav.about">关于</a>
    </nav>
    <label class="lang-switcher"><span class="sr-only" data-i18n="ui.lang">语言 / Language</span><select id="lang-select" aria-label="Language"><option value="zh-CN">中文</option><option value="en">English</option></select></label>
    <a class="header-link" href="https://github.com/QwQdoge" target="_blank" rel="noreferrer">GitHub <span aria-hidden="true">↗</span></a>
  </header>

  <main id="main">
    <section class="section detail"><div class="wrap detail-grid">
      <div class="detail-copy">
        <p class="eyebrow"><a href="{back_href}" data-i18n="d.back">← 返回项目列表</a></p>
        {badge_html}
        <h1>{esc(name)}</h1>
        <p class="lead" data-i18n="{desc}">{esc(desc_zh)}</p>
        <div class="actions">
          <a class="button primary" href="{GH}{repo}" target="_blank" rel="noreferrer" data-i18n="l.open">直接进入 ↗</a>
          {docs_btn}
        </div>
        {code}
      </div>
      {img}
    </div></section>
  </main>

  <footer class="footer"><div class="wrap footer-content">
    <div><a class="brand" href="/"><img src="/assets/icons/Logo.svg" alt="" width="30" height="30"><span>MeoArch</span></a><p data-i18n="foot.tag">Calm by design. Built in the open.</p></div>
    <nav aria-label="Footer"><a href="/os/">MeoArch OS</a><a href="/ai/">Meo AI</a><a href="/docs/" data-i18n="nav.docs">文档</a><a href="/docs/guide/legal.html" data-i18n="nav.legal">法律与隐私</a><a href="/vrc-m/">VRC Memories</a><a href="https://sourceforge.net/projects/meoarch/" target="_blank" rel="noreferrer">SourceForge</a><a href="https://github.com/QwQdoge" target="_blank" rel="noreferrer">GitHub</a></nav>
  </div></footer>
  <script src="/app.js"></script>
  <script src="/notice.js" defer></script>
</body>
</html>
'''

for p in PROJECTS:
    d = ROOT / p[0]
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page(*p), encoding="utf-8")
    print("wrote", p[0] + "/index.html")
