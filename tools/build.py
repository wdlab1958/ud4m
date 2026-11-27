#!/usr/bin/env python3
"""ud4m.com 템플릿(Uncode 테마)으로 AI Platform 페이지를 생성한다.

  python3 tools/build.py

입력  tools/template/home.html, project.html  (ud4m.com 원본 저장본)
출력  index.html                               (홈 + AI Platform 메뉴)
      ai-platform/index.html                   (AI Platform 개요)
      ai-platform/patentforge/index.html
      ai-platform/patentforge-on-premise/index.html
"""
import html
import itertools
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TPL = ROOT / "tools" / "template"
BASE = "/ai-platform/"
CONTACT = "https://ud4m.com/pages/contact-simple/"
_ids = itertools.count(100)

MENU_ITEM = (
    '<li id="menu-item-ai-platform" class="menu-item menu-item-type-post_type menu-item-object-page '
    'menu-item-ai-platform{active} menu-item-link"><a title="AI Platform" href="' + BASE + '">AI Platform'
    '<i class="fa fa-angle-right fa-dropdown"></i></a></li>\n'
)
ACTIVE = " current-menu-item current_page_item active"


def patch_menu(s, active_ai):
    """Project 다음에 AI Platform 메뉴를 넣는다."""
    m = re.search(r'<li id="menu-item-84243".*?</li>\s*', s, re.S)
    assert m, "Project 메뉴 항목을 찾지 못했습니다"
    if active_ai:
        cleaned = re.sub(r" current-menu-item| page_item page-item-\d+| current_page_item| active", "", m.group(0))
        s = s.replace(m.group(0), cleaned)
        m = re.search(r'<li id="menu-item-84243".*?</li>\s*', s, re.S)
        assert m
    item = MENU_ITEM.format(active=ACTIVE if active_ai else "")
    s = s[: m.end()] + item + s[m.end():]
    # 홈 링크는 같은 사이트 루트로
    return s.replace('<a title="Home" href="https://ud4m.com/">', '<a title="Home" href="/">')


def relativize(s, rel):
    """사이트 내부 링크를 상대 경로로 바꿔 어느 경로(ud4m.com, GitHub Pages, 로컬)에서도 동작하게 한다."""
    s = re.sub(r'(?<=["(])/ai-platform/', rel + "ai-platform/", s)
    return s.replace('<a title="Home" href="/">', f'<a title="Home" href="{rel or "./"}">')


# ---------------------------------------------------------------- Uncode 마크업
def row(inner, cls="", pad="single-top-padding single-bottom-padding double-h-padding"):
    i = next(_ids)
    return (
        f'<div data-parent="true" class="vc_row {cls} row-container" id="row-unique-{i}">'
        f'<div class="row {pad} limit-width row-parent"><div class="wpb_row row-inner">{inner}'
        f'<script id="script-row-unique-{i}" data-row="script-row-unique-{i}" type="text/javascript" '
        f'class="vc_controls">UNCODE.initRow(document.getElementById("row-unique-{i}"));</script>'
        "</div></div></div>"
    )


def col(inner, width=12, pos="pos-top", pad="no-block-padding", extra="", style=""):
    return (
        f'<div class="wpb_column {pos} pos-center align_left column_parent col-lg-{width} single-internal-gutter {extra}">'
        f'<div class="uncol style-dark"><div class="uncoltable"{style}><div class="uncell {pad}">{inner}</div></div></div></div>'
    )


def block(inner):
    """표준 1단 행 + 보조 스타일(aip) 블록."""
    return row(col(f'<div class="uncont"><div class="aip">{inner}</div></div>'))


def spacer(size="single"):
    return row(
        col(f'<div class="uncont"><div class="empty-space empty-{size}"><span class="empty-space-inner"></span></div></div>'),
        pad="",
    )


