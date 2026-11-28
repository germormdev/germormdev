#!/usr/bin/env python3
"""Политика безопасности витрины — ОДИН источник (находки внешнего аудита, German 28.11.2026).

GitHub Pages заголовков не ставит, поэтому политика (CSP) живёт в <meta http-equiv> каждой страницы.
Текст политики — только здесь; `python3 tools/site_security.py .` ставит/обновляет её во всех страницах.
Сторож site_check.py [4.9] зовёт check() — расхождение любой страницы с этим файлом красное.

Что разрешено и зачем (всё прочее браузер не загрузит):
  script-src  свои файлы; Firebase 10.13.0 с gstatic (вход админа, история версий); gtag (analytics.js);
              apis.google.com — окно входа Google у Firebase. Встроенных <script> и onclick= нет вовсе.
  style-src   свои файлы, Google Fonts, Font Awesome с cdnjs (с SRI); 'unsafe-inline' — атрибуты style=
              и <style> в страницах (стили не исполняют код).
  connect-src Firestore/вход Firebase, GA4, api.github.com (загрузка снимков из админки токеном).
  frame-src   ролик youtube-nocookie, окно входа Firebase (authDomain).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

CSP = "; ".join([
    "default-src 'self'",
    "script-src 'self' https://www.gstatic.com/firebasejs/10.13.0/ https://www.googletagmanager.com https://apis.google.com",
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com",
    "font-src 'self' https://fonts.gstatic.com https://cdnjs.cloudflare.com",
    "img-src 'self' data: https:",
    "media-src 'self'",
    "connect-src 'self' https://firestore.googleapis.com https://identitytoolkit.googleapis.com"
    " https://securetoken.googleapis.com https://www.googleapis.com https://api.github.com"
    " https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com",
    "frame-src https://www.youtube-nocookie.com https://cargolog-28bdd.firebaseapp.com https://apis.google.com"
    " https://www.googletagmanager.com",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "upgrade-insecure-requests",
])
META = f'<meta http-equiv="Content-Security-Policy" content="{CSP}">'
META_RE = re.compile(r'[ \t]*<meta http-equiv="Content-Security-Policy"[^>]*>\n?')
CHARSET_RE = re.compile(r'([ \t]*)<meta charset="[^"]+">\n', re.I)

# Чужие стили и скрипты — только эти, и только с SRI (кроме Google Fonts: их CSS разный для разных браузеров).
FA_CSS = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css"
FA_SRI = "sha512-iecdLmaskl7CVkqkXNQ/ZH/XLlvWZOJyj7Yy7tcenmpD1ypASozpmT/E0iPtmFIB46ZmdtAc9eNBvH0H/ZpiBw=="
FA_LINK = (f'<link rel="stylesheet" href="{FA_CSS}" integrity="{FA_SRI}" '
           'crossorigin="anonymous" referrerpolicy="no-referrer">')


TW_LINK = '    <link rel="stylesheet" href="tailwind.css">\n'
TW_LINE_RE = re.compile(r'[ \t]*<link rel="stylesheet" href="tailwind\.css">\n')


def pages(site: Path) -> list[Path]:
    return sorted(site.glob("*.html"))


def apply(site: Path) -> list[str]:
    changed = []
    for p in pages(site):
        s = p.read_text(encoding="utf-8")
        t = META_RE.sub("", s)
        m = CHARSET_RE.search(t)
        if not m:
            raise SystemExit(f"ОТКАЗ: {p.name} без <meta charset> — некуда ставить политику")
        t = t[:m.end()] + m.group(1) + META + "\n" + t[m.end():]
        t = re.sub(r'<link rel="stylesheet" href="' + re.escape(FA_CSS) + r'"[^>]*>', FA_LINK, t)
        # tailwind.css — последним в <head>: так же стоял стиль, который вставлял CDN, и классы Tailwind
        # (text-sm у значков) перебивают Font Awesome и стили страницы ровно как раньше (сверено 28.11.2026).
        if TW_LINK.strip() in t:
            t = TW_LINE_RE.sub("", t)
            t = t.replace("</head>", TW_LINK + "</head>", 1)
        if t != s:
            p.write_text(t, encoding="utf-8")
            changed.append(p.name)
    return changed


# Классы, которые стилей не несут вовсе — только метка для скриптов и сторожа ([9] меряет переключатель языков).
HOOK_CLASSES = {"lang-switch"}
SCRIPTS_WITH_MARKUP = ("signin.js", "brand.js", "promo.js", "features-pdf.js", "home.js", "versions-page.js")


def _css_escape(token: str) -> str:
    return re.sub(r"([:./\[\]%#(),!&>+~='\"*@])", r"\\\1", token)


def check_page(name: str, s: str) -> list[str]:
    bad = []
    metas = META_RE.findall(s)
    if len(metas) != 1 or metas[0].strip() != META:
        bad.append(f"{name}: политика CSP не та или не одна (источник — tools/site_security.py)")
    head = s.split("</head>", 1)[0]
    if head.find("Content-Security-Policy") > head.find("<script") >= 0:
        bad.append(f"{name}: <script> раньше политики CSP")
    for m in re.finditer(r"<script\b([^>]*)>(.*?)</script>", s, re.S):
        attrs, body = m.group(1), m.group(2)
        if "application/ld+json" in attrs:
            continue
        src = re.search(r'src="([^"]+)"', attrs)
        if not src:
            if body.strip():
                bad.append(f"{name}: встроенный <script> — политика его не пустит, вынести в файл")
            continue
        if re.match(r"(https?:)?//", src.group(1)):
            bad.append(f"{name}: чужой скрипт {src.group(1)} — класть на сайт")
    plain = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    for tag in re.findall(r"<[a-zA-Z][^>]*>", plain):
        if re.search(r"""\son[a-z]+\s*=""", tag):
            bad.append(f"{name}: обработчик on…= в разметке — политика его не пустит: {tag[:60]}")
            break
    if re.search(r"""(href|src|action)\s*=\s*["']?\s*javascript:""", plain, re.I):
        bad.append(f"{name}: адрес javascript: — политика его не пустит")
    for m in re.finditer(r"<link\b[^>]*>", s):
        tag = m.group(0)
        href = re.search(r'href="([^"]+)"', tag)
        if 'rel="stylesheet"' not in tag or not href or not re.match(r"https?://", href.group(1)):
            continue
        if href.group(1).startswith("https://fonts.googleapis.com/"):
            continue
        if tag != FA_LINK:
            bad.append(f"{name}: чужой стиль не тот или SRI не тот: {href.group(1)} (источник — FA_LINK)")
    if "tailwind.css" in s and not head.rstrip().endswith('<link rel="stylesheet" href="tailwind.css">'):
        bad.append(f"{name}: tailwind.css не последним в <head> — значки и стили страницы лягут иначе")
    for bad_src in ("cdn.tailwindcss.com", "cdn.jsdelivr.net", "emailjs", "tailwind.config ="):
        if bad_src in s:
            bad.append(f"{name}: вернулось «{bad_src}»")
    return bad


