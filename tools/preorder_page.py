# -*- coding: utf-8 -*-
"""Pre-order page for bike.rubiworkshop.com/pre-order/.

Rendered from data/preorder.json by tools/build.py. Same section order as the monthly promotion
page (tools/promotion_page.py): hero, highlight model, focus models, credit table for every
pre-order model, then the credit explained, how it works, eligible brands, build examples, terms,
FAQ and contact.

The benefit is a pre-order credit: order an upcoming frameset before it arrives and get a credit
for the eligible-brand parts bought on the same order. Only the models, credits, arrival months and
period change. The credit text, terms and FAQ live here because they stay the same.
This page is for customers who buy at Rubi Workshop. Rubi Supply dealers are not part of it.
"""
import json

from model_page import CONSULT, GA_ID, SITE, STORE, a, btn, img
from promotion_page import man, won

SLUG = "pre-order"
URL = f"{SITE}/{SLUG}/"
CREDIT = "프리오더 크레딧"


# ---------------------------------------------------------------- data helpers

def resolve(p):
    """Copy each model's credit, arrival month and page flag onto the highlight and focus cards."""
    by_slug = {m["slug"]: m for m in p["models"]}
    for m in [p["highlight"]] + p.get("focus", []):
        src = by_slug[m["slug"]]
        m["credit"] = src["credit"]
        m["eta"] = src.get("eta", "")
        m["page"] = src.get("page", False)
        m.setdefault("eta", src.get("eta", ""))
    return p


def max_credit(p):
    return max(m["credit"] for m in p["models"])


def brand_names(p, n=5):
    return ", ".join(b["ko"] for b in p["brands"][:n])


def href(m):
    if m.get("href"):
        return a(m["href"])
    return f"/{a(m['slug'])}/" if m.get("page") else CONSULT


def soon_plate(m, lazy=True, cls="plate"):
    """Model photo, or a plain plate with the arrival month while there is no photo yet."""
    if m.get("img"):
        return f'<figure class="{cls}">{img(m["img"], lazy)}</figure>'
    eta = f'<span class="eta">{m["eta"]} 입고 예정</span>' if m.get("eta") else ""
    return (f'<figure class="{cls} soon" role="img" aria-label="{a(m["ko"])} 사진 준비 중">'
            f'<span class="nm">{m["brand"]} {m["name"]}</span>{eta}</figure>')


# ---------------------------------------------------------------- fixed copy

TERMS = [
    "프리오더 기간({period})에 주문을 확정하신 경우에 적용됩니다.",
    "프리오더 크레딧은 모델마다 정해진 금액이며, 모델별 프리오더 크레딧 표에서 확인하실 수 있습니다.",
    "크레딧은 프리오더 주문서에 프레임셋과 함께 담아 구매하시는 대상 브랜드 부품에만 사용하실 수 있습니다. 주문을 확정하신 뒤 따로 더하시는 구매에는 사용하실 수 없습니다.",
    "대상 브랜드 부품의 정가에서 차감됩니다. 공임, 다른 브랜드 부품, 의류와 용품에는 사용하실 수 없습니다.",
    "프레임셋 1대당 1회, 주문을 확정할 때 한 번에 사용하며 남은 금액은 소멸합니다. 현금 환급, 적립금 전환, 다음 구매로의 이월은 되지 않습니다.",
    "크레딧을 넘는 금액은 정상가로 결제하시면 됩니다.",
    "루비워크샵(반포 쇼룸, 전화, 카카오톡 상담)에서 구매하시는 경우에만 적용되며, 다른 판매점에서 구매하신 자전거는 대상이 아닙니다.",
    "월별 프로모션의 빌드 크레딧을 포함해 다른 할인이나 프로모션과 중복 적용되지 않습니다.",
    "입고 예정 시기는 제조사 생산과 운송 일정에 따라 바뀔 수 있으며, 바뀌면 바로 알려드립니다.",
    "입고 물량은 주문을 확정하신 순서대로 배정합니다.",
    "입고 전에 주문을 취소하시면 결제하신 금액을 전액 환불해 드리며, 크레딧으로 함께 주문하신 부품도 함께 취소됩니다.",
    "입고 시점에 사양과 컬러, 사이즈 구성이 일부 바뀔 수 있습니다. 바뀌면 출고 전에 먼저 안내해 드립니다.",
    "프리오더 수량이 첫 입고 물량에 이르면 기간 중에 일찍 마감될 수 있습니다.",
]

