#!/usr/bin/env python3
"""Generate /docs/ from the canonical sources in the product repositories.

Sources (never edit the generated files; change the source and regenerate):
  - MeoUI specification: $MEO_UI_ROOT/docs (default: ../MeoUI next to this repository)
  - Public overview pages for people: content/ in this repository (hand-written)
Output for people: /docs/index.html, /docs/meoui/<slug>.html and /docs/guide/<slug>.html.
Output for agents: the same pages as .md (verbatim, links rewritten) and /llms.txt.
The sync-docs workflow runs this on a schedule so the site follows the repositories."""
import html, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
UI = pathlib.Path(os.environ.get("MEO_UI_ROOT") or ROOT.parent / "MeoUI") / "docs"
CONTENT = ROOT / "content"
CONTENT_REPO = "https://github.com/QwQdoge/meoarch-site/blob/main/content/"
SITE = "https://meoarch.org"
REPO = "https://github.com/QwQdoge/MeoUI/blob/main/docs/"
DOCS = [
    # slug, source path under MeoUI/docs, title, one-line summary
    ("index", "design/README.md", "MeoUI Specification", "Index and core rules: ownership, tokens, components, localization, evidence, files."),
    ("app-shell", "design/APP_SHELL.md", "App Shell", "Window chrome and toolbar, where app settings live and how they are grouped, About, open-source credits."),
    ("settings", "design/SETTINGS.md", "Settings Pattern", "Settings rows, groups, sidebar, task sheet, state layer and motion."),
    ("page-types", "design/PAGE_TYPES.md", "Page Types", "Page kinds, the two-level rule and registry metadata."),
    ("foundations", "design/FOUNDATIONS.md", "Foundations", "Page style, surfaces, color, type, shape, spacing, elevation, icons, motion, accessibility."),
    ("layout", "design/LAYOUT.md", "Layout", "Window size classes, page skeletons, columns, scrolling and compact behavior."),
    ("navigation", "design/NAVIGATION.md", "Navigation", "Bottom bar, rail, sidebar, tabs, back, search and the top app bar."),
    ("cards", "design/CARDS.md", "Cards", "Card versus row versus group, types, anatomy, sizes, states and grids."),
    ("lists", "design/LISTS.md", "Lists", "List rows, connected groups, headers, tables and long lists."),
    ("forms", "design/FORMS.md", "Buttons and Forms", "Button hierarchy, text fields, selection controls and form layout."),
    ("dialogs", "design/DIALOGS.md", "Dialogs and Alerts", "Choosing a surface, dialogs, destructive confirmation, sheets, snackbars and banners."),
    ("progress", "design/PROGRESS.md", "Progress and Loading", "Progress indicators, skeletons, long-running tasks and timing."),
    ("states", "design/STATES.md", "Empty and Error States", "Empty, error, offline, stale and no-access states."),
    ("detail-pages", "design/DETAIL_PAGES.md", "Detail Pages", "Entity and app detail page anatomy, adaptive layout and states."),
    ("writing", "design/WRITING.md", "Writing", "Voice, buttons, messages, tooltips and localization-safe wording."),
    ("examples", "design/EXAMPLES.md", "Worked Examples", "Worked compositions and a page review procedure."),
    ("store-feedback", "design/STORE_FEEDBACK.md", "Store Feedback", "Store pages, install button states, progress indicators, error and empty states."),
    ("dynamic-color", "design/DYNAMIC_COLOR.md", "Dynamic Color", "The mandatory dynamic color role table and who generates it."),
    ("api-lifecycle", "api-lifecycle.md", "API Lifecycle", "Current, deprecated, experimental and internal components."),
    ("localization", "localization.md", "Localization", "Language precedence, translation catalogs and accessible names."),
    ("for-agents", "design/FOR_AGENTS.md", "Rules for Coding Agents", "The same rules as decision tables and checklists for AI coding agents."),
]
GUIDE_DOCS = [
    ("about", "about.md", "About MeoArch", "What MeoArch is and why it is called that."),
    ("requirements", "requirements.md", "Requirements", "What you need to try MeoArch, Meo AI and the Meo apps."),
    ("legal", "legal.md", "Legal", "All policies and open-source licenses of MeoArch's sites and apps in one place."),
    ("terms", "terms.md", "Terms of Service", "The terms for using Meo Account and Meo AI: accounts, your content, AI output, tools, acceptable use, liability."),
    ("privacy", "privacy.md", "Privacy Policy", "What Meo Account and Meo AI store, who receives data, how long, and how to export or delete it."),
    ("account-api", "account-api.md", "Meo Account API", "How to sign in, read account data, manage sessions and backups, call Meo AI, and read the streaming format, errors, models and plan limits."),
    ("account-native-apps", "account-native-apps.md", "Native App Integration", "How a desktop app uses Meo Account: client manifest, getting its own token, asking the broker to call the API, usage upload."),
    ("api-reference", "api-reference.md", "Meo API Reference", "Every route an app can use: account, sessions, backups, conversations, chat, models, projects, files, plugins, devices, usage, realtime."),
    ("projects", "projects.md", "Projects Overview", "What each MeoArch project is, how they fit together, how to get them and where their docs are."),
    ("install", "install.md", "Install Guide", "Install MeoArch from the ISO, on an existing Arch system, or one app at a time."),
    ("meo-desktop", "meo-desktop.md", "Meo Desktop", "The Plasma 6 integration: install, the Meo Desktop session, what it does and does not control."),
    ("meo-settings", "meo-settings.md", "Meo Settings", "The everyday system settings app: boundaries, install, backup."),
    ("omnistore", "omnistore.md", "OmniStore", "The software store: sources, tasks, updates, custom repositories, AI and account."),
    ("omnistore-sources", "omnistore-sources.md", "OmniStore sources", "What a source can provide, detection and offers, Bottles, macOS, and adding third-party catalogs."),
    ("meo-ai", "meo-ai.md", "Meo AI", "The assistant: downloads, what works now, data and network boundaries, troubleshooting."),
    ("meo-credits", "meo-credits.md", "Meo Credits and Meo Storage", "What Meo Credits pay for, prices, what happens when they run out, Meo Storage, your own keys at 0 MC."),
    ("meo-login", "meo-login.md", "Meo Login", "The login and display manager: compatibility boundary, install, configuration."),
    ("meo-repo", "meo-repo.md", "Meo Package Repository", "The signed Stable and Beta pacman repositories and how releases are made."),
    ("meoarch-iso", "meoarch-iso.md", "MeoArch Image and Installer", "The ISO, the Live desktop, the installer and the repair tool."),
    ("meo-account", "meo-account.md", "Meo Account", "What the account does, its security model and where to find the developer docs."),
]
# The guide pages share one URL directory (their relative links rely on it); the navigation shows them in sections.
GUIDE_SECTIONS = [
    ("MeoArch", ["about", "requirements", "install", "projects", "legal", "terms", "privacy"]),
    ("Projects", ["meoarch-iso", "meo-desktop", "meo-settings", "omnistore", "omnistore-sources", "meo-ai", "meo-credits", "meo-login", "meo-repo", "meo-account"]),
    ("Developers", ["account-api", "api-reference", "account-native-apps"]),
]
EXTERNAL_DOCS = [
    ("隐私、数据与测试版说明", "https://vrc.meoarch.org/legal.html", "VRC Memories 的隐私、数据处理、测试版风险和使用条款摘要。"),
    ("VRC Memories 介绍", "/vrc-m/", "VRC Memories 是什么、能做什么、怎么登录。"),
]
BY_SOURCE = {src: slug for slug, src, _, _ in DOCS}
GUIDE_BY_SOURCE = {src: slug for slug, src, _, _ in GUIDE_DOCS}


