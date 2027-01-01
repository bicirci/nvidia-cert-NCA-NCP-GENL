"""Build mobile-first GitHub Pages static site into docs/ for NCA/NCP-GENL study.

Features:
- Converts tutorials/*.md and kb/GLOSSARY.md into responsive HTML pages with KaTeX math
  and dark/light mode toggle (preserving LaTeX from Markdown underscore/backslash mangling).
- Builds swipeable mobile HTML Slide Decks (docs/slides/*.html).
- Builds interactive tap-to-flip Flashcards (docs/flashcards/*.html).
- Builds mobile Home Dashboard (docs/index.html) and Lessons Hub (docs/lessons/index.html).

Run:
    uv run --with markdown python scripts/build_site.py
"""

from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

try:
    import markdown as _md_mod
except ModuleNotFoundError:
    _md_mod = None

try:
    from markdown_it import MarkdownIt as _MarkdownIt
except ModuleNotFoundError:
    _MarkdownIt = None


def _render_md(text: str) -> str:
    if _md_mod is not None:
        return _md_mod.markdown(text, extensions=["fenced_code", "tables", "toc", "sane_lists"])
    if _MarkdownIt is None:
        raise RuntimeError("Neither `markdown` nor `markdown-it-py` is available offline.")

    # Protect fenced and inline code spans before CJK-safe **bold** conversion
    stashed: dict[str, str] = {}
    idx = 0

    def _stash(m: re.Match[str]) -> str:
        nonlocal idx
        key = f"@@MDFB{idx}@@"
        idx += 1
        stashed[key] = m.group(0)
        return key

    pre = re.sub(r"```[\s\S]*?```", _stash, text)
    pre = re.sub(r"`[^`\n]+`", _stash, pre)
    # Python-Markdown style bold: avoids CommonMark CJK punctuation flanking bugs
    pre = re.sub(r"\*\*([^\n]+?)\*\*", lambda m: f"<strong>{m.group(1)}</strong>", pre)
    # Note: convert standalone inline code inside <strong> cleanly after restoring
    for k, v in stashed.items():
        if v.startswith("`") and not v.startswith("```"):
            inner = html.escape(v[1:-1])
            pre = pre.replace(k, f"<code>{inner}</code>")
        else:
            pre = pre.replace(k, v)
    md_it = _MarkdownIt("commonmark", {"html": True}).enable(["table"])
    return md_it.render(pre)

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"
TUTORIALS_DIR = REPO_ROOT / "tutorials"
LESSONS_DIR = REPO_ROOT / "lessons"
GLOSSARY_PATH = REPO_ROOT / "kb" / "GLOSSARY.md"
BASE_URL = "https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL"

COMMON_CSS = """
:root {
  --bg: #f8fafc;
  --surface: #ffffff;
  --surface-2: #f1f5f9;
  --text: #0f172a;
  --muted: #475569;
  --border: #e2e8f0;
  --accent: #76b900;
  --accent-strong: #5a8f00;
  --accent-soft: rgba(118, 185, 0, 0.12);
  --code-bg: #0f172a;
  --code-text: #e2e8f0;
  --warn-bg: #fef3c7;
  --warn-text: #92400e;
}
html.dark {
  --bg: #0b1120;
  --surface: #111827;
  --surface-2: #1e293b;
  --text: #f1f5f9;
  --muted: #94a3b8;
  --border: #1f2937;
  --accent: #8cd600;
  --accent-strong: #a3e635;
  --accent-soft: rgba(140, 214, 0, 0.14);
  --code-bg: #020617;
  --code-text: #e2e8f0;
  --warn-bg: rgba(245, 158, 11, 0.14);
  --warn-text: #fcd34d;
}
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0;
  background: var(--bg); color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  line-height: 1.75;
  -webkit-font-smoothing: antialiased;
}
a { color: var(--accent-strong); text-decoration: none; }
a:hover { text-decoration: underline; }
.topbar {
  position: sticky; top: 0; z-index: 40;
  backdrop-filter: blur(12px);
  background: color-mix(in srgb, var(--surface) 88%, transparent);
  border-bottom: 1px solid var(--border);
  padding: 0.7rem 1rem;
  display: flex; align-items: center; justify-content: space-between; gap: 0.75rem;
}
.topbar-brand { font-weight: 700; font-size: 0.95rem; color: var(--text); display: flex; align-items: center; gap: 0.5rem; }
.topbar-dot { width: 10px; height: 10px; border-radius: 999px; background: var(--accent); display: inline-block; }
.topbar-actions { display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap; }
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 0.35rem;
  padding: 0.42rem 0.75rem; border-radius: 0.55rem;
  border: 1px solid var(--border); background: var(--surface); color: var(--text);
  font-size: 0.82rem; font-weight: 600; cursor: pointer;
}
.btn:hover { border-color: var(--accent); text-decoration: none; }
.btn-primary { background: var(--accent); color: #0b1120; border-color: var(--accent); }
.btn-primary:hover { filter: brightness(1.06); }
.container { max-width: 780px; margin: 0 auto; padding: 1.25rem 1rem 3.5rem; }
.progress-bar { position: fixed; top: 0; left: 0; height: 3px; background: var(--accent); width: 0%; z-index: 60; transition: width 0.08s linear; }
.card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 0.9rem; padding: 1.15rem 1.25rem;
  box-shadow: 0 1px 2px rgba(0,0,0,0.03);
}
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 0.9rem; }
.pill {
  display: inline-block; font-size: 0.72rem; font-weight: 700;
  padding: 0.16rem 0.55rem; border-radius: 999px;
  background: var(--accent-soft); color: var(--accent-strong);
}
.muted { color: var(--muted); }
/* Article typography */
article h1 { font-size: 1.55rem; line-height: 1.3; margin: 0.4rem 0 0.8rem; }
article h2 { font-size: 1.22rem; margin: 2rem 0 0.7rem; padding-bottom: 0.35rem; border-bottom: 1px solid var(--border); }
article h3 { font-size: 1.04rem; margin: 1.35rem 0 0.5rem; }
article p { margin: 0.75rem 0; }
article ul, article ol { padding-left: 1.35rem; margin: 0.65rem 0; }
article li { margin: 0.35rem 0; }
article blockquote {
  margin: 1rem 0; padding: 0.8rem 1rem;
  border-left: 4px solid var(--accent);
  background: var(--surface-2); border-radius: 0 0.6rem 0.6rem 0;
  font-size: 0.93rem;
}
article blockquote p { margin: 0.35rem 0; }
article code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.86em; padding: 0.12rem 0.35rem; border-radius: 0.35rem;
  background: var(--surface-2);
}
article pre {
  background: var(--code-bg); color: var(--code-text);
  padding: 0.95rem 1.05rem; border-radius: 0.7rem; overflow-x: auto;
  font-size: 0.84rem; line-height: 1.55;
}
article pre code { background: transparent; padding: 0; color: inherit; }
.table-wrap { overflow-x: auto; margin: 1rem 0; }
article table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
article th, article td { border: 1px solid var(--border); padding: 0.55rem 0.7rem; text-align: left; }
article th { background: var(--surface-2); font-weight: 700; }
.katex-display { overflow-x: auto; overflow-y: hidden; padding: 0.35rem 0; }
@media (max-width: 600px) {
  article h1 { font-size: 1.35rem; }
  .container { padding: 1rem 0.85rem 3rem; }
}
"""

THEME_SCRIPT = """
<script>
(function() {
  const saved = localStorage.getItem('ncp-theme');
  const preferDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  if (saved === 'dark' || (!saved && preferDark)) {
    document.documentElement.classList.add('dark');
  }
  window.toggleTheme = function() {
    const isDark = document.documentElement.classList.toggle('dark');
    localStorage.setItem('ncp-theme', isDark ? 'dark' : 'light');
    const btn = document.getElementById('theme-btn');
    if (btn) btn.textContent = isDark ? '☀️ 亮色' : '🌙 暗黑';
  };
  document.addEventListener('DOMContentLoaded', () => {
    const btn = document.getElementById('theme-btn');
    if (btn) btn.textContent = document.documentElement.classList.contains('dark') ? '☀️ 亮色' : '🌙 暗黑';
    const bar = document.getElementById('read-progress');
    if (bar) {
      window.addEventListener('scroll', () => {
        const h = document.documentElement.scrollHeight - window.innerHeight;
        bar.style.width = h > 0 ? Math.min(100, (window.scrollY / h) * 100) + '%' : '0%';
      }, { passive: true });
    }
  });
})();
</script>
"""