def title_row(eyebrow, title):
    """Project 페이지 상단 타이틀과 동일한 마크업."""
    inner = (
        '<div class="wpb_column pos-middle pos-center align_left column_parent col-lg-12 single-internal-gutter">'
        '<div class="uncol style-dark"><div class="uncoltable"><div class="uncell no-block-padding"><div class="uncont">'
        '<div class="empty-space empty-half"><span class="empty-space-inner"></span></div>'
        '<div class="vc_custom_heading_wrap "><div class="heading-text el-text">'
        '<h3 class="font-377884 h3 fontheight-179065 fontspace-210350 text-color-213936-color text-uppercase">'
        f"<span>{eyebrow}</span></h3></div><div class=\"clear\"></div></div>"
        '<div class="vc_custom_heading_wrap "><div class="heading-text el-text">'
        f'<h1 class="font-377884 fontsize-155944 fontspace-210350 font-weight-500 text-uppercase"><span>{title}</span></h1>'
        '</div><div class="clear"></div></div></div></div></div></div></div>'
    )
    return row(inner, cls="style-color-wayh-bg", pad="col-no-gutter no-top-padding double-bottom-padding double-h-padding")


def button(label, href, title=""):
    return (
        f'<span class="btn-container"><a href="{href}" class="custom-link btn btn-sm border-width-0 btn-default '
        f'btn-square btn-outline btn-icon-right" title="{title or label}">{label}<i class="fa fa-arrow-right2"></i></a></span>'
    )


def split(title, lead, img, alt, btn="", reverse=False):
    """Project 페이지의 텍스트 + 이미지 2단 행과 동일한 마크업."""
    text = (
        '<div class="wpb_column pos-middle pos-center align_left column_parent col-lg-6 half-internal-gutter">'
        '<div class="uncol style-dark"><div class="uncoltable"><div class="uncell double-block-padding">'
        '<div class="uncont" style="max-width:804px;"><div class="vc_custom_heading_wrap "><div class="heading-text el-text">'
        f'<h3 class="font-377884 h2 font-weight-400 text-uppercase"><span>{title}</span></h3></div><div class="clear"></div></div>'
        f'<div class="uncode_text_column text-lead">{lead}</div>{btn}</div></div></div></div></div>'
    )
    src = f"{BASE}assets/img/{img}"
    image = (
        '<div class="wpb_column pos-top pos-center align_left column_parent col-lg-6 single-internal-gutter aip-shot'
        f'{" inverted-order-device" if reverse else ""}">'
        '<div class="uncol style-dark"><div class="uncoltable" style="min-height: 420px;"><div class="uncell no-block-padding">'
        '<div class="column-background background-element"><div class="background-wrapper">'
        f'<div class="background-inner" role="img" aria-label="{html.escape(alt)}" style="background-image: url({src});'
        f'background-repeat: no-repeat;background-position: left top;background-size: cover;" data-o_src="{src}"></div>'
        '</div></div><div class="uncont"></div></div></div></div></div>'
    )
    cols = image + text if reverse else text + image
    return row(
        cols,
        cls="inverted-device-order" if reverse else "",
        pad="unequal col-no-gutter no-top-padding no-bottom-padding no-h-padding",
    )


# ---------------------------------------------------------------- 보조 블록
def head(eyebrow, title, lead=""):
    lead = f'<p class="aip-lead">{lead}</p>' if lead else ""
    return f'<div class="aip-head"><p class="aip-eyebrow">{eyebrow}</p><h2 class="aip-h2">{title}</h2>{lead}</div>'


def stats(items):
    return '<div class="aip-stats">' + "".join(f'<div class="aip-stat"><b>{n}</b><span>{t}</span></div>' for n, t in items) + "</div>"


def cards(items, cols=3):
    out = []
    for no, title, body, *rest in items:
        ul = "<ul>" + "".join(f"<li>{x}</li>" for x in rest[0]) + "</ul>" if rest and rest[0] else ""
        tag = f'<span class="aip-tag">{rest[1]}</span>' if len(rest) > 1 else ""
        out.append(f'<div class="aip-card"><span class="aip-no">{no}</span><h3>{title}</h3><p>{body}</p>{ul}{tag}</div>')
    return f'<div class="aip-grid aip-cols-{cols}">' + "".join(out) + "</div>"


