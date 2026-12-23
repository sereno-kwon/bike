# -*- coding: utf-8 -*-
"""Translated pages for bike.rubiworkshop.com: /en/, /ja/, /zh/.

한국어 페이지(빌드 결과)를 그대로 읽어 문구만 바꿔 넣습니다. 번역은 data/i18n/<lang>.json 의
{"한국어 문구": "번역"} 사전 하나에서 가져오므로 템플릿과 데이터는 한국어 원본만 관리하면 됩니다.
사전에 없는 문구는 한국어로 남고, tools/build.py 가 빠진 문구를 알려 줍니다.
금액만 있는 문구("39,900,000원부터" 등)는 사전 없이 규칙(money)으로 바꿉니다.
"""
import hashlib
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://bike.rubiworkshop.com"
LANGS = {
    "ko": {"label": "KO", "name": "한국어", "hreflang": "ko", "html": "ko", "og": "ko_KR", "ld": "ko-KR"},
    "en": {"label": "EN", "name": "English", "hreflang": "en", "html": "en", "og": "en_US", "ld": "en"},
    "ja": {"label": "JA", "name": "日本語", "hreflang": "ja", "html": "ja", "og": "ja_JP", "ld": "ja"},
    "zh": {"label": "ZH", "name": "简体中文", "hreflang": "zh-Hans", "html": "zh-Hans", "og": "zh_CN", "ld": "zh-Hans"},
}
MENU = {"ko": "언어 선택", "en": "Language", "ja": "言語", "zh": "选择语言"}
HANGUL = re.compile("[가-힣]")
INLINE = r"</?(?:sup|br|em|strong)\b[^<>]*>"
# comment | script | style | block-level tag | run of text with simple inline tags
TOKEN = re.compile(rf"(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>)|((?:{INLINE}|[^<])+)|(<[^>]*>)", re.S)
ATTR = re.compile(r'\b(alt|content|aria-label|title|data-zt|data-zs|data-zalt)="([^"]*)"')


def load(lang):
    f = ROOT / "data/i18n" / f"{lang}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


BRANDS = {"바스티온": ("Bastion", "バスティオン"), "팔리": ("Parlee", "パーリー"), "츠바사": ("Tsubasa", "ツバサ"),
          "몰튼": ("Moulton", "モールトン"), "크러스트": ("Crust", "クラスト"), "설리": ("Surly", "サーリー"),
          "벨로오렌지": ("Velo Orange", "ヴェロオレンジ")}
# 되풀이되는 문형. (정규식, 영어, 일본어, 중국어), 괄호로 잡은 부분은 다시 번역됩니다.
PATTERNS = [(re.compile(r), dict(en=en, ja=ja, zh=zh)) for r, en, ja, zh in [
    (r"(.+) 라이프스타일", "{0} on the road", "{0}のライフスタイル写真", "{0} 生活场景"),
    (r"(.+) 측면", "Side view of the {0}", "{0}の側面", "{0} 侧面"),
    (r"모든 (.+)에 포함됩니다", "Included with every {0}", "すべての{0}に含まれます", "每辆 {0} 均包含"),
    (r"숫자로 보는 (.+)", "{0} in numbers", "数字で見る{0}", "用数字看 {0}"),
    (r"([가-힣 ]+): (.+)", "{0}: {1}", "{0}: {1}", "{0}: {1}"),
    (r"프레임 소재는 (.+)\.", "Frame material: {0}.", "フレーム素材は{0}。", "车架材质为 {0}。"),
    (r"프론트 (.+), 리어 (.+)", "Front: {0}. Rear: {1}", "フロント {0}、リア {1}", "前避震为{0}，后避震为 {1}"),
    (r"결합 방식은 (.+)\.", "Joined by {0}.", "結合方式は{0}。", "连接方式为{0}。"),
    (r"([^().]+)\(([^()가-힣]+)\)\.", "{1}.", "{0}（{1}）。", "{1}。"),
    (r"(\d+)\. (.+)", "{0}. {1}", "{0}. {1}", "{0}. {1}"),
    (r"([^,]*[가-힣][^,]*) (\d)", "{0} {1}", "{0} {1}", "{0} {1}"),
]]