FAQ = [
    ("크레딧 금액은 어떻게 정해지나요?",
     "모델마다 정해진 금액입니다. 프리오더 모델 섹션의 모델별 프리오더 크레딧 표에서 확인하실 수 있습니다."),
    ("프리오더 크레딧은 할인과 무엇이 다른가요?",
     "프레임셋 가격은 그대로이고, 크레딧 금액만큼 함께 주문하시는 대상 브랜드 부품을 더 좋은 것으로 고르실 수 있습니다. 견적서에는 부품이 정가로 적히고, 아래에 프리오더 크레딧이 따로 차감되어 받으시는 혜택이 그대로 보입니다."),
    ("실물을 보지 않고 주문해도 괜찮을까요?",
     "지오메트리표와 지금 타시는 자전거의 치수를 바탕으로 사이즈를 함께 정해 드립니다. 입고 시점에 사양이 바뀌면 출고 전에 먼저 알려드리고, 입고 전에는 언제든 취소하실 수 있습니다."),
    ("나중에 부품을 더하면 크레딧을 쓸 수 있나요?",
     "크레딧은 프리오더를 확정하실 때 프레임셋과 함께 주문하시는 부품에만 적용됩니다. 그 뒤에 더하시는 부품은 정상가로 구성해 드립니다. 상담에서 크레딧에 맞춰 구성을 함께 정해 드리니 걱정하지 않으셔도 됩니다."),
    ("크레딧보다 비싼 부품을 고르고 싶어요.",
     "크레딧을 넘는 금액만 정상가로 더하시면 됩니다. 휠 업그레이드처럼 크레딧을 보태 한 단계 위로 올라가는 구성도 많이 고르십니다."),
    ("입고가 늦어지면 어떻게 되나요?",
     "제조사 일정이 바뀌면 바로 알려드립니다. 기다리기 어려우시면 입고 전에 취소하실 수 있고, 결제하신 금액은 전액 환불해 드립니다."),
    ("월별 프로모션과 함께 받을 수 있나요?",
     "프리오더 크레딧과 월별 프로모션의 빌드 크레딧은 중복 적용되지 않습니다. 두 혜택이 겹치는 모델이라면 더 유리한 쪽으로 안내해 드립니다."),
    ("서울이 아닌 지역에서도 받을 수 있나요?",
     "전화와 카카오톡 상담으로 프리오더를 확정하셔도 같은 혜택이 적용됩니다."),
    ("다른 판매점에서 사도 같은 혜택이 있나요?",
     "프리오더 크레딧은 루비워크샵에서 직접 구매하시는 경우에만 적용됩니다."),
]


def steps(p):
    return [
        ("프리오더 신청", "신청서나 전화, 카카오톡으로 관심 모델을 알려주세요. 입고 예정 시기와 사양, 컬러를 먼저 안내해 드립니다."),
        ("사이즈, 사양 확정", "지오메트리와 타실 길에 맞춰 사이즈와 컬러, 사양을 정합니다. 이때 그 모델의 프리오더 크레딧 금액이 정해집니다."),
        ("함께 살 부품 고르기", "대상 브랜드 부품 가운데 프레임셋과 함께 주문하실 부품을 고르시면 크레딧이 차감됩니다. 구성 예를 참고하셔도 좋습니다.",
         ("https://rubiworkshop.com/lookbook", "루비워크샵 룩북 보기")),
        ("주문 확정", p["payment"]),
        ("입고, 빌드, 출고", "입고되면 바로 연락드리고, 루비워크샵에서 조립과 점검, 최종 피팅을 마친 뒤 자전거를 인도합니다."),
    ]


