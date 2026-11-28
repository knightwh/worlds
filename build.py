"""Rebuild the GitHub Pages files from the Chinese and English manuscripts."""
from base64 import b64encode
from hashlib import sha256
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
ENGLISH_SUMMARY = (
    'As artificial intelligence takes over more and more jobs, a tech founder, an unemployed '
    'programmer, and a grounded astronaut look for a way to begin again in a medieval town '
    'and a simulated Mars base.'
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


ENGLISH_ILLUSTRATIONS = {
    '01': "Daniel's eyes are reflected in a cracked car window as flames rise through thick smoke.",
    '02': 'Chen Yuan leaves the office carrying a box of personal belongings.',
    '03': 'Emily holds her head in her hands. Beside her, a space station explodes in orbit.',
    '04': 'Daniel sits at a screen, playing an old simulation game.',
    '05': 'A worn-out Chen Yuan stares at a screen. Beside him is a job posting.',
    '06': 'Emily answers the phone in a dim room.',
    '07': 'Chen Yuan walks down a road toward a sunlit castle.',
    '08': 'People smile inside the Mars base. Beyond the windows, the Martian landscape stretches into the distance.',
    '09': 'Chen Yuan hammers at the anvil with his friends gathered around the forge.',
    '10': 'Board members argue across a long table. One stands to speak.',
    '11': 'Emily rushes into a sealed chamber in her spacesuit.',
    '12': 'A sword engraved with runes beside a scene of Chen Yuan and his friends around a table.',
    '13': 'Emily studies a chamber redesign. The new control panel is in the foreground.',
    '14': 'Daniel speaks passionately.',
    'epilogue': 'A castle on one side and a spacecraft lifting off on the other.',
}


def load_chapter(slug, english=False):
    directory = ROOT / 'manuscript'
    if english:
        directory /= 'en'
    manuscript = (directory / f'{slug}.txt').read_text(encoding='utf-8-sig')
    heading, _, body = manuscript.strip().partition('\n')
    heading = heading.removeprefix('# ')
    separator = ': ' if english else '　'
    number, _, title = heading.partition(separator)
    return slug, number, title, body.strip()


def url(slug, preview=False, prefix=''):
    return f'#chapter-{slug}' if preview else f'{prefix}chapters/{slug}/'


def language_link(english, slug=None):
    if slug:
        target = f'../../../chapters/{slug}/' if english else f'../../en/chapters/{slug}/'
    else:
        target = '../' if english else 'en/'
    label, lang = ('中文', 'zh-Hans') if english else ('English', 'en')
    return f'<a href="{target}" lang="{lang}" hreflang="{lang}">{label}</a>'


def chapter_navigation(index, preview, *, top=False, english=False, bilingual=False):
    previous, contents, following = (
        ('Previous', 'Contents', 'Next') if english else ('上一章', '目录', '下一章')
    )
    links = []
    if index:
        previous_url = url(SLUGS[index - 1], preview, '../../')
        links.append(f'<a rel="prev" href="{previous_url}">{previous}</a>')
    toc = '#contents' if preview else '../../#contents'
    links.append(f'<a href="{toc}">{contents}</a>')
    if index + 1 < len(SLUGS):
        next_url = url(SLUGS[index + 1], preview, '../../')
        links.append(f'<a rel="next" href="{next_url}">{following}</a>')
    if bilingual and top:
        links.append(language_link(english, SLUGS[index]))
    css_class = 'navigation navigation-top' if top else 'navigation'
    label = '页首章节导航' if top else '章末章节导航'
    if english:
        label = 'Chapter navigation'
    return f'<nav class="{css_class}" aria-label="{label}">' + ''.join(links) + '</nav>'


def chapter_discussion(slug, english=False):
    title = 'Chapter discussion' if english else '本章讨论'
    description = ('Contains spoilers for this chapter. Use a GitHub account to comment or react.'
                   if english else '含本章剧透。使用 GitHub 账号评论或点赞。')
    lang = 'en' if english else 'zh-CN'
    return f'''<section class="chapter-discussion" aria-labelledby="discussion-title">
      <h2 id="discussion-title">{title}</h2>
      <p>{description}</p>
      <script src="https://giscus.app/client.js"
        data-repo="knightwh/worlds"
        data-repo-id="R_kgDOV9yxnA"
        data-category="Announcements"
        data-category-id="DIC_kwDOV9yxnM4DMIx5"
        data-mapping="specific"
        data-term="worlds-{slug}"
        data-strict="1"
        data-reactions-enabled="1"
        data-theme="preferred_color_scheme"
        data-lang="{lang}"
        data-loading="lazy"
        crossorigin="anonymous" async></script>
    </section>'''


def download_link(prefix='', english=False):
    filename, label, target = (
        ('Worlds.txt', 'Download the novel (TXT)', 'worlds-full-en.txt') if english
        else ('世界之外.txt', '下载全文 TXT', 'worlds-full.txt')
    )
    return f'<a class="download-link" href="{prefix}assets/{target}" download="{filename}">{label}</a>'


def epilogue_appendix(asset_prefix, english=False):
    heading = 'Appendix' if english else '附录'
    format_label = ' (PDF)' if english else '（英文 PDF）'
    return f'''<aside class="book-appendix" aria-labelledby="appendix-title">
      <h2 id="appendix-title">{heading}</h2>
      <p><a href="{asset_prefix}assets/beyond-replacement.pdf"><cite lang="en">Beyond Replacement: An Expansion Economy for Human–AI Co-evolution</cite>{format_label}</a></p>
      <p>{download_link(asset_prefix, english)}</p>
    </aside>'''


def embedded_image(filename):
    data = b64encode((ROOT / 'assets' / filename).read_bytes()).decode('ascii')
    return f'data:image/webp;base64,{data}'


def chapter(entry, index, preview=False, english=False):
    slug, number, title, body = entry
    asset_prefix = '../../../' if english else '../../'
    label = f'<div class="chapter-number">{escape(number)}</div>' if title else ''
    paragraphs = []
    for paragraph in re.split(r'\n[ \t]*\n(?:[ \t]*\n)*', body):
        separator = ' class="break"' if re.fullmatch(r'[⸻—–＊*·\-\s]+', paragraph) else ''
        paragraphs.append(f'<p{separator}>{escape(paragraph)}</p>')
    filename = f'chapter-{slug}.webp'
    image = embedded_image(filename) if preview else f'{asset_prefix}assets/{filename}'
    description = ENGLISH_ILLUSTRATIONS[slug] if english else ILLUSTRATION_DESCRIPTIONS[slug]
    illustration = (
        f'<figure class="chapter-illustration"><img src="{image}" width="1536" height="1024" '
        f'alt="{escape(description)}"></figure>'
    )
    visibility = ' hidden' if preview else ''
    return f'''<article class="reader" id="chapter-{slug}"{visibility}>
      <header>{label}<h1 tabindex="-1">{escape(title or number)}</h1></header>
      {illustration}
      <div class="prose">{''.join(paragraphs)}</div>
      {epilogue_appendix(asset_prefix, english) if slug == 'epilogue' and not preview else ''}
      {chapter_navigation(index, preview, english=english)}
      {'' if preview else chapter_discussion(slug, english)}
    </article>'''


def contents_section(chapters, preview, english, asset_prefix='', chapter_prefix='',
                     section_id='contents'):
    label = 'Contents' if english else '目录'
    language = ' lang="en"' if english else ''
    entries = []
    for slug, number, title, _ in chapters:
        chapter_label = f'<span>{escape(number)}</span>{escape(title)}' if title else escape(number)
        entries.append(f'<li><a href="{url(slug, preview, chapter_prefix)}">{chapter_label}</a></li>')
    return f'''<section class="contents" id="{section_id}"{language}>
        <h2>{label}</h2>
        <ol>{''.join(entries)}</ol>
        {'' if preview else download_link(asset_prefix, english)}
      </section>'''


def homepage(cover, chapters, preview=False, english=False, english_chapters=None):
    summary = ENGLISH_SUMMARY if english else SUMMARY
    title = 'Worlds' if english else '世界之外'
    subtitle = '<div class="english" lang="en">Worlds</div>' if not english else ''
    start = 'Start reading' if english else '开始阅读'
    asset_prefix = '../' if english else ''
    english_summary = ''
    english_start = ''
    english_contents = ''
    if english_chapters:
        english_summary = f'<p class="summary" lang="en">{ENGLISH_SUMMARY}</p>'
        english_start = f'<a class="start" lang="en" href="{url(SLUGS[0], prefix="en/")}">Start reading in English</a>'
        english_contents = contents_section(english_chapters, False, True,
                                            chapter_prefix='en/', section_id='english-contents')
    return f'''<div id="home">
      <section class="hero">
        <img src="{cover}" alt="" width="1672" height="941">
        <div class="hero-copy">
          {subtitle}
          <h1>{title}</h1>
          <p class="summary">{summary}</p>
          {english_summary}
          <div class="start-links">
            <a class="start" href="{url(SLUGS[0], preview)}">{start}</a>
            {english_start}
          </div>
        </div>
      </section>
      {contents_section(chapters, preview, english, asset_prefix)}
      {english_contents}
    </div>'''


THEME_SCRIPT = """<script>
(() => {
  const key = 'worlds-theme';
  const root = document.documentElement;
  let theme = 'system';
  try {
    const saved = localStorage.getItem(key);
    if (saved === 'light' || saved === 'dark') theme = saved;
  } catch {}

  function apply() {
    if (theme === 'system') root.removeAttribute('data-theme');
    else root.dataset.theme = theme;
  }

  function syncDiscussion(frame) {
    if (!frame || !frame.contentWindow) return;
    const setting = theme === 'system' ? 'preferred_color_scheme' : theme;
    frame.contentWindow.postMessage({ giscus: { setConfig: { theme: setting } } },
                                    'https://giscus.app');
  }

  apply();
  document.addEventListener('load', event => {
    if (event.target.matches?.('iframe.giscus-frame')) syncDiscussion(event.target);
  }, true);
  document.addEventListener('DOMContentLoaded', () => {
    const select = document.querySelector('#theme-select');
    select.value = theme;
    select.parentElement.hidden = false;
    syncDiscussion(document.querySelector('iframe.giscus-frame'));
    select.addEventListener('change', () => {
      theme = select.value;
      apply();
      try { localStorage.setItem(key, theme); } catch {}
      syncDiscussion(document.querySelector('iframe.giscus-frame'));
    });
  });
})();
</script>"""


def theme_control(english):
    label, system, light, dark = (
        ('Theme', 'System', 'Light', 'Dark') if english else ('主题', '跟随系统', '浅色', '深色')
    )
    return f'''<label class="theme-control" hidden>{label}
      <select id="theme-select">
        <option value="system">{system}</option>
        <option value="light">{light}</option>
        <option value="dark">{dark}</option>
      </select>
    </label>'''



def document(title, body, styles, home='./', tail='', header_navigation='', english=False):
    contents = 'Contents' if english else '目录'
    navigation = header_navigation or f'<a href="#contents">{contents}</a>'
    lang = 'en' if english else 'zh-Hans'
    brand = 'Worlds' if english else '世界之外'
    summary = ENGLISH_SUMMARY if english else SUMMARY
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{summary}">
<title>{escape(title)}</title>
{THEME_SCRIPT}
{styles}
</head>
<body>
<header class="top">
  <a class="brand" href="{home}">{brand}</a>
  <div class="top-controls">
    {navigation}
    {theme_control(english)}
  </div>
</header>
<main>{body}</main>
{tail}
</body>
</html>
'''


def build_edition(english, bilingual, stylesheet):
    directory = ROOT / 'en' if english else ROOT
    directory.mkdir(exist_ok=True)
    chapters = [load_chapter(slug, english) for slug in SLUGS]
    manuscript_dir = ROOT / 'manuscript' / 'en' if english else ROOT / 'manuscript'
    full_text = '\n\n'.join(
        '\n'.join(line for line in (manuscript_dir / f'{slug}.txt')
                  .read_text(encoding='utf-8-sig').splitlines() if line.strip())
        for slug in SLUGS
    )
    filename = 'worlds-full-en.txt' if english else 'worlds-full.txt'
    (ROOT / 'assets' / filename).write_text(full_text + '\n', encoding='utf-8')

    asset_prefix = '../' if english else ''
    site_title = 'Worlds' if english else '世界之外'
    home_title = site_title if english else '世界之外 · Worlds'
    contents = 'Contents' if english else '目录'
    navigation = f'<nav class="navigation navigation-top"><a href="#contents">{contents}</a>'
    if bilingual:
        navigation += language_link(english)
    navigation += '</nav>'
    english_chapters = [load_chapter(slug, True) for slug in SLUGS] if bilingual and not english else None
    home = document(home_title, homepage(f'{asset_prefix}assets/cover.webp', chapters, english=english,
                                       english_chapters=english_chapters),
                    f'<link rel="stylesheet" href="{asset_prefix}{stylesheet}">',
                    header_navigation=navigation, english=english)
    (directory / 'index.html').write_text(home, encoding='utf-8')
    for index, entry in enumerate(chapters):
        slug, number, title, _ = entry
        chapter_dir = directory / 'chapters' / slug
        chapter_dir.mkdir(parents=True, exist_ok=True)
        page = document(f'{title or number} · {site_title}', chapter(entry, index, english=english),
                        f'<link rel="stylesheet" href="../../{asset_prefix}{stylesheet}">',
                        '../../', english=english,
                        header_navigation=chapter_navigation(index, False, top=True,
                                                             english=english, bilingual=bilingual))
        (chapter_dir / 'index.html').write_text(page, encoding='utf-8')


def build_site():
    english_dir = ROOT / 'manuscript' / 'en'
    bilingual = english_dir.is_dir()
    css = (ROOT / 'assets' / 'style.css').read_bytes()
    version = sha256(css).hexdigest()[:12]
    stylesheet = f'assets/style.css?v={version}'
    build_edition(False, bilingual, stylesheet)
    if bilingual:
        build_edition(True, bilingual, stylesheet)


def build_preview(path):
    cover = embedded_image('cover.webp')
    css = (ROOT / 'assets/style.css').read_text(encoding='utf-8')
    chapters = [load_chapter(slug) for slug in SLUGS]
    body = homepage(cover, chapters, preview=True)
    body += ''.join(chapter(entry, index, preview=True) for index, entry in enumerate(chapters))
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
                             '#home', tail=script), encoding='utf-8')


if __name__ == '__main__':
    build_site()
    if len(sys.argv) == 2:
        build_preview(Path(sys.argv[1]))