KATEX_HEAD = """
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
  onload="renderMathInElement(document.body, {
    delimiters: [
      {left: '$$', right: '$$', display: true},
      {left: '$', right: '$', display: false}
    ],
    throwOnError: false
  });"></script>
"""


def strip_frontmatter(text: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            for line in parts[1].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"').strip("'")
            return meta, parts[2].lstrip()
    return meta, text


def md_to_html_with_math(md_text: str) -> str:
    """Protect LaTeX math from Markdown parser before converting to HTML."""
    placeholders: dict[str, str] = {}
    counter = 0

    def stash(match: re.Match[str]) -> str:
        nonlocal counter
        key = f"@@MATHBLOCK{counter}@@"
        counter += 1
        placeholders[key] = match.group(0)
        return key

    # Protect fenced code blocks first so $ inside code is untouched
    code_blocks: dict[str, str] = {}
    c_idx = 0

    def stash_code(match: re.Match[str]) -> str:
        nonlocal c_idx
        key = f"@@CODEBLOCK{c_idx}@@"
        c_idx += 1
        code_blocks[key] = match.group(0)
        return key

    protected = re.sub(r"```[\s\S]*?```", stash_code, md_text)
    protected = re.sub(r"\$\$[\s\S]+?\$\$", stash, protected)
    protected = re.sub(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)", stash, protected)

    for k, v in code_blocks.items():
        protected = protected.replace(k, v)

    html_body = _render_md(protected)

    for k, v in placeholders.items():
        html_body = html_body.replace(k, html.escape(v))

    # Wrap tables in horizontal scroll container for mobile
    html_body = re.sub(
        r"<table>([\s\S]*?)</table>",
        r'<div class="table-wrap"><table>\1</table></div>',
        html_body,
    )
    # Rewrite relative links to GitHub repo or rendered glossary
    html_body = html_body.replace("../kb/GLOSSARY.md", "../glossary.html")
    html_body = re.sub(
        r'href="\.\./(kb|learning-records)/([^"]+)"',
        r'href="https://github.com/bicirci/nvidia-cert-NCA-NCP-GENL/blob/main/\1/\2" target="_blank" rel="noopener"',
        html_body,
    )
    return html_body


CANONICAL_NAV: list[tuple[str, str, str]] = [
    ("home", "首页", "index.html"),
    ("tutorials", "教程", "tutorials/ch01-03-neural-networks-backprop.html"),
    ("slides", "PPT", "slides/ch01-03.html"),
    ("flashcards", "闪卡", "flashcards/ch01-03.html"),
    ("lessons", "图解", "lessons/index.html"),
    ("glossary", "术语表", "glossary.html"),
]

CANONICAL_NAV_CSS = """/* ncp-nav-css:start */
.ncp-topbar {
  position: sticky; top: 0; z-index: 50;
  backdrop-filter: blur(12px);
  background: color-mix(in srgb, var(--surface) 92%, transparent);
  border-bottom: 1px solid var(--border);
  padding: 0.5rem 0.85rem;
}
.ncp-topbar-inner {
  max-width: 960px; margin: 0 auto;
  display: flex; align-items: center; justify-content: space-between; gap: 0.6rem;
}
.ncp-brand {
  flex: 0 0 auto; font-weight: 800; font-size: 0.88rem; color: var(--text);
  text-decoration: none; display: inline-flex; align-items: center; gap: 0.42rem;
  white-space: nowrap;
}
.ncp-brand:hover { text-decoration: none; }
.ncp-brand-dot {
  width: 9px; height: 9px; border-radius: 999px; background: var(--accent); display: inline-block;
}
.ncp-nav {
  display: flex; align-items: center; gap: 0.25rem;
  overflow-x: auto; scrollbar-width: none; -webkit-overflow-scrolling: touch;
  padding: 0.1rem 0;
}
.ncp-nav::-webkit-scrollbar { display: none; }
.ncp-nav-link {
  flex: 0 0 auto; white-space: nowrap;
  padding: 0.3rem 0.62rem; border-radius: 0.5rem;
  font-size: 0.8rem; font-weight: 600; color: var(--muted);
  border: 1px solid transparent; text-decoration: none; line-height: 1.25;
  transition: color 0.15s, background 0.15s, border-color 0.15s;
}
.ncp-nav-link:hover { color: var(--text); background: var(--surface-2); text-decoration: none; }
.ncp-nav-link.is-active {
  color: var(--accent-strong, var(--accent));
  background: var(--accent-soft, rgba(118, 185, 0, 0.14));
  border-color: var(--accent);
  font-weight: 700;
}
.ncp-theme-btn {
  flex: 0 0 auto; white-space: nowrap;
  padding: 0.3rem 0.6rem; border-radius: 0.5rem;
  border: 1px solid var(--border); background: var(--surface); color: var(--text);
  font-size: 0.78rem; font-weight: 600; cursor: pointer; line-height: 1.25;
}
.ncp-theme-btn:hover { border-color: var(--accent); }
@media (max-width: 640px) {
  .ncp-topbar-inner { flex-wrap: wrap; gap: 0.4rem; }
  .ncp-nav { order: 3; width: 100%; border-top: 1px solid var(--border); padding-top: 0.35rem; }
}
/* ncp-nav-css:end */"""


def render_canonical_nav(active: str, depth: int = 0) -> str:
    prefix = "../" * depth
    links_html = []
    for key, label, target in CANONICAL_NAV:
        is_active = key == active
        cls = "ncp-nav-link is-active" if is_active else "ncp-nav-link"
        aria = ' aria-current="page"' if is_active else ""
        links_html.append(f'<a class="{cls}" data-nav="{key}" href="{prefix}{target}"{aria}>{label}</a>')
    return (
        f'<header class="ncp-topbar" data-ncp-nav="v1">\n'
        f'    <div class="ncp-topbar-inner">\n'
        f'      <a class="ncp-brand" href="{prefix}index.html"><span class="ncp-brand-dot"></span>NCP-GENL 学习站</a>\n'
        f'      <nav class="ncp-nav" aria-label="主导航">\n'
        f'        {"".join(links_html)}\n'
        f'      </nav>\n'
        f'      <button id="theme-btn" class="ncp-theme-btn" type="button" onclick="toggleTheme()">🌙 暗黑</button>\n'
        f'    </div>\n'
        f'  </header>'
    )


def patch_canonical_nav_in_html(raw_html: str, active: str, depth: int) -> str:
    """Inject or update canonical top-nav CSS and header inside pre-rendered HTML."""
    nav_html = render_canonical_nav(active, depth)
    updated = re.sub(
        r"/\* ncp-nav-css:start \*/[\s\S]*?/\* ncp-nav-css:end \*/",
        lambda _: CANONICAL_NAV_CSS,
        raw_html,
    )
    if "/* ncp-nav-css:start */" not in updated:
        updated = updated.replace("</style>", f"\n{CANONICAL_NAV_CSS}\n</style>", 1)
    updated_header, count = re.subn(
        r"<header\b[^>]*>[\s\S]*?</header>",
        lambda _: nav_html,
        updated,
        count=1,
    )
    if count == 0:
        raise RuntimeError(f"Cannot locate <header> block to inject canonical nav (active={active}).")
    return updated_header


def page_shell(title: str, body: str, active: str = "home", include_katex: bool = True, depth: int = 0) -> str:
    nav_html = render_canonical_nav(active, depth)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)} · NCP-GENL 备考</title>
  <style>{COMMON_CSS}\n{CANONICAL_NAV_CSS}</style>
  {THEME_SCRIPT}
  {KATEX_HEAD if include_katex else ""}
</head>
<body>
  <div id="read-progress" class="progress-bar"></div>
  {nav_html}
  {body}