def step_link(s):
    if len(s) < 3:
        return ""
    h, label = s[2]
    return f'<a class="link" href="{h}" data-ga="preorder-lookbook">{label}</a>'


TABS = [("overview", "개요"), ("models", "프리오더 모델"), ("credit", "프리오더 크레딧"), ("how", "주문 방법"),
        ("brands", "대상 브랜드"), ("examples", "구성 예"), ("terms", "유의사항"), ("faq", "자주 묻는 질문")]


# ---------------------------------------------------------------- sections

def sec_hero(p):
    h = p["hero"]
    return f"""<section id="overview" class="hero">
    <figure class="plate">{img(h["img"], lazy=False)}</figure>
    <div class="wrap hero-body">
      <div>
        <p class="eyebrow badge">Pre-order <b>{len(p["models"])} Model{"s" if len(p["models"]) > 1 else ""}</b></p>
        <h1>{h["title"]}<span class="sub">{h["sub"]}</span></h1>
        <p class="price">{CREDIT} 최대 {won(max_credit(p))}<small>{p["period"]}</small></p>
      </div>
      <div>
        <p class="desc">{h["desc"]}</p>
        <div class="acts">
          {btn("프리오더 상담 신청", CONSULT, solid=True, consult=True)}
          {btn("프리오더 모델 보기", "#models")}
        </div>
      </div>
    </div>
  </section>"""


def sec_band(p):
    return """<div class="band">
    <div class="wrap">
      <p>먼저 기다려 주시는 분께, 부품은 한 단계 위로. 입고 예정 프레임셋을 먼저 주문하시는 분께 드리는 루비워크샵 프리오더 혜택입니다.</p>
      <a class="link" href="#credit">프리오더 크레딧 알아보기</a>
    </div>
  </div>"""


def go_text(m):
    if m.get("go"):
        return m["go"]
    return "모델 페이지 보기" if m.get("page") else "프리오더 상담 신청"


def card_attrs(m, ga, cls="card"):
    dc = "" if m.get("page") or m.get("href") else " data-consult"
    return f'class="{cls}" href="{href(m)}" data-ga="{ga}"{dc}'


def model_card(m):
    eta = f'<p class="credit"><span>입고 예정</span>{m["eta"]}</p>' if m.get("eta") else ""
    return f"""<a {card_attrs(m, "preorder-" + a(m["slug"]))}>
        {soon_plate(m)}
        <p class="eyebrow">{m["brand"]}</p>
        <h3>{m["name"]}<span class="sub" style="font-size:inherit">{m["ko"]}</span></h3>
        <p>{m["desc"]}</p>
        <p class="credit"><span>{CREDIT}</span>{won(m["credit"])}</p>
        {eta}
        <span class="go">{go_text(m)}</span>
      </a>"""