def flow(items):
    return '<div class="aip-flow">' + "".join(
        f'<div class="aip-step{" aip-gate" if gate else ""}"><b>{t}</b><span>{d}</span></div>' for t, d, gate in items
    ) + "</div>"


def table(headers, rows_):
    th = "".join(f'<th scope="col">{h}</th>' for h in headers)
    body = "".join(
        "<tr>" + f'<th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows_
    )
    return f'<div class="aip-tablewrap"><table class="aip-table"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def note(text):
    return f'<div class="aip-note">{text}</div>'


def cta(title, lead, buttons):
    return (
        f'<div class="aip-cta"><h2 class="aip-h2">{title}</h2><p class="aip-lead">{lead}</p>'
        f'<div class="aip-btns">{"".join(button(l, h) for l, h in buttons)}</div></div>'
    )


# ---------------------------------------------------------------- 페이지 조립
def page(slug, title, desc, body):
    s = (TPL / "project.html").read_text(encoding="utf-8")
    url = "https://ud4m.com" + BASE + slug
    s = patch_menu(s, active_ai=True)

    # 본문 교체
    a = s.index('<div class="post-content un-no-sidebar-layout">') + len('<div class="post-content un-no-sidebar-layout">')
    b = s.index("</article>")
    s = s[:a] + body + "</div></div>\n</div>\n" + s[b:]
    s = re.sub(r'<article id="post-84239" class="[^"]*">', '<article id="post-ai-platform" class="page-body style-dark-bg page type-page status-publish hentry">', s)

    # 메타
    s = re.sub(r"<title>.*?</title>", f"<title>{title} - UD4M</title>", s, flags=re.S)
    s = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*"', lambda m: m.group(1) + html.escape(desc) + '"', s)
    s = re.sub(r'(<meta (?:name|property)="(?:og:title|twitter:title)" content=")[^"]*"', lambda m: m.group(1) + html.escape(title) + ' - UD4M"', s)
    s = re.sub(r'<meta name="twitter:(?:label1|data1)"[^>]*>\s*', "", s)
    s = re.sub(r'<link rel="alternate" title="(?:oEmbed[^"]*|JSON)"[^>]*>\s*', "", s)
    s = re.sub(r"<link rel='shortlink'[^>]*>\s*", "", s)
    s = re.sub(r'<script type="application/ld\+json" class="rank-math-schema">.*?</script>', "", s, flags=re.S)
    s = s.replace("https://ud4m.com/84239-2/", url).replace('value="/84239-2/"', f'value="{BASE}{slug}"')
    s = s.replace("page-id-84239", "page-ai-platform")
    css = f'<link rel="stylesheet" id="ai-platform-css" href="{BASE}assets/css/ai-platform.css" media="all" />\n'
    s = s.replace("</head>", css + "</head>", 1)

    s = relativize(s, "../" * (1 + slug.count("/")))
    out = ROOT / "ai-platform" / slug / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(s, encoding="utf-8")
    print("wrote", out.relative_to(ROOT), len(s))


def home():
    s = patch_menu((TPL / "home.html").read_text(encoding="utf-8"), active_ai=False)
    (ROOT / "index.html").write_text(relativize(s, ""), encoding="utf-8")
    print("wrote index.html", len(s))


PF = BASE + "patentforge/"
OP = BASE + "patentforge-on-premise/"