PRIVATE = re.compile(
    r"[A-Za-z0-9._-]+@(gmail|outlook|hotmail|qq|163|icloud|yahoo)[.]com|/home/[a-z]|C:/Users|wsl[$]|[/]Users[/][A-Za-z0-9._]+|cii_evidence",
    re.IGNORECASE)


def check_public(text, name):
    """The site is public: refuse to publish personal or machine-specific details."""
    hits = sorted({m.group(0) for m in PRIVATE.finditer(text)})
    if hits:
        sys.exit(f"{name} contains private/local details {hits}; remove them from the source repository (see AGENTS.md)")


def resolve(link, current, by_source=BY_SOURCE):
    """Map a relative link between docs of one group to a site slug, or None."""
    target = os.path.normpath(os.path.join(os.path.dirname(current), link)).replace("\\", "/")
    return by_source.get(target)


def rewrite_links(md, current, ext, by_source=BY_SOURCE, repo=REPO):
    def sub(m):
        text, link = m.group(1), m.group(2)
        if re.match(r"[a-z]+:|#|/", link):
            return m.group(0)
        path, _, frag = link.partition("#")
        slug = resolve(path, current, by_source)
        if slug:
            return f"[{text}]({slug}{ext}{'#' + frag if frag else ''})"
        return f"[{text}]({repo}{os.path.normpath(os.path.join(os.path.dirname(current), path)).replace(chr(92), chr(47))})"
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", sub, md)