def sec_models(p):
    hl = p["highlight"]
    focus = ""
    if p.get("focus"):
        cards = "\n      ".join(model_card(m) for m in p["focus"])
        focus = f"""
    <div class="hd" style="margin-top:96px">
      <p class="eyebrow">Also Coming</p>
      <h2 class="title">Also Coming<span class="sub">함께 프리오더를 받는 모델</span></h2>
    </div>
    <div class="cards{" two" if len(p["focus"]) == 2 else ""}">
      {cards}
    </div>
"""
    rows = []
    for m in p["models"]:
        tier = f' <b>{a(m["tier"])}</b>' if m.get("tier") else ""
        name = f'<a href="/{a(m["slug"])}/">{m["name"]}</a>' if m.get("page") else m["name"]
        rows.append(
            f'<tr><th scope="row">{name}{tier}<span class="ko">{m["ko"]}</span></th>'
            f'<td>{m["price"]}</td><td>{m.get("eta") or "추후 안내"}</td><td class="c">{won(m["credit"])}</td></tr>')
    rows = "\n          ".join(rows)
    eta = f'<p class="hl-eta">{hl["eta"]} 입고 예정</p>' if hl.get("eta") else ""
    return f"""<section id="models" class="wrap sec">
    <div class="hd">
      <p class="eyebrow">Pre-order Highlight</p>
      <h2 class="title">{hl["brand"]} {hl["name"]}<span class="sub">프리오더 하이라이트 모델, {hl["ko"]}</span></h2>
    </div>
    <a {card_attrs(hl, "preorder-highlight", "card promo-hl")}>
      {soon_plate(hl, lazy=False)}
      <div>
        <p class="desc">{hl["desc"]}</p>
        <div class="num"><div class="k">{CREDIT}</div><div class="big">{hl["credit"] // 10000}<small>만원</small></div></div>
        {eta}
        <span class="go">{go_text(hl)}</span>
      </div>
    </a>
{focus}
    <div class="hd" style="margin-top:96px">
      <p class="eyebrow">All Pre-order Models</p>
      <h2 class="title">모델별 프리오더 크레딧<span class="sub">{p["period"]}</span></h2>
    </div>
    <div class="geo promo-table preorder-table">
      <table>
        <thead><tr><th scope="col">모델</th><th scope="col">가격</th><th scope="col">입고 예정</th><th scope="col">{CREDIT}</th></tr></thead>
        <tbody>
          {rows}
        </tbody>
      </table>
    </div>
    <p class="gnote">가격과 입고 예정 시기는 제조사 일정에 따라 바뀔 수 있으며, 확정되는 대로 이 표에 반영합니다.</p>
  </section>"""


def sec_spotlight(p):
    """Optional section on the main pre-order model: photos, what changed, specs."""
    sp = p.get("spotlight")
    if not sp:
        return ""
    imgs = "".join(f'<figure class="plate">{img(i)}</figure>' for i in sp.get("images", []))
    changes = "\n        ".join(
        f'<div class="pkg"><p class="eyebrow">{c["eyebrow"]}</p><h3>{c["t"]}</h3><p>{c["p"]}</p></div>' for c in sp["changes"])
    rows = "".join(f"<div><dt>{r[0]}</dt><dd>{r[1]}</dd></div>" for r in sp["specs"])
    src = sp.get("source")
    src = f'<a class="link" href="{a(src["href"])}" target="_blank" rel="noopener">{src["label"]}</a>' if src else ""
    return f"""<section id="{a(sp["id"])}" class="tint">
    <div class="wrap sec">
      <div class="statement" style="align-items:start">
        <div class="hd" style="margin:0">
          <p class="eyebrow">{sp["eyebrow"]}</p>
          <h2 class="title">{sp["title"]}<span class="sub">{sp["sub"]}</span></h2>
        </div>
        <div>
          <p class="desc">{sp["lede"]}</p>
        </div>
      </div>
      <div class="spot-imgs">{imgs}</div>
      <div class="pkgs four" style="margin-top:64px">
        {changes}
      </div>
      <div class="specs-grid one" style="margin-top:64px">
        <div>
          <h3 class="spec-h">주요 사양</h3>
          <dl class="spec">{rows}</dl>
          <p class="gnote">{sp.get("note", "")}</p>
          {src}
        </div>
      </div>
      <div class="acts" style="margin-top:36px">
        {btn("프리오더 상담 신청", CONSULT, solid=True, consult=True)}
      </div>
    </div>
  </section>"""


