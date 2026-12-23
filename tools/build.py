#!/usr/bin/env python3
"""bike.rubiworkshop.com builder.

data/models.json 하나를 원본으로 삼아 아래를 다시 씁니다.
  - index.html 의 <!-- build:filters --> ... <!-- /build:filters --> 브랜드 필터
  - index.html 의 <!-- build:lineup --> ... <!-- /build:lineup --> 브랜드별 모델 목록
  - index.html 의 <!-- build:itemlist --> ... <!-- /build:itemlist --> 구조화 데이터(ItemList)
  - sitemap.xml (루트 + page: true 인 모델 상세 페이지)

  - <slug>/index.html (data/pages/<slug>.json 이 있는 모델마다, tools/model_page.py 템플릿)
  - 404.html 의 모델 주소 목록
  - en/, ja/, zh/ 아래 같은 구조의 번역 페이지 (data/i18n/<lang>.json, tools/i18n.py)
  - promotion/index.html, index.html 의 <!-- build:promo --> 안내 띠 (data/promotion.json, tools/promotion_page.py)

사용법: python3 tools/build.py          # 다시 쓰기
        python3 tools/build.py --check  # 바뀔 내용이 있으면 실패 (CI 용)
"""
import datetime
import html
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import i18n  # noqa: E402
import model_page  # noqa: E402
import promotion_page  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://bike.rubiworkshop.com"


def esc(s):
    return html.escape(str(s), quote=True)


def is_external(url):
    return url.startswith("http")


def model_li(m):
    url = m["url"]
    ext = ' target="_blank" rel="noopener"' if is_external(url) else ""
    cats = " · ".join(esc(c) for c in m.get("cat", []))
    badge = f' <b>{esc(m["badge"])}</b>' if m.get("badge") else ""
    ko = f'<span class="sub">{esc(m["ko"])}</span>' if m.get("ko") else ""
    page = ""
    return (
        f'<li><a href="{esc(url)}"{ext} data-model="{esc(m["slug"])}">'
        f'<span class="cat">{cats}{badge}</span>'
        f'<h3>{esc(m["name"])}{ko}</h3>'
        f'<p>{esc(m["summary"])}</p>'
        f'<span class="price">{esc(m["price"])}{page}</span>'
        f"</a></li>"
    )


def brand_section(b):
    n = len(b["models"])
    count = f"{n} Model" + ("s" if n > 1 else "")
    if b.get("link"):
        ext = ' target="_blank" rel="noopener"' if is_external(b["link"]) else ""
        acts = f'<div class="acts"><a class="btn" href="{esc(b['link'])}"{ext}>{esc(b['linkLabel'])}</a></div>'
    else:
        acts = ""
    if b.get("image"):
        plate = (
            f'<figure class="plate"><img src="{esc(b["image"])}" alt="{esc(b["imageAlt"])}" '
            f'loading="lazy" decoding="async" referrerpolicy="no-referrer"></figure>'
        )
    else:
        plate = ""
    tag = f'<span class="tag">{esc(b["tag"])}</span>' if b.get("tag") else ""
    items = "\n        ".join(model_li(m) for m in b["models"])
    return f"""<section id="{esc(b['id'])}" class="brand" aria-labelledby="h-{esc(b['id'])}">
    <div class="wrap">
      <div class="brand-head{'' if b.get('image') else ' noimg'}">
        <div>
          <h2 class="title" id="h-{esc(b['id'])}">{esc(b['name'])}<span class="sub">{esc(b['ko'])}</span></h2>
          <p class="count">{count}</p>
          <p class="desc">{esc(b['desc'])}</p>
          {tag}
          {acts}
        </div>
        {plate}
      </div>
      <ul class="models">
        {items}
      </ul>
    </div>
  </section>"""


def filters(brands):
    total = sum(len(b["models"]) for b in brands)
    out = [f'<a href="#lineup" aria-current="true">All <span>{total}</span></a>']
    for b in brands:
        out.append(f'<a href="#{esc(b["id"])}">{esc(b["filter"])} <span>{len(b["models"])}</span></a>')
    return "\n        ".join(out)


def itemlist(brands):
    items, pos = [], 1
    for b in brands:
        for m in b["models"]:
            url = m["url"] if is_external(m["url"]) else SITE + m["url"]
            items.append({"@type": "ListItem", "position": pos, "url": url,
                          "name": f'{b["filter"]} {m["name"]}'})
            pos += 1
    data = {"@context": "https://schema.org", "@type": "ItemList",
            "name": "루비워크샵 상담 가능 자전거", "numberOfItems": len(items), "itemListElement": items}
    return '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, indent=1) + "\n</script>"


def replace_block(text, name, body):
    pat = re.compile(rf"(<!-- build:{name} -->)(.*?)(<!-- /build:{name} -->)", re.S)
    if not pat.search(text):
        sys.exit(f"index.html 에 build:{name} 표시가 없습니다")
    return pat.sub(lambda m: m.group(1) + "\n" + body + "\n" + m.group(3), text)


def sitemap(brands, today, promo=None):
    paths = ["/"]
    if promo and promo.get("active"):
        paths.append("/promotion/")
    for b in brands:
        for m in b["models"]:
            if m.get("page"):
                paths.append(m["url"])

    def row(lang, path):
        alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{v["hreflang"]}" href="{SITE}{i18n.url_for(k, path)}"/>'
                      for k, v in i18n.LANGS.items())
        alt += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{path}"/>'
        return f"  <url>\n    <loc>{SITE}{i18n.url_for(lang, path)}</loc>{alt}\n    <lastmod>{today}</lastmod>\n  </url>"

    rows = "\n".join(row(lang, path) for lang in i18n.LANGS for path in paths)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + rows + "\n</urlset>\n")