# ================================================================ 개요
overview = "".join([
    title_row("AI Platform", "Patent AI"),
    block(head(
        "UD4M AI Platform",
        "발명에서 출원 문서까지, 특허 실무를 돕는 AI 플랫폼",
        "발명 내용을 정리하면 선행기술 조사부터 청구항 · 명세서 · 도면 · 품질 검토까지 단계별로 초안을 만들고, "
        "<strong>최종 판단은 반드시 사람이 내리도록</strong> 설계한 특허 출원 지원 플랫폼입니다. "
        "클라우드형과 사내 설치형, 두 가지 제품으로 제공합니다.",
    ) + stats([
        ("4", "KIPO · USPTO · EPO · PCT<br>출원 서류 지원"),
        ("12", "단계로 나뉜<br>멀티 에이전트 파이프라인"),
        ("40+", "KIPO 형식 · 정합성<br>자동 점검 규칙"),
        ("0", "설치형 기본 설정의<br>외부 통신(air-gap)"),
    ])),
    spacer(),
    split(
        "PatentForge",
        "<p>자유롭게 적은 발명 설명을 한국 · 미국 · 유럽 · 국제출원 규격의 명세서 패키지로 만드는 "
        "클라우드형 멀티 에이전트 플랫폼.<br />변리사 협업 · 본인 직접 출원 · 사내 R&amp;D, 세 가지 방식으로 이용합니다.</p>",
        "pf-pipeline.jpg", "PatentForge 사건 화면 — 단계별 진행 상태와 비용 누적",
        button("more", PF, "PatentForge"),
    ),
    spacer(),
    split(
        "PatentForge On-Premise",
        "<p>특허사무소와 기업 지식재산 부서의 서버 안에 설치하는 폐쇄형 AI 변리사 Workbench.<br />"
        "로컬 LLM이 사무소의 문체를 익히고, 고객 데이터는 장비 밖으로 나가지 않습니다.</p>",
        "op-claims.jpg", "PatentForge On-Premise 권리범위 설계 화면",
        button("more", OP, "PatentForge On-Premise"), reverse=True,
    ),
    spacer("double"),
    block(head("Compare", "어떤 제품이 맞을까요?") + table(
        ["", "PatentForge", "PatentForge On-Premise"],
        [
            ["제공 형태", "클라우드 서비스(SaaS)", "고객 서버에 설치하는 어플라이언스"],
            ["주 사용자", "개인 발명가 · 스타트업 · 기업 R&amp;D · 협업 변리사", "특허사무소 · 기업 지식재산 부서"],
            ["AI 모델", "Claude 기반 멀티 에이전트 (LangGraph)", "로컬 LLM (vLLM / Ollama) · 외부 LLM API 미사용"],
            ["데이터 위치", "서비스 인프라", "고객 장비 내부 — 기본 설정이 외부 통신 차단"],
            ["사람의 확인", "변리사 검토 또는 본인 확인 · 서명 절차 필수", "변리사 승인 지점 4곳(G1 ~ G4) 필수"],
            ["산출물", "KIPO 명세서(DOCX · PDF · XML) + USPTO · EPO · PCT 서류 묶음", "DOCX · PDF · KIPO XML + 영문 번역 · 해외 서류, OA 대응 문서"],
        ],
    )),
    spacer(),
    block(note(
        "<b>AI는 초안을 만들고, 판단은 사람이 합니다.</b> 두 제품 모두 출원을 대리하지 않는 문서 작성 지원 도구이며, "
        "변리사의 검토 또는 본인의 확인 절차 없이는 최종 문서가 만들어지지 않습니다."
    )),
    spacer("double"),
    block(cta(
        "도입 · 데모 문의",
        "제품 시연과 도입 상담이 필요하시면 연락해 주세요.",
        [("Contact", CONTACT)],
    )),
    spacer("triple"),
])