def check_classes(name: str, s: str, read, scripts: str = "") -> list[str]:
    """Каждый класс разметки (и разметки, которую рисуют скрипты страницы) обязан иметь правило в стилях,
    которые страница подключает: tailwind.css, свои .css, <style>. Нет правила — tailwind.css не пересобран."""
    css = "".join(re.findall(r"<style>(.*?)</style>", s, re.S))
    for href in re.findall(r'<link rel="stylesheet" href="([^":]+\.css)"', s):
        css += read(href) or ""
    tokens = set()
    for cls in re.findall(r'class="([^"]*)"', s + scripts):
        cls = re.sub(r"\$\{[^}]*\}", " ", cls)  # подстановки шаблона — не классы
        tokens.update(cls.split())
    for args in re.findall(r"classList\.(?:add|toggle|remove|replace)\(([^)]*)\)", scripts + s):
        tokens.update(re.findall(r"""['"]([\w:./\[\]-]+)['"]""", args))
    for val in re.findall(r"""className\s*=\s*["']([^"'$`{}]*)["']""", scripts + s):
        tokens.update(val.split())
    missing = set()
    for t in tokens:
        if not re.fullmatch(r"-?[A-Za-z][\w:./\[\]%-]*", t):  # обрывки шаблона (${a ? "x" : "y"}) — не классы
            continue
        if t.startswith("fa-") or t in ("fa", "fas", "far", "fab") or t in HOOK_CLASSES:
            continue
        if re.search(r"\." + re.escape(_css_escape(t)) + r"(?![\w-])", css):
            continue
        missing.add(t)
    return [f"{name}: нет правила для класса {', '.join(sorted(missing)[:8])} — пересобрать tailwind.css "
            "(sh tools/build-css.sh)"] if missing else []


def _directive(name: str) -> list[str]:
    for d in CSP.split("; "):
        if d.split(" ")[0] == name:
            return d.split(" ")[1:]
    return []


def _allowed(url: str, directive: str) -> bool:
    for src in _directive(directive):
        if src.endswith("/") and url.startswith(src):
            return True
        host = re.match(r"https://([^/]+)", url)
        pat = re.match(r"https://([^/]+)$", src)
        if host and pat and re.fullmatch(re.escape(pat.group(1)).replace(r"\*", r"[^/]+"), host.group(1)):
            return True
    return False


def check_policy_covers(name: str, js: str) -> list[str]:
    """Политика обязана пускать то, что скрипты сайта реально грузят: import с чужого адреса — script-src,
    fetch на чужой адрес — connect-src. Иначе на живом сайте тихо отвалится вход или история версий."""
    bad = []
    for url in re.findall(r"""(?:import\s[^;]*?from\s*|import\(\s*)["'](https://[^"']+)["']""", js):
        if not _allowed(url, "script-src"):
            bad.append(f"{name}: политика не пускает скрипт {url}")
    for url in re.findall(r"""fetch\(\s*[`"'](https://[^`"'/$]+)""", js):
        if not _allowed(url + "/", "connect-src"):
            bad.append(f"{name}: политика не пускает запрос на {url}")
    return bad


def check(site: Path, read=None, names=None) -> list[str]:
    """Строки красного; пустой список — чисто. read(имя) -> текст файла сайта или None (живой сайт или копия)."""
    if read is None:
        def read(n):
            f = site / n
            return f.read_text(encoding="utf-8") if f.is_file() else None
    if names is None:
        names = [p.name for p in pages(site)]
    bad = []
    for n in names:
        s = read(n)
        if s is None:
            bad.append(f"{n}: не читается")
            continue
        bad += check_page(n, s)
        # brand.js рисует баннер только на страницах с data-brand-banner — на остальных его классы не нужны
        own = "".join(read(src) or "" for src in re.findall(r'<script[^>]*src="([^":]+\.js)"', s)
                      if src in SCRIPTS_WITH_MARKUP and (src != "brand.js" or "data-brand-banner" in s))
        bad += check_classes(n, s, read, own)
        mine = "".join(read(src) or "" for src in re.findall(r'<script[^>]*src="([^":]+\.js)"', s))
        bad += check_policy_covers(n, mine)
    return bad


if __name__ == "__main__":
    site = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    print("обновлены:", ", ".join(apply(site)) or "нет")
    red = check(site)
    for r in red:
        print("КРАСНОЕ:", r)
    sys.exit(2 if red else 0)