def translate_all(outputs):
    """한국어 페이지마다 언어 메뉴와 hreflang을 넣고, 같은 내용의 /en/, /ja/, /zh/ 페이지를 만듭니다."""
    missing = {}
    for f, doc in list(outputs.items()):
        rel = f.parent.relative_to(ROOT).as_posix()
        path = "/" if rel == "." else f"/{rel}/"
        outputs[f] = i18n.decorate(doc, path)
        for lang in i18n.LANGS:
            if lang == "ko":
                continue
            tr = i18n.Translator(lang, TABLES.setdefault(lang, i18n.load(lang)))
            outputs[ROOT / lang / path.strip("/") / "index.html"] = i18n.translate(doc, path, tr)
            for s in tr.missing:
                missing.setdefault(s, []).append(lang)
    return missing


TABLES = {}


def load_pages():
    pages = {}
    for f in sorted((ROOT / "data/pages").glob("*.json")):
        pages[f.stem] = json.loads(f.read_text(encoding="utf-8"))
    return pages


def link_models(brands, pages):
    """A model with data/pages/<slug>.json gets its own page on this site."""
    for b in brands:
        for m in b["models"]:
            if m["slug"] in pages:
                m["url"] = f"/{m['slug']}/"
                m["page"] = True


def more_items(p, brands, pages):
    flat = [(b, m) for b in brands for m in b["models"]]
    same = [(b, m) for b, m in flat if b["id"] == p["brand"] and m["slug"] != p["slug"]]
    others = [(b, m) for b, m in flat if b["id"] != p["brand"]]
    # other brands: start right after this brand in the lineup so neighbours differ per brand
    ids = [b["id"] for b in brands]
    start = ids.index(p["brand"]) if p["brand"] in ids else 0
    others.sort(key=lambda bm: (ids.index(bm[0]["id"]) - start - 1) % len(ids))
    picks = p.get("more", {}).get("slugs")
    if picks:  # data/pages/<slug>.json 의 more.slugs 로 카드 순서를 직접 지정
        pool = {m["slug"]: (b, m) for b, m in flat}
        same, others = [pool[s] for s in picks if s in pool], []
    out = []
    for b, m in same + others:
        q = pages.get(m["slug"])
        if not q:
            continue
        card = q.get("card", {}).get("img") or q["hero"]["img"]
        out.append({"href": f"/{m['slug']}/", "img": card, "eyebrow": f"{b['filter']} · {q['category']}",
                    "t": q["name"], "p": m["summary"]})
        if len(out) == 3:
            break
    return out


def main():
    check = "--check" in sys.argv
    data = json.loads((ROOT / "data/models.json").read_text(encoding="utf-8"))
    brands = data["brands"]
    pages = load_pages()
    link_models(brands, pages)

    promo_path = ROOT / "data/promotion.json"
    promo = json.loads(promo_path.read_text(encoding="utf-8")) if promo_path.exists() else None

    outputs = {}
    if promo:
        outputs[ROOT / "promotion" / "index.html"] = promotion_page.render(promo)
    for slug, p in pages.items():
        outputs[ROOT / slug / "index.html"] = model_page.render(p, more_items(p, brands, pages))

    index_path = ROOT / "index.html"
    old_index = index_path.read_text(encoding="utf-8")
    new_index = replace_block(old_index, "filters", "        " + filters(brands) + "\n        ")
    new_index = replace_block(new_index, "lineup", "  " + "\n\n  ".join(brand_section(b) for b in brands) + "\n  ")
    new_index = replace_block(new_index, "itemlist", itemlist(brands))
    new_index = replace_block(new_index, "promo", "  " + (promotion_page.band_for_index(promo) if promo else "") + "\n  ")
    outputs[index_path] = new_index
    missing = translate_all(outputs)

    p404 = ROOT / "404.html"
    old404 = p404.read_text(encoding="utf-8")
    extra = ["promotion"] if promo else []
    lst = ", ".join(f"'/{s}'" for s in sorted(list(pages) + extra))
    outputs[p404] = re.sub(r"var pages = \[[^\]]*\];", f"var pages = [{lst}];", old404)

    sm_path = ROOT / "sitemap.xml"
    old_sm = sm_path.read_text(encoding="utf-8") if sm_path.exists() else ""
    m = re.search(r"<lastmod>([\d-]+)</lastmod>", old_sm)
    keep = m.group(1) if m else datetime.date.today().isoformat()
    changed = any((not f.exists()) or f.read_text(encoding="utf-8") != t for f, t in outputs.items())
    new_sm = sitemap(brands, keep, promo)
    if changed or new_sm != old_sm:
        new_sm = sitemap(brands, datetime.date.today().isoformat(), promo)
    outputs[sm_path] = new_sm

    if missing:
        print(f"번역이 없는 문구 {len(missing)}개 (해당 언어 페이지에 한국어로 남습니다. data/i18n/ 에 추가하세요):")
        for text, langs in missing.items():
            print(f"  [{', '.join(langs)}] {text}")

    stale = [f for f, t in outputs.items() if (not f.exists()) or f.read_text(encoding="utf-8") != t]
    if check:
        if stale:
            sys.exit("다시 빌드가 필요합니다: " + ", ".join(str(f.relative_to(ROOT)) for f in stale))
        print("ok")
        return
    for f in stale:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(outputs[f], encoding="utf-8")
    n = sum(len(b["models"]) for b in brands)
    print(f"built: {len(brands)} brands, {n} models, {len(pages)} model pages, {len(stale)} files written")


if __name__ == "__main__":
    main()