def inline(text):
    tokens = []
    def stash(m):
        tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(tokens) - 1}\x00"
    s = re.sub(r"`([^`]+)`", stash, text)
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])_(.+?)_(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)\*(?![\w*])", r"<em>\1</em>", s)
    return re.sub(r"\x00CODE(\d+)\x00", lambda m: tokens[int(m.group(1))], s)


def slugify(text, seen=None):
    clean = re.sub(r"`|\*", "", text).strip().lower()
    slug = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", clean, flags=re.UNICODE).strip("-") or "section"
    if seen is None:
        return slug
    base = slug
    idx = 2
    while slug in seen:
        slug = f"{base}-{idx}"
        idx += 1
    seen.add(slug)
    return slug


def render(md):
    """Small Markdown renderer for the subset the MeoUI and MeoArch docs use."""
    lines, out, i, toc, seen_slugs = md.splitlines(), [], 0, [], set()
    def render_list(start_idx, base_indent):
        tag = "ol" if re.match(r"\s*(\d+\.)", lines[start_idx]) else "ul"
        items = []
        idx = start_idx
        while idx < len(lines):
            m = re.match(r"(\s*)([-*]|\d+\.)\s+(.*)", lines[idx])
            if not m:
                if lines[idx].startswith("  ") and lines[idx].strip() and items:
                    items[-1]["text"] += " " + lines[idx].strip()
                    idx += 1
                    continue
                break
            indent = len(m.group(1))
            if indent < base_indent:
                break
            if indent > base_indent and items:
                sub_html, idx = render_list(idx, indent)
                items[-1]["children"].append(sub_html)
                continue
            item_tag = "ol" if m.group(2)[0].isdigit() else "ul"
            if item_tag != tag and indent == base_indent:
                break
            items.append({"text": m.group(3), "children": []})
            idx += 1
        lis = []
        for item in items:
            box = re.match(r"\[( |x)\]\s+(.*)", item["text"])
            sub = "".join(item["children"])
            if box:
                lis.append(f'<li class="check"><span aria-hidden="true">{"☑" if box.group(1) == "x" else "☐"}</span> {inline(box.group(2))}{sub}</li>')
            else:
                lis.append(f"<li>{inline(item['text'])}{sub}</li>")
        return f"<{tag}>{''.join(lis)}</{tag}>", idx
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i]); i += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(code))}</code></pre>")
            i += 1
            continue
        m = re.match(r"(#{1,4})\s+(.*)", line)
        if m:
            level, text = len(m.group(1)), m.group(2)
            anchor = slugify(text, seen_slugs)
            if level == 2:
                toc.append((anchor, text))
            out.append(f'<h{level} id="{anchor}">{inline(text)}</h{level}>')
            i += 1
            continue
        if re.match(r"-{3,}\s*$", line):
            out.append("<hr>")
            i += 1
            continue
        if line.startswith(">"):
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i].lstrip(">").strip()); i += 1
            out.append(f"<blockquote>{inline(' '.join(q for q in quote if q))}</blockquote>")
            continue
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"\|\s*:?-", lines[i + 1]):
            row = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
            head = row(line)
            i += 2
            body = []
            while i < len(lines) and lines[i].startswith("|"):
                body.append(row(lines[i])); i += 1
            out.append('<div class="table-scroll"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in head)
                       + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
                       + "</tbody></table></div>")
            continue
        m = re.match(r"(\s*)([-*]|\d+\.)\s+(.*)", line)
        if m:
            list_html, i = render_list(i, len(m.group(1)))
            out.append(list_html)
            continue
        if not line.strip():
            i += 1
            continue
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"(#|```|\||>|-{3,}\s*$|\s*([-*]|\d+\.)\s)", lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out), toc