def money(s, lang):
    """금액만 있는 문구("39,900,000원부터", "프레임셋 2,470,000원부터"). 아니면 None."""
    m = re.fullmatch(r"(프레임셋 |완성차 )?([\d,]+)(만)? ?원(부터)?((?:<sup>.*?</sup>)?)", s)
    if not m:
        return None
    n = int(m[2].replace(",", "")) * (10000 if m[3] else 1)
    v = f"{n:,}"
    pre = {"프레임셋 ": ("Frameset", "フレームセット ", "车架组 "), "완성차 ": ("Complete bike", "完成車 ", "整车 "), None: ("", "", "")}[m[1]]
    if lang == "en":
        frm = "from KRW " if m[4] else "KRW "
        return (f"{pre[0]} {frm}{v}" if pre[0] else frm[0].upper() + frm[1:] + v) + m[5]
    if lang == "ja":
        return f"{pre[1]}{v}ウォン" + ("から" if m[4] else "") + m[5]
    return f"{pre[2]}{v}韩元" + ("起" if m[4] else "") + m[5]


class Translator:
    def __init__(self, lang, table):
        self.lang, self.table, self.missing = lang, table, []

    def find(self, s):
        """번역을 찾습니다: 사전 → 금액 → 문형 → 브랜드 + 모델명 → "|", 문장, 쉼표 단위. 없으면 None."""
        if not HANGUL.search(s):
            return s
        if s in self.table:
            return self.table[s]
        t = money(s, self.lang)
        if t is not None:
            return t
        if " | " in s:
            parts = [self.find(x) for x in s.split(" | ")]
            if None not in parts:
                return " | ".join(x for i, x in enumerate(parts) if x not in parts[:i])
        parts = self.sentences(s)
        if len(parts) > 1:
            done = [self.find(x) for x in parts]
            return None if None in done else self.join(done)
        for rx, out in PATTERNS:
            m = rx.fullmatch(s)
            if m:
                got = [self.find(g) for g in m.groups()]
                if None not in got:
                    return out[self.lang].format(*got)
        brand, _, rest = s.partition(" ")
        if brand in BRANDS and rest:
            r = self.find(rest)
            if r is not None:
                return f"{BRANDS[brand][self.lang == 'ja']} {r}"
        if ", " in s:
            for i in [m.start() for m in re.finditer(", ", s)]:
                left, right = self.find(s[:i]), self.find(s[i + 2:])
                if left is not None and right is not None:
                    return left + {"en": ", ", "ja": "、", "zh": "、"}[self.lang] + right
        return None

    @staticmethod
    def sentences(s):
        return [x for x in re.split(r"(?<=[가-힣)\]\"'”’A-Za-z][.?!])\s+(?=\S)", s) if x]

    def join(self, parts):
        out = parts[0]
        for x in parts[1:]:
            out += ("" if self.lang != "en" and out[-1] in "。！？」』" else " ") + x
        return out

    def __call__(self, s):
        """s: 공백을 정리한 한국어 문구(HTML 엔티티는 그대로)."""
        t = self.find(s)
        if t is not None:
            return t
        for x in self.sentences(s):
            if self.find(x) is None and x not in self.missing:
                self.missing.append(x)
        return s

    def text(self, raw):
        core = raw.strip()
        if not HANGUL.search(core):
            return raw
        i = raw.index(core)
        return raw[:i] + self(re.sub(r"\s+", " ", core)) + raw[i + len(core):]

    def attrs(self, tag):
        def sub(m):
            v = html.unescape(m[2])
            return f'{m[1]}="{html.escape(self(v), quote=True)}"' if HANGUL.search(v) else m[0]
        return ATTR.sub(sub, tag)

    def ld(self, node):
        if isinstance(node, dict):
            out = {k: self.ld(v) for k, v in node.items()}
            if out.get("alternateName") and out["alternateName"] == out.get("name"):
                del out["alternateName"]
            return out
        if isinstance(node, list):
            return [self.ld(v) for v in node]
        if isinstance(node, str):
            if node == "ko-KR":
                return LANGS[self.lang]["ld"]
            node = localize_url(node, self.lang)
            # FAQ 답변 등은 본문과 같은 문구를 씁니다
            return self(node)
        return node


def localize_url(u, lang):
    """이 사이트의 페이지 주소만 언어 주소로 바꿉니다(이미지, assets 제외)."""
    base = SITE if u.startswith(SITE + "/") else ""
    path = u[len(base):]
    if not path.startswith("/") or path.startswith("//") or re.match(r"/(images|assets)/", path):
        return u
    if re.match(r"/[^#?]*\.\w+$", path):
        return u
    return f"{base}/{lang}{path}"


def url_for(lang, path):
    return path if lang == "ko" else f"/{lang}{path}"


def asset(path):
    return f"{path}?v={hashlib.sha1((ROOT / path.lstrip('/')).read_bytes()).hexdigest()[:8]}"


