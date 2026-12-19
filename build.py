# -*- coding: utf-8 -*-
"""셀러 IT 작업노트: 정적 블로그 빌드.
content/posts/*.md, content/about.md -> docs/ (GitHub Pages가 main 브랜치의 /docs 를 서비스)
실행: python -X utf8 build.py
"""
import datetime
import html
import json
import re
import shutil
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).parent
OUT = ROOT / "docs"

SITE = {
    "name": "셀러 IT 작업노트",
    "tagline": "1인 셀러의 반복 업무를 엑셀·한글·AI 도구로 줄이는 방법을 적습니다.",
    "description": "스마트스토어 1인 셀러와 소상공인을 위한 실무 IT 정보. 마진 계산 엑셀, 상세페이지 준비, 한글 문서 자동화를 다룹니다.",
    "url": "https://dongbro-png.github.io/seller-it-note/",
    "base": "/seller-it-note/",
    "lang": "ko",
    "operator": "셀러숫자연구소",
    "kmong_s2": "https://kmong.com/gig/901092",
    "kmong_s1": "https://kmong.com/gig/900483",
    "repo_issues": "https://github.com/dongbro-png/seller-it-note/issues",
}

CATEGORIES = [
    {"slug": "margin-excel", "name": "마진·엑셀 정산", "desc": "수수료, 배송비, 광고비를 넣고 남는 돈을 계산하는 엑셀 구조"},
    {"slug": "detail-page", "name": "상세페이지·AI 실무", "desc": "상세페이지를 맡기거나 직접 만들기 전에 정리할 것들"},
    {"slug": "hwp-automation", "name": "한글(HWP)·문서 자동화", "desc": "견적서, 거래명세서 같은 반복 문서를 줄이는 방법"},
    {"slug": "solo-tools", "name": "1인 운영 IT 도구", "desc": "혼자 가게를 꾸릴 때 쓸 만한 도구와 설정"},
]
CAT = {c["slug"]: c for c in CATEGORIES}


def parse(path: Path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        raise ValueError(f"front matter 없음: {path}")
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, m.group(2)


def render_md(text: str) -> str:
    text = text.replace("{{base}}", SITE["base"])
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "attr_list"])
    out = md.convert(text)
    # 표는 좁은 화면에서 가로로 밀 수 있게 감싼다
    out = out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    # 바깥 링크는 새 탭
    out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', out)
    return out


def plain(text: str, n: int = 120) -> str:
    t = re.sub(r"<[^>]+>", "", text)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:n]


def reading_minutes(md_text: str) -> int:
    chars = len(re.sub(r"\s+", "", md_text))
    return max(1, round(chars / 600))


def kdate(d: datetime.date) -> str:
    return f"{d.year}년 {d.month}월 {d.day}일"