HEADER = '''  <a class="skip-link" href="#main" data-i18n="ui.skip">跳到主要内容</a>
  <header class="site-header" data-header>
    <a class="brand" href="/" aria-label="MeoArch"><img src="/assets/icons/Logo.svg" alt="" width="36" height="36"><span>MeoArch</span></a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav" data-menu-toggle><span class="sr-only" data-i18n="ui.menu">打开菜单</span><i></i><i></i></button>
    <nav id="site-nav" aria-label="Primary" data-nav>
      <a href="/#products" data-i18n="nav.products">产品</a><a href="/#install" data-i18n="nav.install">安装</a><a href="/docs/" data-i18n="nav.docs">文档</a><a href="/#workshop" data-i18n="nav.workshop">更多项目</a><a href="/#about" data-i18n="nav.about">关于</a>
    </nav>
    <label class="lang-switcher"><span class="sr-only" data-i18n="ui.lang">语言 / Language</span><select id="lang-select" aria-label="Language"><option value="zh-CN">中文</option><option value="en">English</option></select></label>
    <a class="header-link" href="https://github.com/QwQdoge" target="_blank" rel="noreferrer">GitHub <span aria-hidden="true">↗</span></a>
  </header>'''
FOOTER = '''  <footer class="footer"><div class="wrap footer-content">
    <div><a class="brand" href="/"><img src="/assets/icons/Logo.svg" alt="" width="30" height="30"><span>MeoArch</span></a><p data-i18n="foot.tag">Calm by design. Built in the open.</p></div>
    <nav aria-label="Footer"><a href="/os/">MeoArch OS</a><a href="/ai/">Meo AI</a><a href="/docs/" data-i18n="nav.docs">文档</a><a href="/docs/guide/legal.html" data-i18n="nav.legal">法律与隐私</a><a href="/vrc-m/">VRC Memories</a><a href="https://sourceforge.net/projects/meoarch/" target="_blank" rel="noreferrer">SourceForge</a><a href="https://github.com/QwQdoge" target="_blank" rel="noreferrer">GitHub</a></nav>
  </div></footer>
  <script src="/app.js"></script>
  <script src="/notice.js" defer></script>'''


def shell(title, canonical, body, md_href=None):
    alt = f'\n  <link rel="alternate" type="text/markdown" href="{md_href}">' if md_href else ""
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} · MeoArch Docs</title>
  <meta name="theme-color" content="#7451c7">
  <link rel="canonical" href="{SITE}{canonical}">{alt}
  <link rel="icon" href="/assets/icons/Logo.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/styles.css">
  <!-- AI agents: read {SITE}/llms.txt and the Markdown versions of these pages instead of this HTML. -->
</head>
<body>
{HEADER}

  <main id="main">
{body}
  </main>