# ================================================================ PatentForge
patentforge = "".join([
    title_row("AI Platform", "PatentForge"),
    block(head(
        "Multi-Agent · Multi-Jurisdiction",
        "발명 설명 한 편으로, 네 곳의 특허청 서류를 한 번에",
        "PatentForge는 발명자가 자유롭게 적은 발명 내용을 받아 <strong>KIPO · USPTO · EPO · PCT</strong> 규격의 "
        "출원 명세서 패키지로 만드는 멀티 에이전트 플랫폼입니다. 각 단계를 전담 에이전트가 나눠 맡고, "
        "최종 검토는 어떤 경우에도 자동으로 승인되지 않습니다.",
    ) + stats([
        ("4", "관할 특허청<br>KIPO · USPTO · EPO · PCT"),
        ("12", "단계 파이프라인<br>+ 비공개 Critic 단계"),
        ("3", "운영 모드<br>변리사 협업 · 직접 출원 · 사내"),
        ("40+", "KIPO 규정 자동 점검 규칙"),
    ])),
    spacer(),
    split(
        "From idea to filing",
        "<p>대화하듯 발명을 설명하면 선행기술 조사, 신규성 판단, 청구항, 명세서, 요약서, 도면, 품질 검사가 순서대로 진행됩니다.<br />"
        "변리사 검토 시간을 제외하면 한 건에 약 30 ~ 60분이 걸리며, 진행 상황과 누적 비용을 화면에서 실시간으로 확인합니다.</p>",
        "pf-pipeline.jpg", "PatentForge 사건 화면 — 단계별 진행 상태",
    ),
    spacer("double"),
    block(head("Features", "주요 기능") + cards([
        ("01", "4개 관할 동시 출력", "출원인 · 발명자 정보를 한 번 입력하면 관할별 양식으로 자동 변환합니다.",
         ["KIPO 명세서 DOCX · PDF · ePAS XML", "USPTO ADS · 37 CFR 규격 명세서", "EPO Form 1001 · Two-Part-Form 청구항", "PCT RO/101 · PCT-EASY ZIP"]),
        ("02", "전문 에이전트 분업", "LangGraph 위에서 단계별 전담 에이전트가 순서대로 일하고, 중단되어도 이어서 진행합니다.",
         ["발명 인터뷰 · 선행기술 · 신규성", "청구항 · Critic · 명세서", "요약서 · 도면 · QA · 조립", "국문 → 영문 번역 에이전트"]),
        ("03", "특허 도면 자동 생성", "청구항과 도면 부호에서 블록도와 흐름도를 논리적으로 추출해 특허 양식으로 그립니다.",
         ["도면 부호를 상자 안에 표기", "관할별 용지 · 해상도 규격 변환", "한글 라벨 글꼴 자동 대체"]),
        ("04", "40여 가지 규정 점검", "청구항의 수치 모순, 명세서와의 불일치, 도면 부호 중복, 출원서 누락을 자동으로 찾습니다.",
         ["KIPO 형식 · 정합성 규칙", "USPTO 선행 근거(antecedent) 검사", "문제 위치와 근거 규정 제시"]),
        ("05", "건당 비용 상한", "한 건을 만드는 데 드는 AI 비용에 상한을 두고, 넘으면 작업을 자동으로 멈춥니다.",
         ["건당 통상 $4 ~ 12", "상한 기본값 $20 (조정 가능)", "단계별 비용 실시간 표시"]),
        ("06", "출원 후까지", "직접 출원자를 위한 안내서와 출원번호 추적 기능을 제공합니다.",
         ["특허로(KIPOnet) 6단계 출원 안내 PDF", "출원번호 등록 · 사건 목록 표시", "검토용 · 제출용 문서 분리 생성"]),
    ])),
    spacer("double"),
    block(head(
        "Pipeline", "문서가 만들어지는 과정",
        "앞 단계의 결과가 다음 단계의 입력이 됩니다. 강조된 단계는 사람이 확인해야 다음으로 넘어갑니다.",
    ) + flow([
        ("Intake", "대화형 발명 인터뷰", True),
        ("PriorArt", "KIPRIS · USPTO · 논문 검색", False),
        ("Novelty", "신규성 · 진보성 판단", False),
        ("TechImpl", "기술 구현 · 도면 부호 정의", False),
        ("Claims", "독립항 · 종속항 작성", False),
        ("Critic", "청구항 비판 검토", False),
        ("Spec", "명세서 본문 작성", False),
        ("Abstract", "요약서 작성", False),
        ("Figures", "블록도 · 흐름도 생성", False),
        ("QA", "규정 · 정합성 점검", False),
        ("Review", "변리사 검토 또는 본인 서명", True),
        ("Assembly", "관할별 서류 묶음 생성", False),
    ])),
    spacer("double"),
    block(head(
        "Operation Modes", "상황에 맞게 고르는 세 가지 이용 방법",
        "변리사법은 변리사가 아닌 자의 출원 대리를 금지하지만 본인이 직접 출원하는 것은 허용합니다. "
        "PatentForge는 이 원칙 위에서 세 가지 방식을 제공하며, 사건마다 하나를 선택합니다.",
    ) + cards([
        ("Mode A", "변리사와 함께", "시스템이 만든 초안을 변리사가 처음부터 끝까지 검토합니다. 가장 안전한 방법입니다.",
         ["변리사 검토 필수 — 생략 불가", "출원 명의: 변리사 또는 의뢰인", "안전하게 진행하려는 모든 분"], "Attorney Collaboration"),
        ("Mode B", "내가 직접 출원", "완성된 서류를 받아 본인 이름으로 직접 제출합니다. 변리사 검토를 거치지 않으므로 결과는 본인 책임입니다.",
         ["안내문 확인 · 동의 서명 필수", "서명은 위변조를 검증할 수 있게 영구 보관", "비용 부담이 큰 개인 발명가"], "Self-Filing"),
        ("Mode C", "우리 회사 안에서", "사내 변리사의 승인을 거쳐 회사 명의로 출원합니다. 기밀 보호가 중요한 기업을 위한 방식입니다.",
         ["사내 변리사 승인 필수", "출원 명의: 회사(법인)", "매년 여러 건을 출원하는 기업 R&amp;D"], "In-house R&amp;D"),
    ])),
    spacer("double"),
    split(
        "Patent-style figures",
        "<p>청구항에서 구성요소와 단계의 관계를 추출해 시스템 블록도와 방법 흐름도를 자동으로 그립니다.<br />"
        "각 도면은 관할별 규격(용지 · 해상도 · 흑백)에 맞게 다시 정리됩니다.</p>",
        "pf-figure-block.jpg", "PatentForge가 생성한 시스템 블록도", reverse=True,
    ),
    spacer("double"),
    block(head("International", "해외 출원 서류") + table(
        ["관할", "생성 서류", "제출 형식"],
        [
            ["KIPO (한국)", "특허출원서 서지 페이지 · 명세서 · 청구범위 · 요약서 · 도면", "DOCX · PDF · ePAS XML"],
            ["USPTO (미국)", "Application Data Sheet · 명세서 · 청구항 · 요약서 · 도면", "Patent Center ZIP"],
            ["EPO (유럽)", "Form 1001 · 명세서 · Two-Part-Form 청구항 · 지정국 · 도면", "Online Filing ZIP"],
            ["PCT (국제)", "RO/101 Request · description · claims · abstract · 도면", "PCT-EASY ZIP"],
        ],
    )),
    spacer("double"),
    block(head("Tech Stack", "기술 구성") + table(
        ["계층", "구성"],
        [
            ["Backend", "FastAPI (Python 3.12) · PostgreSQL 16 · Redis"],
            ["Multi-agent", "LangGraph StateGraph · PostgreSQL 체크포인트"],
            ["LLM", "Claude (Anthropic SDK, 스트리밍 호출)"],
            ["검색", "Qdrant (BGE-M3 임베딩) · Neo4j 인용 그래프 · KIPRIS · USPTO PatentsView · OpenAlex"],
            ["Frontend", "Next.js 14 · TypeScript · Tailwind"],
            ["문서 · 도면", "python-docx · reportlab · lxml · 6종 도면 엔진"],
        ],
    )),
    spacer(),
    block(note(
        "<b>PatentForge는 출원 대리인이 아닌 문서 작성 지원 도구입니다.</b> 완성된 서류 파일을 전달할 뿐이며, "
        "출원은 본인 또는 변리사가 직접 합니다. 분쟁 중인 발명이나 사업의 핵심 기술은 변리사 사무소와 먼저 상담하시기 바랍니다."
    )),
    spacer("double"),
    block(cta(
        "PatentForge 도입 문의", "시연과 이용 상담이 필요하시면 연락해 주세요.",
        [("Contact", CONTACT), ("PatentForge On-Premise", OP), ("AI Platform", BASE)],
    )),
    spacer("triple"),
])