def sec_credit(p):
    n_brands = len(p["brands"])
    return f"""<section id="credit" class="wrap sec" style="padding-top:0">
    <div class="statement" style="align-items:start">
      <div class="hd" style="margin:0">
        <p class="eyebrow">Pre-order Credit</p>
        <h2 class="title">Pre-order Credit<span class="sub">프리오더 크레딧이란</span></h2>
      </div>
      <div>
        <p class="desc">새 프레임셋은 입고되고 나서야 실물을 볼 수 있습니다. 그 전에 먼저 결정해 주시는 분들 덕분에 루비워크샵은 첫 물량을 들여오고, 사이즈와 사양을 미리 맞춰 둘 수 있습니다. 프리오더 크레딧은 그 기다림에 대한 감사의 표시입니다. 프레임셋과 함께 주문하시는 {brand_names(p)} 같은 부품에 쓰실 수 있어, 처음 받으시는 날부터 한 단계 위의 구성으로 완성됩니다.</p>
      </div>
    </div>
    <div class="nums four" style="margin-top:64px">
      <div class="num"><div class="big">{max_credit(p) // 10000}<small>만원</small></div><div class="k">최대 {CREDIT}</div></div>
      <div class="num"><div class="big">{n_brands}<small>브랜드</small></div><div class="k">크레딧을 쓸 수 있는 부품 브랜드</div></div>
      <div class="num"><div class="big">1<small>대 1회</small></div><div class="k">프레임셋 1대당 한 번, 주문 확정 시 사용</div></div>
      <div class="num"><div class="big">{p["periodShort"].split("까지")[0]}<small>까지</small></div><div class="k">{p["period"]}</div></div>
    </div>
  </section>"""


def sec_how(p):
    items = "\n        ".join(
        f'<li><p class="n">{i:02d}</p><h3>{s[0]}</h3><p>{s[1]}</p>{step_link(s)}</li>' for i, s in enumerate(steps(p), 1))
    return f"""<section id="how" class="tint">
    <div class="wrap sec">
      <div class="hd">
        <p class="eyebrow">How It Works</p>
        <h2 class="title">How It Works<span class="sub">프리오더 주문 방법</span></h2>
        <p class="desc">신청에서 출고까지, 프리오더와 크레딧은 이렇게 진행됩니다.</p>
      </div>
      <ol class="olist three">
        {items}
      </ol>
      <div class="quote-sheet" aria-label="견적서 예시">
        <p class="eyebrow">프리오더 견적서 예시</p>
        <dl>
          <div><dt>프레임셋</dt><dd>정가</dd></div>
          <div><dt>함께 주문하는 대상 브랜드 부품</dt><dd>정가</dd></div>
          <div><dt>구동계, 타이어 등 그 밖의 부품</dt><dd>정가</dd></div>
          <div class="minus"><dt>{CREDIT}</dt><dd>&minus; 모델별 크레딧 금액</dd></div>
          <div class="sum"><dt>결제 금액</dt><dd>합계 &minus; {CREDIT}</dd></div>
        </dl>
      </div>
    </div>
  </section>"""


def sec_brands(p):
    items = []
    for b in p["brands"]:
        lis = "".join(f"<li>{x}</li>" for x in b["items"])
        items.append(f'<div class="pkg"><p class="eyebrow">{b["ko"]}</p><h3>{b["name"]}</h3><ul>{lis}</ul></div>')
    items = "\n        ".join(items)
    return f"""<section id="brands" class="wrap sec">
    <div class="hd">
      <p class="eyebrow">Eligible Brands</p>
      <h2 class="title">Eligible Brands<span class="sub">크레딧을 쓸 수 있는 부품 브랜드</span></h2>
      <p class="desc">루비워크샵이 한국 공식 디스트리뷰터로 들여오는 컴포넌트 브랜드입니다. 프리오더 주문서에 함께 담으시면 정가 기준으로 크레딧이 차감됩니다.</p>
    </div>
    <div class="pkgs four">
        {items}
    </div>
  </section>"""