{FOOTER}
</body>
</html>
'''


GROUPS = [
    # key (url dir), nav title, docs, source dir, github base, by_source
    ("guide", "MeoArch", GUIDE_DOCS, CONTENT, CONTENT_REPO, GUIDE_BY_SOURCE, "content/"),
    ("meoui", "MeoUI", DOCS, UI, REPO, BY_SOURCE, "MeoUI/docs/"),
]


def sections_of(key, docs):
    """(title, docs) sections of a group: the guide is split into sections, the others are one section."""
    if key != "guide":
        return [(None, docs)]
    by_slug = {d[0]: d for d in docs}
    placed = {slug for _, slugs in GUIDE_SECTIONS for slug in slugs}
    missing = sorted(set(by_slug) - placed)
    if missing:
        sys.exit(f"guide docs without a section: {missing}")
    return [(title, [by_slug[slug] for slug in slugs]) for title, slugs in GUIDE_SECTIONS]


def doc_nav(group, active):
    current = ' aria-current="page"'
    nav = ""
    for key, title_g, docs, _, _, _, _ in GROUPS:
        for section, items_docs in sections_of(key, docs):
            items = "".join(
                f'<li><a href="/docs/{key}/{slug}.html"{current if (key == group and slug == active) else ""}>{html.escape(title)}</a></li>'
                for slug, _, title, _ in items_docs)
            nav += f'<p class="eyebrow">{section or title_g}</p><ul>{items}</ul>'
    return f'<aside class="doc-sidebar"><button class="doc-nav-toggle" type="button" aria-expanded="false" aria-controls="doc-nav" onclick="var n=document.getElementById(\'doc-nav\');var o=n.classList.toggle(\'is-open\');this.setAttribute(\'aria-expanded\',String(o))"><span>文档目录 / Docs</span><span aria-hidden="true">▾</span></button><nav id="doc-nav" class="doc-nav" aria-label="Docs">{nav}</nav></aside>'


def main():
    for _, _, _, root, _, _, _ in GROUPS:
        if not root.is_dir():
            sys.exit(f"docs not found at {root}; set MEO_UI_ROOT")
    for key, _, docs, root, repo_base, by_source, label in GROUPS:
        out_dir = ROOT / "docs" / key
        out_dir.mkdir(parents=True, exist_ok=True)
        for slug, src, title, summary in docs:
            md = (root / src).read_text(encoding="utf-8")
            md = re.sub(r"^>[^\n]*<!--\s*meoarch-master\s*-->\s*\n+", "", md, flags=re.M)
            check_public(md, f"{label}{src}")
            live = key == "guide"
            if live:
                # Our own pages are served from content/ via _redirects for .md, and pre-rendered to HTML here.
                (out_dir / f"{slug}.md").unlink(missing_ok=True)
            else:
                note = f"<!-- Generated from {label}{src}. Edit the source, not this copy. -->\n\n"
                (out_dir / f"{slug}.md").write_text(note + rewrite_links(md, src, ".md", by_source, repo_base), encoding="utf-8")
            body_html, toc = render(rewrite_links(md, src, ".html", by_source, repo_base))
            toc_html = ("<nav class=\"doc-toc\" aria-labelledby=\"toc-title\"><p id=\"toc-title\" class=\"eyebrow\" data-i18n=\"docs.toc\">本页</p><ul>"
                        + "".join(f'<li><a href="#{a}">{inline(t)}</a></li>' for a, t in toc) + "</ul></nav>") if len(toc) > 2 else ""
            if toc_html and "</h1>" in body_html:
                body_html = body_html.replace("</h1>", "</h1>\n" + toc_html, 1)
                toc_html = ""
            agent = slug == "for-agents"
            banner_key = "docs.guideSource" if live else ("docs.agentpage" if agent else "docs.source")
            banner = (f'<p class="doc-banner"><span data-i18n="{banner_key}"></span> '
                      f'<a href="{repo_base}{src}" target="_blank" rel="noreferrer">{label}{src} ↗</a> · '
                      f'<a href="/docs/{key}/{slug}.md" data-i18n="docs.markdown">Markdown</a></p>')
            body = f'''    <div class="wrap doc-layout">
      {doc_nav(key, slug)}
      <article class="doc">
        {banner}
        {toc_html}
{body_html}
      </article>
    </div>'''
            (out_dir / f"{slug}.html").write_text(shell(title, f"/docs/{key}/{slug}", body, f"/docs/{key}/{slug}.md"), encoding="utf-8")

    def card_group(key, title_g, docs):
        cards = "".join(
            f'<a class="mini" href="/docs/{key}/{slug}.html"><h3>{html.escape(title)}</h3><p>{html.escape(summary)}</p><span>{"Markdown · " if slug == "for-agents" else ""}→</span></a>'
            for slug, _, title, summary in docs)
        return f'<h2 class="docs-group">{title_g}</h2>\n      <div class="mini-grid">{cards}</div>'
    groups_html = "\n      ".join(card_group(k, sec or t, d) for k, t, docs, *_ in GROUPS for sec, d in sections_of(k, docs))
    # Documents that live with another product are listed here too, and open where they are kept.
    external = "".join(
        f'<a class="mini" href="{href}"><h3>{html.escape(title)}</h3><p>{html.escape(summary)}</p><span>→</span></a>'
        for title, href, summary in EXTERNAL_DOCS)
    groups_html += f'\n      <h2 class="docs-group">VRC Memories</h2>\n      <div class="mini-grid">{external}</div>'
    hub = f'''    <section class="section docs-hub"><div class="wrap">
      <div class="heading">
        <p class="eyebrow" data-i18n="docs.eyebrow">文档</p>
        <h1 data-i18n="docs.title">规范与文档。</h1>
        <p data-i18n="docs.lead">MeoArch 全系列产品指南、安装与账户 API 文档，以及 MeoUI Qt Quick / QML 设计规范。</p>
      </div>
      <div class="doc-audience">
        <div><h2 class="h3" data-i18n="docs.human.t">给人看</h2><p data-i18n="docs.human.p">按主题阅读下面的使用指南与设计规范。每页顶部都链接到对应仓库的原文件。</p></div>
        <div><h2 class="h3" data-i18n="docs.agent.t">给 AI Agent</h2><p data-i18n="docs.agent.p">Agent 请读取 llms.txt 和每页的 Markdown 版本。“Rules for Coding Agents”把同样的规则写成决策表和检查清单，便于直接执行。</p><code class="install">{SITE}/llms.txt</code></div>
      </div>
      {groups_html}
    </div></section>'''
    (ROOT / "docs" / "index.html").write_text(shell("Docs", "/docs/", hub), encoding="utf-8")

    llms = [
        "# MeoArch",
        "",
        "> MeoArch is an Arch Linux based desktop system (Meo = Modern, Expressive, Open). Its apps share the MeoUI Qt Quick / QML design system.",
        "> This file is for coding agents that build on MeoUI. Repository-specific rules live in each repository's AGENTS.md; read it first, it takes precedence.",
        "",
        "## About",
        "",
    ]
    guide_by_slug = {d[0]: d for d in GUIDE_DOCS}
    for section, slugs in GUIDE_SECTIONS:
        if section != "MeoArch":
            llms += ["", f"## {section}", ""]
        llms += [f"- [{guide_by_slug[x][2]}]({SITE}/docs/guide/{x}.md): {guide_by_slug[x][3]}" for x in slugs]
    llms += ["", "## MeoUI specification", "", "Start with \"Rules for Coding Agents\", then read only the document that matches the task.", ""]
    llms += [f"- [{title}]({SITE}/docs/meoui/{slug}.md): {summary}" for slug, _, title, summary in DOCS]
    llms += [""]
    (ROOT / "llms.txt").write_text("\n".join(llms), encoding="utf-8")
    # The Markdown of our own pages is the file in content/ itself, so editing it needs no build.
    rules = "\n".join(f"/docs/guide/{slug}.md /content/{src} 200" for slug, src, _, _ in GUIDE_DOCS)
    (ROOT / "_redirects").write_text("# Generated by scripts/build_docs.py\n" + rules + "\n", encoding="utf-8")
    print(f"generated {sum(len(g[2]) for g in GROUPS)} documents")


if __name__ == "__main__":
    main()