def main():
    env = Environment(loader=FileSystemLoader(str(ROOT / "templates")), autoescape=False)
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    posts = []
    for p in sorted((ROOT / "content" / "posts").glob("*.md")):
        meta, body = parse(p)
        d = datetime.date.fromisoformat(meta["date"])
        cat = CAT[meta["category"]]
        posts.append({
            "title": meta["title"],
            "slug": meta["slug"],
            "date": d,
            "date_iso": d.isoformat(),
            "date_ko": kdate(d),
            "updated_iso": meta.get("updated", d.isoformat()),
            "category": cat,
            "description": meta["description"],
            "html": render_md(body),
            "minutes": reading_minutes(body),
            "url": f'{SITE["base"]}posts/{meta["slug"]}/',
            "abs_url": f'{SITE["url"]}posts/{meta["slug"]}/',
        })
    posts.sort(key=lambda x: (x["date"], x["slug"]), reverse=True)

    cats_used = []
    for c in CATEGORIES:
        items = [p for p in posts if p["category"]["slug"] == c["slug"]]
        cats_used.append({**c, "count": len(items), "posts": items, "url": f'{SITE["base"]}category/{c["slug"]}/'})

    ctx = {"site": SITE, "categories": cats_used, "posts": posts, "year": datetime.date.today().year}

    def write(rel: str, tpl: str, **kw):
        dst = OUT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(env.get_template(tpl).render(**ctx, **kw), encoding="utf-8")

    # 홈
    write("index.html", "index.html", page_title=SITE["name"], page_desc=SITE["description"],
          canonical=SITE["url"], og_type="website")

    # 글
    for i, p in enumerate(posts):
        ld = {
            "@context": "https://schema.org",
            "@type": "BlogPosting",
            "headline": p["title"],
            "description": p["description"],
            "datePublished": p["date_iso"],
            "dateModified": p["updated_iso"],
            "inLanguage": "ko",
            "mainEntityOfPage": p["abs_url"],
            "author": {"@type": "Organization", "name": SITE["operator"]},
            "publisher": {"@type": "Organization", "name": SITE["name"]},
            "image": SITE["url"] + "assets/img/og-default.png",
        }
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        write(f'posts/{p["slug"]}/index.html', "post.html", post=p,
              page_title=f'{p["title"]} | {SITE["name"]}', page_desc=p["description"],
              canonical=p["abs_url"], og_type="article",
              json_ld=json.dumps(ld, ensure_ascii=False), newer=newer, older=older)

    # 카테고리 (글이 있는 것만)
    for c in cats_used:
        if c["count"]:
            write(f'category/{c["slug"]}/index.html', "category.html", cat=c,
                  page_title=f'{c["name"]} | {SITE["name"]}', page_desc=c["desc"],
                  canonical=f'{SITE["url"]}category/{c["slug"]}/', og_type="website")

    # 소개
    meta, body = parse(ROOT / "content" / "about.md")
    write("about/index.html", "page.html", page={"title": meta["title"], "html": render_md(body)},
          page_title=f'{meta["title"]} | {SITE["name"]}', page_desc=meta["description"],
          canonical=f'{SITE["url"]}about/', og_type="website")

    # 404
    write("404.html", "404.html", page_title=f'페이지를 찾을 수 없습니다 | {SITE["name"]}',
          page_desc=SITE["description"], canonical=SITE["url"], og_type="website")

    # sitemap
    urls = [(SITE["url"], posts[0]["updated_iso"] if posts else None), (SITE["url"] + "about/", None)]
    urls += [(f'{SITE["url"]}category/{c["slug"]}/', None) for c in cats_used if c["count"]]
    urls += [(p["abs_url"], p["updated_iso"]) for p in posts]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, lm in urls:
        sm.append("  <url><loc>" + html.escape(u) + "</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + "</url>")
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")

    # robots
    (OUT / "robots.txt").write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE["url"]}sitemap.xml\n', encoding="utf-8")

    # RSS
    def rfc822(d: datetime.date) -> str:
        dt = datetime.datetime(d.year, d.month, d.day, 9, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=9)))
        return dt.strftime("%a, %d %b %Y %H:%M:%S %z")
    rss = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>',
           f'<title>{html.escape(SITE["name"])}</title>', f'<link>{SITE["url"]}</link>',
           f'<description>{html.escape(SITE["description"])}</description>', '<language>ko</language>',
           f'<atom:link href="{SITE["url"]}feed.xml" rel="self" type="application/rss+xml"/>']
    for p in posts[:20]:
        rss.append(f'<item><title>{html.escape(p["title"])}</title><link>{p["abs_url"]}</link>'
                   f'<guid isPermaLink="true">{p["abs_url"]}</guid><pubDate>{rfc822(p["date"])}</pubDate>'
                   f'<category>{html.escape(p["category"]["name"])}</category>'
                   f'<description>{html.escape(p["description"])}</description></item>')
    rss.append("</channel></rss>")
    (OUT / "feed.xml").write_text("\n".join(rss) + "\n", encoding="utf-8")

    print(f"built {len(posts)} posts -> {OUT}")


if __name__ == "__main__":
    main()