def sec_examples(p):
    items = []
    for e in p["examples"]:
        lis = "".join(f"<li>{x}</li>" for x in e["items"])
        items.append(f'<div class="pkg"><p class="eyebrow">{e["eyebrow"]}</p><h3>{e["t"]}</h3><p>{e["p"]}</p><ul>{lis}</ul></div>')
    items = "\n        ".join(items)
    return f"""<section id="examples" class="tint">
    <div class="wrap sec">
      <div class="hd">
        <p class="eyebrow">Build Examples</p>
        <h2 class="title">Build Examples<span class="sub">프레임셋과 함께 많이 고르시는 구성</span></h2>
        <p class="desc">고르기 어려우시면 아래 구성에서 시작해 보세요. 모델과 사이즈, 타실 길에 맞춰 상담에서 금액과 조합을 함께 정해 드립니다.</p>
      </div>
      <div class="pkgs four">
        {items}
      </div>
    </div>
  </section>"""


def sec_terms(p):
    items = "\n      ".join(f"<li>{t.format(period=p['period'])}</li>" for t in TERMS)
    return f"""<section id="terms" class="wrap sec">
    <div class="hd">
      <p class="eyebrow">Terms</p>
      <h2 class="title">Terms<span class="sub">유의사항</span></h2>
    </div>
    <ol class="terms">
      {items}
    </ol>
  </section>"""


def sec_faq(p):
    items = "\n      ".join(f"<details><summary>{q}</summary><div class=\"body\">{ans}</div></details>" for q, ans in FAQ)
    return f"""<section id="faq" class="wrap sec" style="padding-top:0">
    <div class="hd">
      <p class="eyebrow">Before you ask</p>
      <h2 class="title">FAQ<span class="sub">자주 묻는 질문</span></h2>
    </div>
    <div class="acc">
      {items}
    </div>
  </section>"""


def sec_contact(p):
    return f"""<section id="contact" class="tint">
    <div class="wrap sec">
      <div class="hd">
        <p class="eyebrow">Contact</p>
        <h2 class="title">Reserve Yours<span class="sub">프리오더 상담</span></h2>
        <p class="desc">가장 편한 방법으로 연락 주세요. 입고 일정과 사이즈, 프리오더 크레딧 금액을 함께 안내해 드립니다.</p>
      </div>
      <div class="contact">
        <div><p class="eyebrow">Showroom</p><h3>쇼룸 방문</h3><p>서울시 서초구 신반포로 320 루비빌딩<br>월~금 12:00~19:00, 토 10:00~15:30</p><a class="link" href="https://rubiworkshop.com/showroom">방문 안내</a></div>
        <div><p class="eyebrow">Call</p><h3>고객센터 1551-5320</h3><p>help@rubi.kr</p><a class="link" href="tel:15515320">전화 걸기</a></div>
        <div><p class="eyebrow">KakaoTalk</p><h3>카카오톡 상담</h3><p>루비워크샵 카카오톡 채널에서 편하게 문의하세요.</p><a class="link" href="http://pf.kakao.com/_qxgqDxd/chat" target="_blank" rel="noopener">카카오톡 채널</a></div>
      </div>
      <div class="acts" style="margin-top:36px">
        {btn("프리오더 상담 신청", CONSULT, solid=True, consult=True)}
        {btn("전체 모델 보기", "/")}
      </div>
    </div>
  </section>"""


# ---------------------------------------------------------------- head

def ld(p):
    graph = [
        {"@type": "WebPage", "@id": URL + "#webpage", "url": URL, "name": p["seo"]["title"],
         "description": p["seo"]["description"], "inLanguage": "ko-KR",
         "breadcrumb": {"@id": URL + "#breadcrumb"}, "publisher": {"@id": "https://rubiworkshop.com/#store"},
         "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + p["hero"]["img"]["src"]}},
        {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Bikes", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Pre-order", "item": URL}]},
        {"@type": "FAQPage", "@id": URL + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in FAQ]},
        STORE,
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


def tabs(p):
    items = list(TABS)
    if p.get("spotlight"):
        sp = p["spotlight"]
        items.insert(2, (sp["id"], sp.get("tab", sp["title"])))
    return "\n      ".join(f'<a href="#{sid}"{" class=\"on\"" if sid == "overview" else ""}>{label}</a>' for sid, label in items)