def switcher(lang, path):
    items = "".join(
        f'<a href="{url_for(k, path)}" lang="{v["html"]}" hreflang="{v["hreflang"]}" data-lang="{k}"'
        f'{" aria-current=\"true\"" if k == lang else ""}>{v["name"]}</a>' for k, v in LANGS.items())
    return (f'<!-- build:lang --><details class="lang"><summary aria-label="{MENU[lang]}">{LANGS[lang]["label"]}</summary>'
            f'<div class="lang-menu">{items}</div></details><!-- /build:lang -->')


def alternates(path):
    rows = [f'<link rel="alternate" hreflang="{v["hreflang"]}" href="{SITE}{url_for(k, path)}">' for k, v in LANGS.items()]
    rows.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}{path}">')
    return "<!-- build:alternate -->\n" + "\n".join(rows) + "\n<!-- /build:alternate -->"


def decorate(doc, path, lang="ko"):
    """언어 선택 메뉴, hreflang, 바뀐 css/js가 바로 보이도록 하는 주소 표시. 여러 번 실행해도 결과가 같습니다."""
    doc = re.sub(r"\s*<!-- build:lang -->.*?<!-- /build:lang -->", "", doc, flags=re.S)
    doc = re.sub(r"\n<!-- build:alternate -->.*?<!-- /build:alternate -->", "", doc, flags=re.S)
    doc = re.sub(r'(<nav class="gnav-top".*?)(\s*</nav>)', lambda m: m[1] + "\n      " + switcher(lang, path) + m[2], doc, count=1, flags=re.S)
    doc = re.sub(r'(<link rel="canonical"[^>]*>)', lambda m: m[1] + "\n" + alternates(path), doc, count=1)
    return re.sub(r"/assets/site\.(css|js)(\?v=\w+)?(?=\")", lambda m: asset(f"/assets/site.{m[1]}"), doc)


def drop_repeats(doc):
    """이름 아래 한글 표기 줄이 번역 후 같은 말이 되면(Archetype / Archetype) 지웁니다."""
    norm = lambda s: re.sub(r"[\W_]+", "", html.unescape(s)).lower()

    def sub(m):
        return m[1] if norm(m[2]) == norm(m[3]) else m[0]
    doc = re.sub(r'(>([^<>]+))<span class="sub"[^>]*>([^<>]*)</span>', sub, doc)
    doc = re.sub(r'(<h1>([^<>]+)</h1>)\s*<p class="sub">([^<>]*)</p>', sub, doc)
    return re.sub(r'(>([^<>]+)</a>(?:\s*<b>[^<>]*</b>)?)<span class="ko">([^<>]*)</span>', sub, doc)


def translate(doc, path, tr):
    """한국어 페이지 doc(decorate 전후 모두 가능)을 tr.lang 페이지로 바꿉니다."""
    lang = tr.lang
    doc = re.sub(r"\s*<!-- build:lang -->.*?<!-- /build:lang -->", "", doc, flags=re.S)
    if lang == "en":  # 400만원 → 4 million KRW
        doc = re.sub(r'(<div class="big">)(\d+)<small>만원</small>', lambda m: m[1] + (f"{int(m[2]) / 100:g}<small>million KRW</small>" if int(m[2]) >= 100 else f"{int(m[2]) * 10000:,}<small>KRW</small>"), doc)

    def tok(m):
        special, text, tag = m[1], m[2], m[3]
        if special:
            if special.startswith("<!--"):
                return "" if HANGUL.search(special) else special
            j = re.fullmatch(r'(<script type="application/ld\+json">\s*)(.*?)(\s*</script>)', special, re.S)
            return j[1] + json.dumps(tr.ld(json.loads(j[2])), ensure_ascii=False, indent=1) + j[3] if j else special
        if text:
            return tr.text(text)
        tag = tr.attrs(tag)
        if not tag.startswith("<link") or 'rel="canonical"' in tag:
            tag = re.sub(r'\bhref="([^"]*)"', lambda h: f'href="{localize_url(h[1], lang)}"', tag)
        if 'property="og:url"' in tag:
            tag = re.sub(r'content="([^"]*)"', lambda h: f'content="{localize_url(h[1], lang)}"', tag)
        return tag

    doc = TOKEN.sub(tok, doc)
    doc = re.sub(r"\n\s*(?=\n)", "\n", doc)
    doc = doc.replace('<html lang="ko">', f'<html lang="{LANGS[lang]["html"]}">', 1).replace('content="ko_KR"', f'content="{LANGS[lang]["og"]}"', 1)
    return decorate(drop_repeats(doc), path, lang)