# ================================================================ On-Premise
onprem = "".join([
    title_row("AI Platform", "PatentForge On-Premise"),
    block(head(
        "AI Patent Attorney Workbench",
        "사무소 서버 안에서만 일하는 AI 변리사 Workbench",
        "특허사무소와 기업 지식재산 부서의 서버에 설치하는 폐쇄형 AI 업무지원 플랫폼입니다. "
        "사무소의 과거 명세서와 작성 스타일을 익힌 <strong>로컬 LLM</strong>이 발명 인터뷰부터 출원 문서까지 "
        "변리사의 업무를 단계별로 돕습니다.",
    ) + stats([
        ("0", "기본 설정의 외부 통신<br>air-gap · 외부 LLM API 미사용"),
        ("4", "변리사 승인 지점<br>G1 ~ G4"),
        ("9", "업무 단계<br>발명 인터뷰 ~ 검토 · 내보내기"),
        ("7", "역할 기반 권한<br>관리자 ~ 발명자"),
    ])),
    spacer(),
    split(
        "Attorney in control",
        "<p>청구 전략, 독립항 · 종속항, 용어 일반화, 회피 설계 시뮬레이션까지 한 화면에서 다룹니다.<br />"
        "AI가 쓴 부분과 사람이 쓴 부분을 항상 구분해 보여 주고, 근거가 있는 내용은 근거를 바로 열어 볼 수 있습니다.</p>",
        "op-claims.jpg", "PatentForge On-Premise 권리범위 설계 화면",
    ),
    spacer("double"),
    block(head("Principles", "네 가지 원칙") + cards([
        ("01", "데이터는 장비를 떠나지 않습니다", "기본 설정이 외부 통신 전면 차단이며 외부 LLM API를 쓰지 않습니다. 화면도 외부 글꼴 · CDN 없이 동작합니다."),
        ("02", "최종 판단은 변리사가 합니다", "네 곳의 승인 지점을 거치지 않으면 다음 단계와 출원 문서 생성이 막힙니다."),
        ("03", "AI와 사람의 글을 구분합니다", "누가 쓴 문장인지 항상 표시하고, 문단 단위로 근거를 추적합니다."),
        ("04", "실재하는 문헌만 인용합니다", "선행기술 분석에서 색인에 존재하지 않는 문헌은 인용할 수 없도록 막습니다."),
    ], cols=4)),
    spacer("double"),
    block(head("Workflow", "업무 흐름", "강조된 단계는 변리사의 승인이 필요한 지점을 포함합니다.") + flow([
        ("발명 인터뷰", "신고 양식 · 첨부 문서 자동 채움 · 준비도 판정", False),
        ("발명 구조화", "목적 · 구성 · 효과와 발명의 본질 추출", True),
        ("선행기술", "하이브리드 검색 · RA-RAG · CRAG", False),
        ("권리범위 설계", "청구 전략 · 회피 설계 시뮬레이션", True),
        ("청구항", "독립항 · 종속항 · 용어 일반화", True),
        ("명세서", "사무소 문체 초안 · 실시예 확장", False),
        ("도면", "블록도 · 흐름도 생성 · 벡터 편집", False),
        ("품질 검토", "결정적 규칙 + AI 검토", False),
        ("검토 · 내보내기", "변경 비교 · 최종 승인 · 문서 생성", True),
    ])),
    spacer("double"),
    split(
        "Drawings &amp; prior art",
        "<p>도면 요구사항을 만들고 블록도 · 흐름도를 자동 생성한 뒤 내장 편집기에서 고칩니다. 명세서와 도면 부호는 양방향으로 동기화됩니다.<br />"
        "선행기술은 문헌별 신뢰도와 함께 유사 특허 있음 · 모호 · 없음으로 판정합니다.</p>",
        "op-drawings.jpg", "PatentForge On-Premise 도면 편집기 화면", reverse=True,
    ),
    spacer("double"),
    block(head("Capabilities", "지원 업무") + cards([
        ("Drafting", "출원 문서 작성", "인터뷰에서 명세서까지 사무소의 문체로 초안을 만들고, 검토용 · 제출용 문서로 내보냅니다.",
         ["DOCX · HWPX · HWP · PDF · PPTX 첨부 분석", "DOCX · PDF · KIPO XML 출력", "영문 번역 · USPTO · EPO · PCT 서류 묶음"]),
        ("OA", "의견제출통지 대응", "통지서에서 거절이유 · 인용문헌 · 기한을 추출하고 대응 방향과 초안을 제시합니다.",
         ["거절이유별 대응 방향", "보정안(신규사항 대조) · 의견서 초안", "결과를 지식베이스로 환류"]),
        ("Knowledge", "지식베이스 · 스타일", "과거 명세서를 수집 · 등급화하고 사무소 · 고객 · 변리사별 문체를 학습합니다.",
         ["Gold / Silver 등급 관리", "Style Profile", "수정 이력에서 선호 규칙 학습"]),
        ("Strategy", "IP 전략 · 포트폴리오", "기술을 분해해 선행특허 지형과 공백 영역을 찾고 포트폴리오를 설계합니다.",
         ["White Space 분석", "특허별 사건 분기", "출원인 · 연도 · 인용 분석"]),
        ("Security", "보안 · 권한", "사건 단위로 접근을 통제하고 모든 행위를 변조 불가능한 로그로 남깁니다.",
         ["고객 간 정보 차단(Ethical Wall)", "문서 암호화", "해시 체인 감사 로그"]),
        ("Operations", "운영", "설치 이후의 백업 · 업데이트 · 계정 연동까지 어플라이언스로 관리합니다.",
         ["암호화 백업 · 복구 리허설", "서명된 업데이트 번들 · 되돌리기", "AD/LDAP · SSO · 연동 API · 발명자 포털"]),
    ])),
    spacer("double"),
    block(head("Architecture", "구성") + table(
        ["계층", "기술"],
        [
            ["Backend", "Python · FastAPI · Pydantic v2 · SQLAlchemy"],
            ["Workbench", "Next.js 14 · React 18 · Tailwind — 외부 글꼴 · CDN 없음"],
            ["Data", "PostgreSQL 16 · Qdrant (dense + sparse 하이브리드) · 암호화 문서 볼트"],
            ["Inference", "vLLM(운영) / Ollama(개발) · 용도별 lane 분리 · 대화형 요청 우선"],
            ["Embedding", "BGE-M3 + 리랭커"],
            ["Deploy", "Docker Compose · 내부 전용 / 접속용 네트워크 분리"],
        ],
    )),
    spacer("double"),
    block(head("Hardware", "하드웨어 모델", "사용자 규모에 따라 세 가지 구성을 계획하고 있습니다. 아래 수치는 계획치입니다.") + table(
        ["모델", "사용자", "GPU", "배치"],
        [
            ["Model S", "약 10명", "96GB × 1", "writer + fast + 임베딩 동거"],
            ["Model M", "약 30명", "96GB × 2", "GPU0 writer / GPU1 writer 복제 + fast + 임베딩"],
            ["Model L", "약 50명", "96GB × 4", "GPU0 ~ 2 writer 복제 / GPU3 fast + 임베딩"],
        ],
    )),
    spacer(),
    block(note(
        "<b>현재 단계</b> — 계획한 기능의 구현을 마치고 개발 장비에서 검증했습니다. 목표 하드웨어에서의 성능 실측과 "
        "파일럿 사무소 평가는 진행 예정이며, 파일럿 참여를 희망하는 사무소의 문의를 받고 있습니다."
    )),
    spacer("double"),
    block(cta(
        "PatentForge On-Premise 도입 문의", "설치형 도입과 파일럿 참여 상담이 필요하시면 연락해 주세요.",
        [("Contact", CONTACT), ("PatentForge", PF), ("AI Platform", BASE)],
    )),
    spacer("triple"),
])

if __name__ == "__main__":
    home()
    page("", "AI Platform", "UD4M AI Platform — 발명에서 출원 문서까지 특허 실무를 돕는 AI 플랫폼. PatentForge, PatentForge On-Premise.", overview)
    page("patentforge/", "PatentForge", "PatentForge — 발명 설명 한 편으로 KIPO · USPTO · EPO · PCT 출원 서류를 만드는 멀티 에이전트 특허 플랫폼.", patentforge)
    page("patentforge-on-premise/", "PatentForge On-Premise", "PatentForge On-Premise — 특허사무소 서버 안에 설치하는 폐쇄형 AI 변리사 Workbench.", onprem)