def nav_link(p):
    """Header link for index.html and the promotion page while pre-orders are open."""
    return '<a href="/pre-order/">프리오더</a>' if p and p.get("active") else ""


def render(p):
    p = resolve(json.loads(json.dumps(p)))
    seo, og = p["seo"], p["hero"]["img"]
    robots = "index,follow,max-image-preview:large" if p.get("active") else "noindex,follow"
    body = "\n\n  ".join([sec_hero(p), sec_band(p), sec_models(p), sec_spotlight(p), sec_credit(p), sec_how(p), sec_brands(p),
                          sec_examples(p), sec_terms(p), sec_faq(p), sec_contact(p)])
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<!-- 이 파일은 tools/build.py 가 data/preorder.json 으로 만듭니다. 직접 고치지 말고 JSON을 고친 뒤 빌드하세요. -->
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());

  gtag('config', '{GA_ID}', {{ content_group: 'preorder' }});
  var GA_ID = '{GA_ID}'; // used by the shared GA4 event script in /assets/site.js
</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{a(seo["title"])}</title>
<meta name="description" content="{a(seo["description"])}">
<link rel="canonical" href="{URL}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#fafaf9">
<!-- 네이버 서치어드바이저, 구글 서치 콘솔 소유 확인 메타 태그는 이 자리에 붙여 넣습니다 -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="루비워크샵">
<meta property="og:locale" content="ko_KR">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{a(seo["ogTitle"])}">
<meta property="og:description" content="{a(seo["og"])}">
<meta property="og:image" content="{SITE}{a(og["src"])}">
<meta property="og:image:width" content="{og["w"]}">
<meta property="og:image:height" content="{og["h"]}">
<meta property="og:image:alt" content="{a(og["alt"])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{a(seo["ogTitle"])}">
<meta name="twitter:description" content="{a(seo["og"])}">
<meta name="twitter:image" content="{SITE}{a(og["src"])}">
<script type="application/ld+json">
{ld(p)}
</script>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body data-model="preorder" style="--accent:#b5652b">
<a class="skip" href="#main">본문으로 건너뛰기</a>

<header class="top">
  <div class="wrap">
    <a class="logo" href="/" aria-label="루비워크샵 Bikes">
      <span class="logo-word">Rubi Workshop</span>
      <span class="logo-sub">Bikes</span>
    </a>
    <nav class="gnav-top" aria-label="사이트">
      <a href="/">전체 모델</a>
      <a href="/promotion/" class="opt">프로모션</a>
      <a href="/pre-order/" aria-current="page">프리오더</a>
      <a href="https://rubiworkshop.com" class="opt">rubiworkshop.com</a>
    </nav>
  </div>
</header>

<nav class="modelbar" aria-label="Pre-order">
  <div class="wrap">
    <span class="name">Pre-order</span>
    <div class="tabs">
      {tabs(p)}
    </div>
    {btn("프리오더 상담 신청", CONSULT, consult=True)}
  </div>
</nav>

<main id="main">
  {body}
</main>

<footer>
  <div class="wrap">
    <div><p class="eyebrow">루비워크샵</p><p>서울시 서초구 신반포로 320 루비빌딩</p></div>
    <div><p class="eyebrow">상담</p><p style="user-select:all">1551-5320</p><p>월~금 12:00~19:00, 토 10:00~15:30</p></div>
    <div><p class="eyebrow">Online</p><p><a href="https://rubiworkshop.com" target="_blank" rel="noopener">rubiworkshop.com</a></p><p><a href="https://instagram.com/rubi.workshop" target="_blank" rel="noopener">@rubi.workshop</a></p></div>
    <div class="copy">Founded in 2015, Seoul · Ride Tastefully · Rubi Company</div>
  </div>
</footer>

<script src="/assets/site.js" defer></script>
</body>
</html>
"""
