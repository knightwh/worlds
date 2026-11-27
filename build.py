"""Rebuild the GitHub Pages files from the Chinese manuscript."""
from base64 import b64encode
from html import escape
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
SUMMARY = (
    '当人工智能接管越来越多的工作，一位科技公司创始人、一位失业的程序员'
    '和一位停飞的宇航员，在一座中世纪小镇与一处火星模拟基地之间，'
    '各自寻找重新开始的可能。'
)
SLUGS = [f'{number:02}' for number in range(1, 15)] + ['epilogue']
ILLUSTRATION_DESCRIPTIONS = {
    '01': '丹尼尔的眼睛映在破裂的车窗上，窗外的火焰从浓烟中腾起。',
    '02': '陈远抱着装有私人物品的纸箱走出公司。',
    '03': '艾米莉双手抱头，另一半画面里空间站在轨道上爆炸。',
    '04': '丹尼尔坐在屏幕前，重新玩起多年前的模拟游戏。',
    '05': '神情憔悴的陈远望着屏幕，画面另一侧是一则招聘启事。',
    '06': '艾米莉在昏暗的房间里接起电话。',
    '07': '陈远沿路走向阳光下的城堡。',
    '08': '火星基地里，人们面带笑容，舷窗外是开阔的火星地表。',
    '09': '陈远在铁砧旁锻打，朋友们围在铁匠铺里。',
    '10': '董事们隔着长桌争论，有人站起身来发言。',
    '11': '穿着航天服的艾米莉冲进密闭舱。',
    '12': '画面一侧是刻有符文的剑，另一侧是陈远和朋友们围桌讨论。',
    '13': '艾米莉研究密闭舱改造方案，前景是重新设计的控制面板。',
    '14': '丹尼尔激动地发表演说。',
    'epilogue': '画面一侧是城堡世界，另一侧是腾空而起的航天飞机。',
}


def load_chapter(slug):
    manuscript = (ROOT / 'manuscript' / f'{slug}.txt').read_text(encoding='utf-8-sig')
    heading, _, body = manuscript.strip().partition('\n')
    number, _, title = heading.partition('　')
    return slug, number, title, body.strip()


CHAPTERS = [load_chapter(slug) for slug in SLUGS]


def url(slug, preview=False, prefix=''):
    return f'#chapter-{slug}' if preview else f'{prefix}chapters/{slug}/'


def chapter_navigation(index, preview):
    links = []
    if index:
        links.append(f'<a rel="prev" href="{url(SLUGS[index - 1], preview, "../../")}">上一章</a>')
    toc = '#contents' if preview else '../../#contents'
    links.append(f'<a href="{toc}">目录</a>')
    if index + 1 < len(SLUGS):
        links.append(f'<a rel="next" href="{url(SLUGS[index + 1], preview, "../../")}">下一章</a>')
    return '<nav class="navigation" aria-label="章节导航">' + ''.join(links) + '</nav>'


def embedded_image(filename):
    data = b64encode((ROOT / 'assets' / filename).read_bytes()).decode('ascii')
    return f'data:image/webp;base64,{data}'


def chapter(index, preview=False):
    slug, number, title, body = CHAPTERS[index]
    label = f'<div class="chapter-number">{escape(number)}</div>' if title else ''
    paragraphs = []
    for paragraph in re.split(r'\n[ \t]*\n(?:[ \t]*\n)*', body):
        separator = ' class="break"' if re.fullmatch(r'[⸻—–＊*·\-\s]+', paragraph) else ''
        paragraphs.append(f'<p{separator}>{escape(paragraph)}</p>')
    filename = f'chapter-{slug}.webp'
    image = embedded_image(filename) if preview else f'../../assets/{filename}'
    illustration = (
        f'<figure class="chapter-illustration"><img src="{image}" width="1536" height="1024" '
        f'alt="{escape(ILLUSTRATION_DESCRIPTIONS[slug])}"></figure>'
    )
    visibility = ' hidden' if preview else ''
    return f'''<article class="reader" id="chapter-{slug}"{visibility}>
      <header>{label}<h1 tabindex="-1">{escape(title or number)}</h1></header>
      {illustration}
      <div class="prose">{''.join(paragraphs)}</div>
      {chapter_navigation(index, preview)}
    </article>'''


def homepage(cover, preview=False):
    entries = []
    for slug, number, title, _ in CHAPTERS:
        chapter_label = f'<span>{escape(number)}</span>{escape(title)}' if title else escape(number)
        entries.append(f'<li><a href="{url(slug, preview)}">{chapter_label}</a></li>')
    return f'''<div id="home">
      <section class="hero">
        <img src="{cover}" alt="" width="1672" height="941">
        <div class="hero-copy">
          <div class="english" lang="en">Worlds</div>
          <h1>世界之外</h1>
          <p class="summary">{SUMMARY}</p>
          <a class="start" href="{url(SLUGS[0], preview)}">开始阅读</a>
        </div>
      </section>
      <section class="contents" id="contents">
        <h2>目录</h2>
        <ol>{''.join(entries)}</ol>
      </section>
    </div>'''


def document(title, body, styles, home='./', toc='#contents', tail=''):
    return f'''<!doctype html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{SUMMARY}">
<title>{escape(title)}</title>
{styles}
</head>
<body>
<header class="top">
  <a class="brand" href="{home}">世界之外</a>
  <a href="{toc}">目录</a>
</header>
<main>{body}</main>
{tail}
</body>
</html>
'''


def build_site():
    home = document('世界之外 · Worlds', homepage('assets/cover.webp'),
                    '<link rel="stylesheet" href="assets/style.css">')
    (ROOT / 'index.html').write_text(home, encoding='utf-8')
    for index, (slug, number, title, _) in enumerate(CHAPTERS):
        directory = ROOT / 'chapters' / slug
        directory.mkdir(parents=True, exist_ok=True)
        page = document(f'{title or number} · 世界之外', chapter(index),
                        '<link rel="stylesheet" href="../../assets/style.css">',
                        '../../', '../../#contents')
        (directory / 'index.html').write_text(page, encoding='utf-8')


def build_preview(path):
    cover = embedded_image('cover.webp')
    css = (ROOT / 'assets/style.css').read_text(encoding='utf-8')
    body = homepage(cover, preview=True)
    body += ''.join(chapter(index, preview=True) for index in range(len(CHAPTERS)))
    script = '''<script>
const home = document.querySelector('#home');
const chapters = [...document.querySelectorAll('.reader')];
function showPage(focusHeading) {
  const selected = chapters.find(chapter => '#' + chapter.id === location.hash);
  home.hidden = Boolean(selected);
  for (const chapter of chapters) chapter.hidden = chapter !== selected;
  if (selected) {
    const heading = selected.querySelector('h1');
    document.title = heading.textContent + ' · 世界之外';
    window.scrollTo(0, 0);
    if (focusHeading) heading.focus({ preventScroll: true });
  } else {
    document.title = '世界之外 · Worlds';
    const target = document.getElementById(location.hash.slice(1));
    if (target) target.scrollIntoView();
    else window.scrollTo(0, 0);
  }
}
window.addEventListener('hashchange', () => showPage(true));
showPage(false);
</script>'''
    path.write_text(document('世界之外 · Worlds', body, f'<style>{css}</style>',
                             '#home', '#contents', script), encoding='utf-8')


if __name__ == '__main__':
    build_site()
    if len(sys.argv) == 2:
        build_preview(Path(sys.argv[1]))