</body>
</html>
"""


def build_tutorials() -> list[dict[str, str]]:
    out_dir = DOCS_DIR / "tutorials"
    out_dir.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, str]] = []
    md_files = sorted(TUTORIALS_DIR.glob("ch*.md"))
    for idx, md_path in enumerate(md_files):
        meta, content = strip_frontmatter(md_path.read_text(encoding="utf-8"))
        slug = md_path.stem
        title = meta.get("title", slug)
        section = meta.get("section", slug)
        out_path = out_dir / f"{slug}.html"
        if _md_mod is None and _MarkdownIt is None and out_path.exists():
            print(f"[WARN] markdown renderer unavailable offline; refreshing canonical top-nav in {out_path.relative_to(REPO_ROOT)}.")
            patched = patch_canonical_nav_in_html(out_path.read_text(encoding="utf-8"), active="tutorials", depth=1)
            out_path.write_text(patched, encoding="utf-8")
            items.append({"slug": slug, "section": section, "title": title, "href": f"tutorials/{slug}.html"})
            continue
        rendered = md_to_html_with_math(content)

        nav_footer_parts = ['<div style="display:flex;justify-content:space-between;gap:0.75rem;margin-top:2rem;flex-wrap:wrap;">']
        if idx > 0:
            prev_slug = md_files[idx - 1].stem
            nav_footer_parts.append(f'<a class="btn" href="{prev_slug}.html">← 上一节</a>')
        else:
            nav_footer_parts.append('<a class="btn" href="../index.html">← 返回首页</a>')
        if section == "1.2":
            nav_footer_parts.append('<a class="btn btn-primary" href="../slides/ch01-02.html">📊 打开本节总结 PPT</a>')
            nav_footer_parts.append('<a class="btn" href="../flashcards/ch01-02.html">🃏 本节翻页闪卡</a>')
        elif section == "1.3":
            nav_footer_parts.append('<a class="btn btn-primary" href="../slides/ch01-03.html">📊 打开本节总结 PPT</a>')
            nav_footer_parts.append('<a class="btn" href="../flashcards/ch01-03.html">🃏 本节翻页闪卡</a>')
        if idx + 1 < len(md_files):
            next_slug = md_files[idx + 1].stem
            nav_footer_parts.append(f'<a class="btn btn-primary" href="{next_slug}.html">下一节 →</a>')
        nav_footer_parts.append("</div>")

        body = f"""
        <main class="container">
          <div style="margin-bottom:0.8rem;display:flex;gap:0.5rem;flex-wrap:wrap;align-items:center;">
            <span class="pill">Chapter {html.escape(meta.get('chapter', '1'))} · Section {html.escape(section)}</span>
            <span class="muted" style="font-size:0.8rem;">更新于 {html.escape(meta.get('verified_at', ''))}</span>
          </div>
          <article class="card">{rendered}</article>
          {''.join(nav_footer_parts)}
        </main>
        """
        out_path.write_text(page_shell(title, body, active="tutorials", depth=1), encoding="utf-8")
        items.append({"slug": slug, "section": section, "title": title, "href": f"tutorials/{slug}.html"})
    return items


def build_glossary() -> None:
    out_path = DOCS_DIR / "glossary.html"
    if _md_mod is None and _MarkdownIt is None and out_path.exists():
        print(f"[WARN] markdown renderer unavailable offline; refreshing canonical top-nav in {out_path.relative_to(REPO_ROOT)}.")
        patched = patch_canonical_nav_in_html(out_path.read_text(encoding="utf-8"), active="glossary", depth=0)
        out_path.write_text(patched, encoding="utf-8")
        return
    _, content = strip_frontmatter(GLOSSARY_PATH.read_text(encoding="utf-8"))
    rendered = md_to_html_with_math(content)
    body = f"""
    <main class="container">
      <div class="card" style="margin-bottom:1rem;">
        <input id="g-search" type="search" placeholder="搜索中英文术语（如 Stratified, RobustScaler, F1, R²）..."
          style="width:100%;padding:0.6rem 0.8rem;border-radius:0.55rem;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:0.92rem;" />
      </div>
      <article id="g-body" class="card">{rendered}</article>
    </main>
    <script>
      document.getElementById('g-search').addEventListener('input', function(e) {{
        const q = e.target.value.trim().toLowerCase();
        document.querySelectorAll('#g-body li').forEach(li => {{
          li.style.display = (!q || li.textContent.toLowerCase().includes(q)) ? '' : 'none';
        }});
      }});
    </script>
    """
    (DOCS_DIR / "glossary.html").write_text(
        page_shell("权威双语术语表", body, active="glossary", depth=0),
        encoding="utf-8",
    )


def build_slides_ch01_02() -> None:
    out_dir = DOCS_DIR / "slides"
    out_dir.mkdir(parents=True, exist_ok=True)
    slides = [
        {
            "tag": "第 1 章 · 第 2 节 每日总结 PPT",
            "title": "为什么“99% 准确率”的机器人依然会撞毁？",
            "subtitle": "交叉验证（Cross-Validation）与统计评估指标体系 · 具身智能主线",
            "bullets": [
                "<strong>热点倒挖</strong>：具身机械臂产线 98% 安全帧 vs 2% 碰撞帧 → <strong>类别不平衡（Class Imbalance）</strong>下准确率彻底失灵",
                "<strong>增量公式</strong>：可信评估 = 1.1 隔离切分 + [K折/分层交叉验证 + 任务对齐的分类/回归指标]",
                "<strong>考纲覆盖</strong>：NCA 核心 ML 1.5、数据分析 2.2 → 直通 NCP D03 / D06 / D10 护栏评估",
            ],
            "footer": "左右滑动或点击下方按钮翻页 · 1 / 7",
        },
        {
            "tag": "01 · 三集合分工与交叉验证",
            "title": "小样本真机轨迹：从留出法升级到分层 K 折",
            "subtitle": "Training Set 学参数 · Validation/K-Fold 调超参数 · Test Set 锁死仅测一次",
            "bullets": [
                "<strong>留出法（Hold-out）痛点</strong>：2,000 条真机轨迹单次 80/20 切分，碰撞样本极少，换种子波动 ±8%",
                "<strong>K-Fold CV</strong>：均分 $K$ 份轮流做验证，输出 <strong>均值 ± 标准差</strong>，充分利用昂贵真机数据",
                "<strong>Stratified K-Fold（分层 K 折）</strong>：强制每一折保持 98:2 类别比例，防止某折 0 碰撞样本",
                "<strong>数据泄露红线</strong>：<code>RobustScaler</code> 必须包进 <code>Pipeline</code>，确保只在每一折的训练集内 <code>.fit()</code>！",
            ],
            "footer": "2 / 7",
        },
        {
            "tag": "02 · 混淆矩阵（Confusion Matrix）",
            "title": "把分类错误拆到像素级：TP / FP / TN / FN",
            "subtitle": "具身机械臂碰撞预警（Positive = 1 危险碰撞，Negative = 0 正常安全）",
            "bullets": [
                "<strong>TP（真正例）</strong>：真碰撞且提前报警刹停 → 救下机械臂",
                "<strong>FN（假负例 · 漏报）</strong>：真碰撞却没报警 → <strong>机械臂直接撞毁（致命代价！）</strong>",
                "<strong>FP（假正例 · 误报）</strong>：其实安全却拉警报 → 虚惊一场白停机",
                "<strong>TN（真负例）</strong>：正常安全且顺利放行 → 在 98:2 数据中占比极大，极易掩盖 FN",
            ],
            "footer": "3 / 7",
        },
        {
            "tag": "03 · Precision / Recall / F1",
            "title": "精确率、召回率与调和平均数 F1-Score",
            "subtitle": "决策阈值（Decision Threshold）决定误报与漏报的跷跷板",
            "bullets": [
                "<strong>精确率（Precision）</strong> $= \\frac{TP}{TP+FP}$：报了警的里面真险情占多少 → 控误报（FP）",
                "<strong>召回率（Recall / TPR）</strong> $= \\frac{TP}{TP+FN}$：所有真碰撞抓住了多少 → <strong>安全防撞优先保 Recall</strong>",
                "<strong>F1-Score</strong> $= \\frac{2PR}{P+R}$：采用<strong>调和平均数（Harmonic Mean）</strong>，天生向短板倾斜（$P=1.0, R=0.02 \\Rightarrow F1=0.039$）",
                "<strong>手算实战（980 安全 + 20 碰撞）</strong>：永远猜 0 准确率 98% 但 Recall=0%；调低阈值后 Precision 75%、Recall 90%、F1 81.8%",
            ],
            "footer": "4 / 7",
        },
        {
            "tag": "04 · 全阈值评估：ROC-AUC vs PR-AUC",
            "title": "极端类别不平衡时，为什么 ROC-AUC 会骗人？",
            "subtitle": "遍历所有决策阈值 $\\tau \\in [0, 1]$ 的排序能力对比",
            "bullets": [
                "<strong>ROC 曲线</strong>：横轴 $\\text{FPR} = \\frac{FP}{FP+TN}$，纵轴 $\\text{TPR} = \\text{Recall}$；ROC-AUC 0.5 为随机、1.0 为完美",
                "<strong>隐藏陷阱</strong>：当正类 < 1% 时 $TN$ 极大，哪怕误报 $FP$ 翻倍，FPR 几乎不动，导致 ROC-AUC 虚高乐观",
                "<strong>工程正解</strong>：极端不平衡场景必须搭配 <strong>PR-AUC（Precision-Recall AUC）</strong>，它不依赖 $TN$，诚实暴露误报",
            ],
            "footer": "5 / 7",
        },
        {
            "tag": "05 · 回归四把尺子（夹爪夹持力预测）",
            "title": "MSE / RMSE / MAE 与解释方差比例 $R^2$",
            "subtitle": "同样 MAE = 1.0 N，为什么模型乙捏碎了玻璃工件？",
            "bullets": [
                "<strong>MSE / RMSE</strong>：平方重罚大误差（RMSE 拉回原物理单位 N）；模型乙单帧 4N 过冲令 RMSE 从 1.0N 翻倍至 2.0N",
                "<strong>MAE</strong>：线性误差，对偶发传感器随机坏点更<strong>稳健（Robust）</strong>，但会掩盖单帧致命过冲",
                "<strong>决定系数 / 解释方差比例 $R^2$</strong> $= 1 - \\frac{SS_{\\text{res}}}{SS_{\\text{tot}}}$：衡量比“闭眼猜均值”多解释了多少方差（测试集可为负！）",
            ],
            "footer": "6 / 7",
        },
        {
            "tag": "06 · 考场秒杀雷达 & 下一步行动",
            "title": "4 条直通考场的决策铁律",
            "subtitle": "对应 NCA 1.5 / 2.2 · 衔接 NCP D06 评估与 D10 NeMo Guardrails",
            "bullets": [
                "① 小样本 + 类别不平衡分类 → <strong>Stratified K-Fold + Pipeline + Recall/F1/PR-AUC</strong>",
                "② 安全防撞 / 越狱拦截（漏报致命）→ 保 <strong>Recall</strong>；封号 / 误杀告警（误报贵）→ 保 <strong>Precision</strong>",
                "③ 回归厌恶大过冲 → <strong>MSE/RMSE</strong>；抗噪稳健 → <strong>MAE</strong>；比均值基线 → <strong>$R^2$</strong>",
                "④ <strong>今日行动</strong>：向 Web Gemini 回答 1.2 检测题 + 费曼复述，过关后明日 06:30 自动解锁 <strong>1.3 神经网络与反向传播</strong>！",
            ],
            "footer": "7 / 7 · 完成！",
        },
    ]

    slides_html = []
    for i, s in enumerate(slides):
        lis = "".join(f"<li>{b}</li>" for b in s["bullets"])
        slides_html.append(f"""
        <section class="slide {'active' if i == 0 else ''}" data-idx="{i}">
          <div class="slide-inner card">
            <span class="pill">{s['tag']}</span>
            <h1 style="font-size:1.45rem;margin:0.7rem 0 0.35rem;line-height:1.3;">{s['title']}</h1>
            <p class="muted" style="font-size:0.9rem;margin:0 0 1rem;">{s['subtitle']}</p>
            <ul class="slide-list">{lis}</ul>
            <div class="slide-foot muted">{s['footer']}</div>
          </div>
        </section>
        """)

    extra_css = """
    <style>
      .deck-wrap { max-width: 820px; margin: 0 auto; padding: 1rem 0.9rem 2rem; }
      .slide { display: none; animation: fadeIn 0.22s ease; }
      .slide.active { display: block; }
      .slide-inner { min-height: 62vh; display: flex; flex-direction: column; justify-content: space-between; padding: 1.4rem 1.35rem; }
      .slide-list { padding-left: 1.25rem; margin: 0.4rem 0 auto; font-size: 0.98rem; }
      .slide-list li { margin: 0.65rem 0; }
      .slide-foot { margin-top: 1.2rem; padding-top: 0.7rem; border-top: 1px solid var(--border); font-size: 0.8rem; }
      .deck-controls { display: flex; align-items: center; justify-content: space-between; gap: 0.6rem; margin-top: 0.9rem; }
      .dots { display: flex; gap: 0.35rem; flex-wrap: wrap; justify-content: center; }
      .dot { width: 9px; height: 9px; border-radius: 999px; background: var(--border); border: none; cursor: pointer; padding: 0; }
      .dot.active { background: var(--accent); width: 22px; }
      @keyframes fadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: translateY(0); } }
    </style>
    """
    dots_html = "".join(
        f'<button class="dot {"active" if i == 0 else ""}" onclick="goSlide({i})" aria-label="Slide {i+1}"></button>'
        for i in range(len(slides))
    )
    body = f"""
    {extra_css}
    <main class="deck-wrap" id="deck">
      {''.join(slides_html)}
      <div class="deck-controls">
        <button class="btn" onclick="moveSlide(-1)">← 上一页</button>
        <div class="dots" id="dots">{dots_html}</div>
        <button class="btn btn-primary" onclick="moveSlide(1)">下一页 →</button>
      </div>
    </main>
    <script>
      let cur = 0;
      const slides = [...document.querySelectorAll('.slide')];
      const dots = [...document.querySelectorAll('.dot')];
      function goSlide(n) {{
        cur = Math.max(0, Math.min(slides.length - 1, n));
        slides.forEach((s, i) => s.classList.toggle('active', i === cur));
        dots.forEach((d, i) => d.classList.toggle('active', i === cur));
      }}
      function moveSlide(delta) {{ goSlide(cur + delta); }}
      document.addEventListener('keydown', e => {{
        if (e.key === 'ArrowRight' || e.key === ' ') moveSlide(1);
        if (e.key === 'ArrowLeft') moveSlide(-1);
      }});
      let tx = 0;
      const deck = document.getElementById('deck');
      deck.addEventListener('touchstart', e => {{ tx = e.changedTouches[0].screenX; }}, {{ passive: true }});
      deck.addEventListener('touchend', e => {{
        const dx = e.changedTouches[0].screenX - tx;
        if (dx < -45) moveSlide(1);
        if (dx > 45) moveSlide(-1);
      }}, {{ passive: true }});
    </script>
    """
    (out_dir / "ch01-02.html").write_text(
        page_shell("Ch 1.2 总结 PPT · 交叉验证与评估指标", body, active="slides", depth=1),
        encoding="utf-8",
    )


def build_flashcards_ch01_02() -> None:
    out_dir = DOCS_DIR / "flashcards"
    out_dir.mkdir(parents=True, exist_ok=True)
    cards = [
        {
            "term": "分层 K 折交叉验证（Stratified K-Fold Cross-Validation）",
            "delta": "老知识：单次留出法 + 普通 K-Fold ｜ 旧瓶颈：类别极度不平衡时某折可能零正例 ｜ 新变化：按类别分层抽样，强制每折保持相同正负比例。",
            "scenario": "2,000 条机械臂抓取轨迹仅 2% 碰撞帧，用 5-Fold Stratified + Pipeline 稳定调参。",
            "trap": "严禁在切折前对全量数据做特征缩放，否则造成隐性数据泄露（Data Leakage）。",
        },
        {
            "term": "召回率与精确率（Recall vs. Precision）",
            "delta": "老知识：整体准确率 Accuracy ｜ 旧瓶颈：98:2 类别不平衡下永远猜安全也有 98% ｜ 新变化：拆成控漏报 Recall=TP/(TP+FN) 与控误报 Precision=TP/(TP+FP)。",
            "scenario": "产线机械臂防撞预警漏报直接撞毁，须调低决策阈值优先保高 Recall。",
            "trap": "调低阈值提高 Recall 时，误报 FP 必然上升导致 Precision 下降（跷跷板权衡）。",
        },
        {
            "term": "F1 分数（F1-Score / Harmonic Mean）",
            "delta": "老知识：算术平均 (P+R)/2 ｜ 旧瓶颈：P=1.0、R=0.02 时算术平均仍达 0.51 极具欺骗性 ｜ 新变化：改用调和平均 2PR/(P+R)，严厉惩罚任一短板。",
            "scenario": "综合评价机械臂碰撞检测器兼顾“不撞机”与“不频繁误停机”的平衡能力。",
            "trap": "第 9 章大模型摘要指标 ROUGE 与 METEOR 本质同样基于 F1 思想。",
        },
        {
            "term": "PR-AUC vs. ROC-AUC（全阈值排序指标）",
            "delta": "老知识：单阈值下的 Precision/Recall ｜ 旧瓶颈：想看跨全部阈值的综合排序力，但正类<1%时 TN 庞大令 ROC-AUC 虚高 ｜ 新变化：极端不平衡场景改用不依赖 TN 的 PR-AUC。",
            "scenario": "万级帧机器人故障检测（故障率 0.3%）中对比两版视觉预警模型排序质量。",
            "trap": "看到极度不平衡分类还只报 ROC-AUC 0.99，极可能是庞大 TN 带来的乐观假象。",
        },
        {
            "term": "均方根误差与决定系数（RMSE & R² 解释方差比例）",
            "delta": "老知识：平均绝对误差 MAE ｜ 旧瓶颈：MAE 无法放大单帧致命过冲，且缺乏相对基线标尺 ｜ 新变化：RMSE 平方重罚大误差并保原单位；R²=1-SS_res/SS_tot 对比“闭眼猜均值”。",
            "scenario": "机械臂易碎件夹持力预测，单帧 4N 过冲会捏碎玻璃，MAE 不变但 RMSE 翻倍告警。",
            "trap": "测试集上 R² 完全可以是负数，代表模型表现比永远输出均值还要差。",
        },
    ]
    cards_json = json.dumps(cards, ensure_ascii=False)
    extra_css = """
    <style>
      .fc-wrap { max-width: 680px; margin: 0 auto; padding: 1.1rem 0.9rem 2.5rem; }
      .fc-stage { perspective: 1100px; margin: 1rem 0; }
      .fc-card {
        position: relative; width: 100%; min-height: 310px;
        transform-style: preserve-3d; transition: transform 0.45s cubic-bezier(.2,.8,.2,1);
        cursor: pointer;
      }
      .fc-card.flipped { transform: rotateY(180deg); }
      .fc-face {
        position: absolute; inset: 0; backface-visibility: hidden;
        background: var(--surface); border: 1px solid var(--border); border-radius: 1rem;
        padding: 1.4rem; display: flex; flex-direction: column; justify-content: space-between;
      }
      .fc-back { transform: rotateY(180deg); }
      .fc-block { margin: 0.45rem 0; font-size: 0.92rem; }
      .fc-trap { background: var(--warn-bg); color: var(--warn-text); padding: 0.55rem 0.75rem; border-radius: 0.55rem; font-size: 0.86rem; font-weight: 600; }
    </style>
    """
    body = f"""
    {extra_css}
    <main class="fc-wrap">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
        <span class="pill">Ch 1.2 今日 5 张闪卡</span>
        <span id="fc-counter" class="muted" style="font-size:0.85rem;">1 / 5</span>
      </div>
      <div class="fc-stage">
        <div id="fc-card" class="fc-card" onclick="flipCard()">
          <div class="fc-face fc-front">
            <span class="muted" style="font-size:0.78rem;">正面 · 点击卡片翻转查看增量公式与陷阱</span>
            <div>
              <h2 id="fc-term" style="font-size:1.3rem;margin:0 0 0.75rem;line-height:1.35;"></h2>
              <p id="fc-scene-q" class="muted" style="font-size:0.92rem;margin:0;"></p>
            </div>
            <span class="muted" style="font-size:0.78rem;">先在脑中用「老知识 + 旧瓶颈 + 新变化」复述一遍再翻面</span>
          </div>
          <div class="fc-face fc-back">
            <span class="muted" style="font-size:0.78rem;">背面 · 增量公式与考试陷阱</span>
            <div>
              <div class="fc-block"><strong>增量公式：</strong><span id="fc-delta"></span></div>
              <div class="fc-block"><strong>具身场景：</strong><span id="fc-scene"></span></div>
            </div>
            <div class="fc-trap">⚠️ 考试陷阱：<span id="fc-trap"></span></div>
          </div>
        </div>
      </div>
      <div style="display:flex;justify-content:space-between;gap:0.6rem;">
        <button class="btn" onclick="stepCard(-1)">← 上一张</button>
        <button class="btn" onclick="flipCard()">🔄 翻转</button>
        <button class="btn btn-primary" onclick="stepCard(1)">下一张 →</button>
      </div>
    </main>
    <script>
      const CARDS = {cards_json};
      let idx = 0;
      const cardEl = document.getElementById('fc-card');
      function renderCard() {{
        cardEl.classList.remove('flipped');
        const c = CARDS[idx];
        document.getElementById('fc-counter').textContent = `${{idx + 1}} / ${{CARDS.length}}`;
        document.getElementById('fc-term').textContent = c.term;
        document.getElementById('fc-scene-q').textContent = '具身微场景思考：' + c.scenario;
        document.getElementById('fc-delta').textContent = c.delta;
        document.getElementById('fc-scene').textContent = c.scenario;
        document.getElementById('fc-trap').textContent = c.trap;
      }}
      function flipCard() {{ cardEl.classList.toggle('flipped'); }}
      function stepCard(d) {{ idx = (idx + d + CARDS.length) % CARDS.length; renderCard(); }}
      renderCard();
    </script>
    """
    (out_dir / "ch01-02.html").write_text(
        page_shell("Ch 1.2 翻页闪卡", body, active="flashcards", include_katex=False, depth=1),
        encoding="utf-8",
    )


def build_slides_ch01_03() -> None:
    out_dir = DOCS_DIR / "slides"
    out_dir.mkdir(parents=True, exist_ok=True)
    slides = [
        {
            "tag": "第 1 章 · 第 3 节 每日总结 PPT",
            "title": "为什么具身大模型微调会突然爆出 NaN？",
            "subtitle": "前向传播 · 激活函数 · 反向传播 · AdamW 优化器 · 迁移学习（具身智能主线）",
            "bullets": [
                "<strong>热点倒挖</strong>：微调 VLA 具身模型时常遇 Loss 卡死不动或爆 <code>NaN</code> → 底层考激活、梯度流与优化器",
                "<strong>增量公式</strong>：现代深度学习 = 1.1/1.2 线性拟合与评估 + [非线性激活 + 反向传播 + AdamW + 迁移学习]",
                "<strong>考纲覆盖</strong>：NCA 核心 ML 1.4/1.5、数据分析 2.2 → 直通 NCP D01 / D05 / D07 显存与微调",
            ],
            "footer": "左右滑动或点击下方按钮翻页 · 1 / 7",
        },
        {
            "tag": "01 · 前向传播（Forward Propagation）",
            "title": "没有非线性激活，100 层依然等价于 1 层线性！",
            "subtitle": "人工神经元 z = Wx + b · 多层感知机（MLP） · $W_2(W_1 x) = (W_2 W_1)x$",
            "bullets": [
                "<strong>矩阵结合律瓶颈</strong>：去掉非线性激活，任意深度的纯线性堆叠都能合并为单个矩阵 $W_{\\text{eff}} x$",
                "<strong>无法表达弯曲边界</strong>：机械臂需组合摄像头像素与腕部力矩判断“绕行还是急停”，必须靠非线性折弯空间",
                "<strong>前向缓存伏笔</strong>：框架会在前向传播中缓存各层激活值 $a_l, z_l$ 供反向复用（第 5 章 D07 显存大头！）",
            ],
            "footer": "2 / 7",
        },
        {
            "tag": "02 · 五大激活函数与输出归一化",
            "title": "Sigmoid / Tanh → ReLU → GELU / SiLU & Softmax",
            "subtitle": "从导数饱和与 Dying ReLU 一路演化到现代大模型标准组件",
            "bullets": [
                "<strong>Sigmoid / Tanh</strong>：两端饱和，Sigmoid 导数上限仅 <code>0.25</code> → 深层连乘极易梯度消失",
                "<strong>ReLU</strong> $= \\max(0, z)$：正半轴恒定斜率 <code>1</code>，但负区总输入 $\\le 0$ 会引发永久停更的 <strong>Dying ReLU</strong>",
                "<strong>GELU 与 SiLU（Swish）</strong>：平滑可导且负区微弱非零；<strong>BERT/GPT</strong> 用 GELU，<strong>Llama/Nemotron SwiGLU</strong> 用 SiLU",
                "<strong>稳定 Softmax</strong>：$\\frac{e^{z_i - m}}{\\sum_j e^{z_j - m}}$（$m=\\max z_j$）把 Logits 转合法概率，防 <code>exp(2000)=inf</code> 报 <code>NaN</code>",
            ],
            "footer": "3 / 7",
        },
        {
            "tag": "03 · 反向传播（Backpropagation）与链式法则",
            "title": "从末端误差逐层“追责”：10 层 Sigmoid 连乘缩成 9.54e-7",
            "subtitle": "$\\frac{\\partial L}{\\partial w_1} = \\frac{\\partial L}{\\partial \\hat{y}} \\cdot \\frac{\\partial \\hat{y}}{\\partial a_1} \\cdot \\frac{\\partial a_1}{\\partial z_1} \\cdot \\frac{\\partial z_1}{\\partial w_1}$",
            "bullets": [
                "<strong>梯度消失</strong>：10 层 Sigmoid 最乐观导数连乘 $0.25^{10} \\approx \\mathbf{9.54 \\times 10^{-7}}$，浅层权重彻底卡死",
                "<strong>梯度爆炸</strong>：若每层因子 <code>1.5</code>，10 层连乘涨至 $1.5^{10} \\approx \\mathbf{57.67}$，单步更新甩飞参数出 <code>NaN</code>",
                "<strong>四件标准武器</strong>：① ReLU/GELU/SiLU ② <strong>残差连接</strong>（+1 梯度高速路）③ LayerNorm/RMSNorm ④ <strong>梯度裁剪</strong>",
            ],
            "footer": "4 / 7",
        },
        {
            "tag": "04 · 微型网络手算走查（夹持力回归）",
            "title": "学习率 $\\eta=0.1$ 过冲翻车 vs. $\\eta=0.01$ 稳步收敛",
            "subtitle": "输入 $x=2, y=10\\text{ N}, w_1=0.5, w_2=2.0$，隐藏层 ReLU，$L=\\frac{1}{2}(\\hat{y}-y)^2$",
            "bullets": [
                "<strong>前向</strong>：$z_1=1.0 \\to a_1=1.0 \\to \\hat{y}=2.0\\text{ N} \\to L=\\mathbf{32.0}$",
                "<strong>反向</strong>：$\\frac{\\partial L}{\\partial \\hat{y}}=-8, \\frac{\\partial L}{\\partial w_2}=-8, \\frac{\\partial L}{\\partial w_1}=-32$",
                "<strong>错误步长（$\\eta=0.1$）</strong>：$w_1'=3.70, w_2'=2.80 \\Rightarrow \\hat{y}'=20.72\\text{ N}$，$L$ 反升至 <strong>57.46</strong>！",
                "<strong>稳健步长（$\\eta=0.01$）</strong>：首步 $L=\\mathbf{21.71}$，连跑 5 步 $\\hat{y} \\to 8.14\\text{ N}, L \\to \\mathbf{1.73}$",
            ],
            "footer": "5 / 7",
        },
        {
            "tag": "05 · 优化器演化与迁移学习",
            "title": "为什么标配是 AdamW + 冻结预训练底座？",
            "subtitle": "Adam = Momentum($m_t$) + RMSProp($v_t$) + 偏差修正 · AdamW 再解耦权重衰减",
            "bullets": [
                "<strong>Adam+L2 隐患</strong>：$\\lambda w$ 塞进梯度后被 $\\sqrt{\\hat{v}_t}$ 除掉扭曲衰减（纯衰减测试首步误缩 <code>0.10</code> 而非 <code>0.01</code>）",
                "<strong>AdamW</strong>：$w_t = (1-\\eta\\lambda)w_{t-1} - \\eta \\frac{\\hat{m}_t}{\\sqrt{\\hat{v}_t}+\\epsilon}$；FP32 状态 <code>m,v</code> 占 <strong>8 bytes/param</strong>",
                "<strong>迁移学习（Feature Extraction）</strong>：小样本冻结底座（<code>requires_grad=False</code>），只训输出头防过拟合",
                "<strong>Fine-Tuning 与灾难性遗忘</strong>：解冻须用小 <code>10–100×</code> 的学习率，衔接第 6 章 LoRA",
            ],
            "footer": "6 / 7",
        },
        {
            "tag": "06 · 考场秒杀雷达 & 下一步行动",
            "title": "4 条直通 NCA / NCP 考场的决策铁律",
            "subtitle": "衔接第 4 章 Transformer、第 5 章 D07 显存与第 6 章 D05 LoRA",
            "bullets": [
                "① 无激活多层线性等价单层；BERT/GPT 用 <strong>GELU</strong>，Llama/Nemotron 用 <strong>SiLU</strong>，多分类用稳定 <strong>Softmax</strong>",
                "② Loss 爆 <code>NaN</code> → <strong>梯度裁剪 + 降学习率 + Norm</strong>；学不动 → <strong>平滑激活 + 残差连接 + Norm</strong>",
                "③ 大模型微调优化器锁定 <strong>AdamW</strong>（解耦权重衰减 + 注意 8 B/param FP32 优化器显存）",
                "④ <strong>今日行动</strong>：在 Linear 提交 1.3 主测 + <code>LR-0001/0002</code> 间隔抽查 + 费曼复述 → 解锁 <strong>1.4 文本与 RAPIDS</strong>！",
            ],
            "footer": "7 / 7 · 完成！",
        },
    ]

    slides_html = []
    for i, s in enumerate(slides):
        lis = "".join(f"<li>{b}</li>" for b in s["bullets"])
        slides_html.append(f"""
        <section class="slide {'active' if i == 0 else ''}" data-idx="{i}">
          <div class="slide-inner card">
            <span class="pill">{s['tag']}</span>
            <h1 style="font-size:1.45rem;margin:0.7rem 0 0.35rem;line-height:1.3;">{s['title']}</h1>
            <p class="muted" style="font-size:0.9rem;margin:0 0 1rem;">{s['subtitle']}</p>
            <ul class="slide-list">{lis}</ul>
            <div class="slide-foot muted">{s['footer']}</div>
          </div>
        </section>
        """)

    extra_css = """
    <style>
      .deck-wrap { max-width: 820px; margin: 0 auto; padding: 1rem 0.9rem 2rem; }
      .slide { display: none; animation: fadeIn 0.22s ease; }
      .slide.active { display: block; }
      .slide-inner { min-height: 62vh; display: flex; flex-direction: column; justify-content: space-between; padding: 1.4rem 1.35rem; }
      .slide-list { padding-left: 1.25rem; margin: 0.4rem 0 auto; font-size: 0.98rem; }
      .slide-list li { margin: 0.65rem 0; }
      .slide-foot { margin-top: 1.2rem; padding-top: 0.7rem; border-top: 1px solid var(--border); font-size: 0.8rem; }
      .deck-controls { display: flex; align-items: center; justify-content: space-between; gap: 0.6rem; margin-top: 0.9rem; }
      .dots { display: flex; gap: 0.35rem; flex-wrap: wrap; justify-content: center; }
      .dot { width: 9px; height: 9px; border-radius: 999px; background: var(--border); border: none; cursor: pointer; padding: 0; }
      .dot.active { background: var(--accent); width: 22px; }
      @keyframes fadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: translateY(0); } }
    </style>
    """
    dots_html = "".join(
        f'<button class="dot {"active" if i == 0 else ""}" onclick="goSlide({i})" aria-label="Slide {i+1}"></button>'
        for i in range(len(slides))
    )
    body = f"""
    <!-- ncp-deploy-marker: DAILY-CH01-03-20270101 -->
    {extra_css}
    <main class="deck-wrap" id="deck">
      {''.join(slides_html)}
      <div class="deck-controls">
        <button class="btn" onclick="moveSlide(-1)">← 上一页</button>
        <div class="dots" id="dots">{dots_html}</div>
        <button class="btn btn-primary" onclick="moveSlide(1)">下一页 →</button>
      </div>
    </main>
    <script>
      let cur = 0;
      const slides = [...document.querySelectorAll('.slide')];
      const dots = [...document.querySelectorAll('.dot')];
      function goSlide(n) {{
        cur = Math.max(0, Math.min(slides.length - 1, n));
        slides.forEach((s, i) => s.classList.toggle('active', i === cur));
        dots.forEach((d, i) => d.classList.toggle('active', i === cur));
      }}
      function moveSlide(delta) {{ goSlide(cur + delta); }}
      document.addEventListener('keydown', e => {{
        if (e.key === 'ArrowRight' || e.key === ' ') moveSlide(1);
        if (e.key === 'ArrowLeft') moveSlide(-1);
      }});
      let tx = 0;
      const deck = document.getElementById('deck');
      deck.addEventListener('touchstart', e => {{ tx = e.changedTouches[0].screenX; }}, {{ passive: true }});
      deck.addEventListener('touchend', e => {{
        const dx = e.changedTouches[0].screenX - tx;
        if (dx < -45) moveSlide(1);
        if (dx > 45) moveSlide(-1);
      }}, {{ passive: true }});
    </script>
    """
    (out_dir / "ch01-03.html").write_text(
        page_shell("Ch 1.3 总结 PPT · 神经网络与 AdamW", body, active="slides", depth=1),
        encoding="utf-8",
    )


def build_flashcards_ch01_03() -> None:
    out_dir = DOCS_DIR / "flashcards"
    out_dir.mkdir(parents=True, exist_ok=True)
    cards = [
        {
            "term": "非线性激活：ReLU / GELU / SiLU",
            "delta": "老知识：Sigmoid(上限导数0.25)与多层线性 ｜ 旧瓶颈：无激活退化单层、Sigmoid饱和、ReLU负区永久死掉(Dying ReLU) ｜ 新变化：GELU(BERT/GPT)与SiLU(Llama/Nemotron SwiGLU)平滑可导且负区微弱非零。",
            "scenario": "深层 VLA 具身模型特征层若保留 Sigmoid，浅层视觉权重将因梯度衰减完全学不动。",
            "trap": "去掉所有中间激活后，100 层 MLP 仍等价于 1 层线性矩阵 W_eff·x。",
        },
        {
            "term": "数值稳定 Softmax（Stable Softmax）",
            "delta": "老知识：原始 Logits 实数得分 ｜ 旧瓶颈：直接算 exp(z) 遇到大数(如2000)会上溢成 inf/NaN ｜ 新变化：先减最大值 m=max(z)，即 exp(z_i - m) / sum(exp(z_j - m))，概率结果不变。",
            "scenario": "机械臂 3 类动作输出层 {绕行, 轻抓, 急停} 及 Transformer 注意力权重行归一化。",
            "trap": "PyTorch CrossEntropyLoss 已内置 Log-Softmax，切勿在输入前重复套一层 Softmax！",
        },
        {
            "term": "反向传播与梯度消失 / 爆炸",
            "delta": "老知识：单层求导 ｜ 旧瓶颈：多层网络需给深层权重追责，连乘 <1 萎缩、连乘 >1 爆炸 ｜ 新变化：链式法则复用前向缓存激活值；用非饱和激活+残差连接+Norm+梯度裁剪护航。",
            "scenario": "10 层 Sigmoid 导数连乘缩成 9.54e-7；因子 1.5 连乘 10 层炸至 57.67 报 NaN。",
            "trap": "前向缓存的中间激活值正是训练阶段显存暴涨主因（第 5 章 Activation Checkpointing）。",
        },
        {
            "term": "AdamW 优化器（解耦权重衰减）",
            "delta": "老知识：Momentum(m_t) + RMSProp(v_t) = Adam ｜ 旧瓶颈：Adam+L2 把 λw 塞进梯度后被 √v_t 缩放扭曲 ｜ 新变化：将权重衰减解耦为 (1-ηλ)w，与自适应梯度步分离。",
            "scenario": "LLM/VLA 预训练与微调标配；纯衰减首步 test(g=0, lr=0.1, wd=0.1) Adam+L2 误缩 0.10，AdamW 准确缩 0.01。",
            "trap": "FP32 AdamW 状态 m 和 v 额外占用 8 bytes/param 显存（微调大模型不可忽略）。",
        },
        {
            "term": "迁移学习：特征提取 vs. 微调",
            "delta": "老知识：从零随机初始化训练 ｜ 旧瓶颈：1,500 条真机轨迹喂不饱亿级参数必严重过拟合 ｜ 新变化：复用预训练底座，小样本冻结底座(requires_grad=False)只训输出头；数据充足再低学习率解冻。",
            "scenario": "仓库机械臂用 1,500 张真机图适配预训练视觉骨干识别 3 类抓取动作。",
            "trap": "解冻微调若使用过大学习率会冲掉预训练通用知识，引发灾难性遗忘（Catastrophic Forgetting）。",
        },
    ]
    cards_json = json.dumps(cards, ensure_ascii=False)
    extra_css = """
    <style>
      .fc-wrap { max-width: 680px; margin: 0 auto; padding: 1.1rem 0.9rem 2.5rem; }
      .fc-stage { perspective: 1100px; margin: 1rem 0; }
      .fc-card {
        position: relative; width: 100%; min-height: 310px;
        transform-style: preserve-3d; transition: transform 0.45s cubic-bezier(.2,.8,.2,1);
        cursor: pointer;
      }
      .fc-card.flipped { transform: rotateY(180deg); }
      .fc-face {
        position: absolute; inset: 0; backface-visibility: hidden;
        background: var(--surface); border: 1px solid var(--border); border-radius: 1rem;
        padding: 1.4rem; display: flex; flex-direction: column; justify-content: space-between;
      }
      .fc-back { transform: rotateY(180deg); }
      .fc-block { margin: 0.45rem 0; font-size: 0.92rem; }
      .fc-trap { background: var(--warn-bg); color: var(--warn-text); padding: 0.55rem 0.75rem; border-radius: 0.55rem; font-size: 0.86rem; font-weight: 600; }
    </style>
    """
    body = f"""
    <!-- ncp-deploy-marker: DAILY-CH01-03-20270101 -->
    {extra_css}
    <main class="fc-wrap">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
        <span class="pill">Ch 1.3 今日 5 张闪卡</span>
        <span id="fc-counter" class="muted" style="font-size:0.85rem;">1 / 5</span>
      </div>
      <div class="fc-stage">
        <div id="fc-card" class="fc-card" onclick="flipCard()">
          <div class="fc-face fc-front">
            <span class="muted" style="font-size:0.78rem;">正面 · 点击卡片翻转查看增量公式与陷阱</span>
            <div>
              <h2 id="fc-term" style="font-size:1.3rem;margin:0 0 0.75rem;line-height:1.35;"></h2>
              <p id="fc-scene-q" class="muted" style="font-size:0.92rem;margin:0;"></p>
            </div>
            <span class="muted" style="font-size:0.78rem;">先在脑中用「老知识 + 旧瓶颈 + 新变化」复述一遍再翻面</span>
          </div>
          <div class="fc-face fc-back">
            <span class="muted" style="font-size:0.78rem;">背面 · 增量公式与考试陷阱</span>
            <div>
              <div class="fc-block"><strong>增量公式：</strong><span id="fc-delta"></span></div>
              <div class="fc-block"><strong>具身场景：</strong><span id="fc-scene"></span></div>
            </div>
            <div class="fc-trap">⚠️ 考试陷阱：<span id="fc-trap"></span></div>
          </div>
        </div>
      </div>
      <div style="display:flex;justify-content:space-between;gap:0.6rem;">
        <button class="btn" onclick="stepCard(-1)">← 上一张</button>
        <button class="btn" onclick="flipCard()">🔄 翻转</button>
        <button class="btn btn-primary" onclick="stepCard(1)">下一张 →</button>
      </div>
    </main>
    <script>
      const CARDS = {cards_json};
      let idx = 0;
      const cardEl = document.getElementById('fc-card');
      function renderCard() {{
        cardEl.classList.remove('flipped');
        const c = CARDS[idx];
        document.getElementById('fc-counter').textContent = `${{idx + 1}} / ${{CARDS.length}}`;
        document.getElementById('fc-term').textContent = c.term;
        document.getElementById('fc-scene-q').textContent = '具身微场景思考：' + c.scenario;
        document.getElementById('fc-delta').textContent = c.delta;
        document.getElementById('fc-scene').textContent = c.scenario;
        document.getElementById('fc-trap').textContent = c.trap;
      }}
      function flipCard() {{ cardEl.classList.toggle('flipped'); }}
      function stepCard(d) {{ idx = (idx + d + CARDS.length) % CARDS.length; renderCard(); }}
      renderCard();
    </script>
    """
    (out_dir / "ch01-03.html").write_text(
        page_shell("Ch 1.3 翻页闪卡", body, active="flashcards", include_katex=False, depth=1),
        encoding="utf-8",
    )


def build_lessons_hub() -> list[dict[str, str]]:
    out_dir = DOCS_DIR / "lessons"
    out_dir.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, str]] = []
    if LESSONS_DIR.exists():
        expected = {p.name for p in LESSONS_DIR.glob("*.html")}
        for old_file in out_dir.glob("*.html"):
            if old_file.name != "index.html" and old_file.name not in expected:
                old_file.unlink()
        for html_file in sorted(LESSONS_DIR.glob("*.html")):
            raw = html_file.read_text(encoding="utf-8", errors="ignore")
            patched = patch_canonical_nav_in_html(raw, active="lessons", depth=1)
            if patched != raw:
                html_file.write_text(patched, encoding="utf-8")
            shutil.copy2(html_file, out_dir / html_file.name)
            m = re.search(r"<title>(.*?)</title>", patched, re.IGNORECASE | re.DOTALL)
            title = m.group(1).strip() if m else html_file.stem
            items.append({"name": html_file.stem, "title": title, "href": f"lessons/{html_file.name}"})

    if items:
        list_html = "".join(
            f"""<a class="card" href="{it["href"].split("/")[-1]}" style="display:block;">
              <span class="pill">≤3-Card Pure SVG</span>
              <h3 style="margin:0.55rem 0 0.25rem;font-size:1rem;color:var(--text);">{html.escape(it["title"])}</h3>
              <span class="muted" style="font-size:0.82rem;">点击先读大白话再看纯 SVG 交互图解 →</span>
            </a>"""
            for it in items
        )
    else:
        list_html = """
        <div class="card">
          <h3 style="margin-top:0;">按需生成机制已就绪</h3>
          <p class="muted" style="margin-bottom:0;">
            遵循 <code>GEMINI.md</code> 原则：仅当你明确需要直观理解某个抽象流程时，在 Linear（<code>GEM</code> / <code>NCP-GENL Sync</code>）新建带 <code>ncp-cmd</code> 标签的 Issue，Antigravity 将生成<strong>≤ 3 卡、先讲人话再画图的纯 SVG 交互图解</strong>并自动发布到此页面。
          </p>
        </div>
        """
    body = f"""
    <main class="container">
      <span class="pill">精简直觉图解库（≤ 3 卡纯 SVG）</span>
      <h1 style="font-size:1.45rem;margin:0.6rem 0 1rem;">按需交互式视觉精讲</h1>
      <div class="grid">{list_html}</div>
    </main>
    """
    (out_dir / "index.html").write_text(
        page_shell("直觉交互图解库", body, active="lessons", include_katex=False, depth=1),
        encoding="utf-8",
    )
    return items


def build_index(tutorials: list[dict[str, str]], lessons: list[dict[str, str]]) -> None:
    tut_cards = "".join(
        f"""
        <a class="card" href="{t['href']}" style="display:block;">
          <span class="pill">Section {html.escape(t['section'])}</span>
          <h3 style="margin:0.55rem 0 0.3rem;font-size:1rem;color:var(--text);">{html.escape(t['title'])}</h3>
          <span class="muted" style="font-size:0.82rem;">点击免登录阅读（支持 KaTeX 公式 & 暗黑模式） →</span>
        </a>
        """
        for t in tutorials
    )
    latest_lesson_href = lessons[-1]["href"] if lessons else "lessons/index.html"
    body = f"""
    <!-- ncp-deploy-marker: DAILY-CH01-03-20270101 -->
    <main class="container">
      <section class="card" style="margin-bottom:1.25rem;border-color:var(--accent);">
        <span class="pill">今日学习焦点 · Chapter 1.3</span>
        <h1 style="font-size:1.45rem;margin:0.6rem 0 0.4rem;">前向传播、激活函数、反向传播与 AdamW</h1>
        <p class="muted" style="font-size:0.9rem;margin:0 0 1rem;">
          具身智能 VLA 与机械臂控制主线 · 覆盖 NCA 1.4 / 1.5，直通 NCP D01（Transformer）、D05（LoRA）与 D07（显存账本）。
        </p>
        <div style="display:flex;gap:0.55rem;flex-wrap:wrap;">
          <a class="btn btn-primary" href="tutorials/ch01-03-neural-networks-backprop.html">📖 今日教程 HTML</a>
          <a class="btn" href="slides/ch01-03.html">📊 滑动总结 PPT</a>
          <a class="btn" href="flashcards/ch01-03.html">🃏 翻页闪卡 (5张)</a>
          <a class="btn" href="{latest_lesson_href}">🔍 3 卡纯 SVG 图解（ROC vs PR）</a>
          <a class="btn" href="glossary.html">📚 双语术语表</a>
        </div>
      </section>

      <h2 style="font-size:1.1rem;margin:1.4rem 0 0.75rem;">全部已发布教程（Tutorials）</h2>
      <div class="grid">{tut_cards}</div>

      <section class="card" style="margin-top:1.5rem;">
        <h3 style="margin:0 0 0.4rem;font-size:0.98rem;">双端协作说明</h3>
        <p class="muted" style="font-size:0.85rem;margin:0;">
          本站点由 Antigravity Remote Project 自动构建并发布至 GitHub Pages，供通勤手机端免登录阅读；极简学习看板同步至 Google Drive <code>NCP_STATUS_HUB</code>（Zone A），通勤答题与新需求通过 Linear <code>GEM</code> / <code>NCP-GENL Sync</code>（标签 <code>ncp-cmd</code>）异步接单与回执。
        </p>
      </section>
    </main>
    """
    (DOCS_DIR / "index.html").write_text(
        page_shell("首页 · 移动端备考门户", body, active="home", include_katex=False, depth=0),
        encoding="utf-8",
    )


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")
    tutorials = build_tutorials()
    build_glossary()
    build_slides_ch01_02()
    build_flashcards_ch01_02()
    build_slides_ch01_03()
    build_flashcards_ch01_03()
    lessons = build_lessons_hub()
    build_index(tutorials, lessons)
    print(f"Built GitHub Pages site in {DOCS_DIR} ({len(tutorials)} tutorials, {len(lessons)} lessons).")


if __name__ == "__main__":
    main()
