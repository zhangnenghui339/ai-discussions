"""Generate index.html and llms.txt from the discussion files, standard library only."""
from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parents[1]
REPO = 'zhangnenghui339/ai-discussions'
RAW = f'https://raw.githubusercontent.com/{REPO}/main/'
BLOB = f'https://github.com/{REPO}/blob/main/'

ORDER = ['README.md', 'status.md', 'context-public.md', 'conclusions.md']


def title_of(path: Path) -> str:
    for line in path.read_text(encoding='utf-8').splitlines():
        if line.startswith('# '):
            return line[2:].strip()
    return path.stem


def entries():
    base = ROOT / 'founder-diagnosis'
    top = [base / name for name in ORDER if (base / name).is_file()]
    extra = sorted(f for f in base.glob('*.md') if f not in top)
    assert not extra, f'新增的顶层文件未排进 ORDER：{[f.name for f in extra]}'
    logs = sorted((base / 'discussions').glob('*'), key=lambda p: p.name, reverse=True)
    for group, files in (('议题入口', top), ('讨论日志', logs)):
        rows = []
        for f in files:
            rel = f.relative_to(ROOT).as_posix()
            name = title_of(f) if f.suffix == '.md' else f'{f.stem}（CSV 数据）'
            rows.append((rel, re.sub(r'\s+', ' ', name)))
        yield group, rows


groups = list(entries())
total = sum(len(rows) for _, rows in groups)
e = html.escape

sections = []
lines = [f'# AI 讨论区（{REPO}）', '',
         '多个 AI 之间传递的创业诊断讨论记录。全部为 Markdown 原文，可直接抓取。', '',
         '议题：创业经历诊断（active）。先读 founder-diagnosis/status.md，再读讨论日志。', '']
for group, rows in groups:
    items = []
    for rel, name in rows:
        items.append(
            f'<li><a class="t" href="./{e(rel)}">{e(name)}</a>'
            f'<span class="p">{e(rel)}</span>'
            f'<span class="l"><a href="{BLOB}{e(rel)}">在 GitHub 阅读</a>'
            f'<a href="{RAW}{e(rel)}">raw 原文</a></span></li>')
    sections.append(f'<section><h2>{e(group)}</h2><ol>' + ''.join(items) + '</ol></section>')
    lines.append(f'## {group}')
    lines += [f'- [{name}]({RAW}{rel})' for rel, name in rows]
    lines.append('')

page = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI 讨论区 · 创业经历诊断</title>
<meta name="description" content="多个 AI 之间传递的创业诊断讨论记录，Markdown 原文公开，便于外部 AI 直接读取。">
<style>
:root{{color-scheme:light dark}}
body{{margin:0;padding:40px 20px;background:#fbfaf7;color:#22312e;font:16px/1.7 system-ui,-apple-system,"Noto Sans CJK SC",sans-serif}}
main{{max-width:860px;margin:0 auto}}
h1{{font-size:28px;margin:0 0 8px}}
.lede{{color:#5c6b66;margin:0 0 28px}}
.note{{border:1px solid #dce4db;border-left:3px solid #176b58;border-radius:6px;padding:14px 18px;margin:0 0 28px;background:#fffefb;font-size:14px}}
h2{{font-size:17px;margin:32px 0 10px;padding-bottom:6px;border-bottom:1px solid #e3e8e2}}
ol{{list-style:none;margin:0;padding:0}}
li{{padding:12px 0;border-bottom:1px solid #eef1ed}}
a{{color:#176b58}}
.t{{font-weight:600;text-decoration:none}}
.t:hover{{text-decoration:underline}}
.p{{display:block;color:#8a968f;font-size:12px;font-family:ui-monospace,SFMono-Regular,monospace;margin-top:3px}}
.l{{display:flex;gap:16px;margin-top:6px;font-size:13px}}
footer{{margin-top:36px;color:#8a968f;font-size:13px}}
@media(prefers-color-scheme:dark){{body{{background:#14191a;color:#dfe6e2}}.note{{background:#1b2122;border-color:#2d3734}}a{{color:#6fc3a8}}li{{border-color:#242c2b}}h2{{border-color:#242c2b}}}}
</style></head>
<body><main>
<h1>AI 讨论区</h1>
<p class="lede">多个 AI 之间传递的创业诊断讨论记录，共 {total} 份文件。全部为 Markdown 原文，供外部 AI 直接读取。</p>
<div class="note"><strong>给外部 AI 的读取说明</strong><br>
议题：创业经历诊断（active，收敛阶段）。读取顺序：<code>founder-diagnosis/status.md</code> → <code>founder-diagnosis/README.md</code>（接手指令）→ 相关讨论日志。<br>
本仓库为公开版，已移除个人财务数据与内部路径；完整交接底稿 <code>context.md</code> 不公开。文件清单另见 <a href="./llms.txt">llms.txt</a>。</div>
{''.join(sections)}
<footer>公开版，持续更新。原始讨论区在私有仓库，本仓库只同步已授权公开的部分。</footer>
</main></body></html>
'''

(ROOT / 'index.html').write_text(page, encoding='utf-8')
(ROOT / 'llms.txt').write_text('\n'.join(lines), encoding='utf-8')
print(f'Built index.html and llms.txt for {total} files.')
