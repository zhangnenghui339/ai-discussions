"""Sync authorised discussion files from the private repository, then refuse unsafe content."""
from pathlib import Path
import argparse
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = Path('/root/claude-workspace/personal-ai-context/temp-ai-discussions/founder-diagnosis')
DST = ROOT / 'founder-diagnosis'

# Files kept out of the public copy on purpose. See README's 公开边界 table.
EXCLUDE = {'context.md', '2026-12-17-session-handoff.md'}

# Rewrites applied after copying, so an upstream edit cannot silently republish the figures.
REDACTIONS = {
    'discussions/gemini.md': [
        ('存款 60 万、月固定支出约 1.8 万（未含社保/医疗）、10 万余额触发求职，理论安全跑道约 20–24 个月。',
         '存款与月固定支出的具体数字不公开（见隐私说明）；按本人设定的求职触发线计算，理论安全跑道约 20–24 个月。'),
        ('**动用存款本金**（须严格限额如 5–15 万并防假数据/降权风险）',
         '**动用存款本金**（须严格限额，并防假数据/降权风险）'),
        ('① 动用 5–15 万存款收购改造已有流水的微型老资产',
         '① 动用一笔有上限的存款本金收购改造已有流水的微型老资产'),
    ],
    'discussions/2026-12-16-ai-web-vs-shopify.md': [
        (re.compile(r'\[Gemini 第 11～12 轮原文快照\]\(https://github\.com/[^)]*\)'),
         'Gemini 第 11～12 轮原文快照（原始快照在私有仓库，公开版见本仓库 `founder-diagnosis/discussions/gemini.md`）'),
    ],
    'README.md': [
        ('2. [context.md](context.md)：完整交接底稿（历史问答、个人能力、约束、偏好、待验证盲点）。',
         '2. `context.md`（完整交接底稿：历史问答、个人能力、约束、偏好、待验证盲点）**不在公开版中**'
         '——它含个人财务与完整履历事实，按隐私边界保留在私有仓库。本人会在需要时单独提供。'
         '公开版请改以 `status.md` 与各讨论日志为准。'),
    ],
    'status.md': [
        (re.compile(r'- 📌 \*\*新会话从这里开始\*\*：\[2026-12-17-session-handoff\.md\][^\n]*'),
         '- 📌 本轮会话交接文件（`2026-12-17-session-handoff.md`）含本地路径与内部工具配置，**不在公开版中**。'),
    ],
}

# Applied to every Markdown file: server-local paths say nothing useful publicly.
GLOBAL_REDACTIONS = [
    (re.compile(r'`/root/[^`]*`'), '`（服务器本地路径，不公开）`'),
]

# Anything matching these must never reach the public copy.
FORBIDDEN = [
    (r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', '邮箱地址'),
    (r'/root/', '本地绝对路径'),
    (r'personal-ai-context', '私有仓库引用'),
    (r'存款 ?60|月固定支出约 ?1\.8|房贷|日常开销约', '个人财务数字'),
]


def sources():
    for path in sorted(SRC.rglob('*')):
        if path.is_file() and path.name not in EXCLUDE:
            yield path, path.relative_to(SRC).as_posix()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--go', action='store_true', help='write the files; otherwise only report')
    args = ap.parse_args()

    planned, applied = [], []
    for src, rel in sources():
        dst = DST / rel
        text = src.read_text(encoding='utf-8') if src.suffix in {'.md', '.csv'} else None
        if text is not None:
            for old, new in GLOBAL_REDACTIONS + REDACTIONS.get(rel, []):
                before = text
                text = old.sub(new, text) if isinstance(old, re.Pattern) else text.replace(old, new)
                if text != before:
                    applied.append(f'{rel}: {new[:28]}…')
        current = dst.read_text(encoding='utf-8') if dst.is_file() and text is not None else None
        if text is None:
            changed = not dst.is_file() or dst.read_bytes() != src.read_bytes()
        else:
            changed = current != text
        if changed:
            planned.append(rel)
        if args.go:
            dst.parent.mkdir(parents=True, exist_ok=True)
            if text is None:
                shutil.copy2(src, dst)
            else:
                dst.write_text(text, encoding='utf-8')

    stale = [p.relative_to(DST).as_posix() for p in DST.rglob('*')
             if p.is_file() and not (SRC / p.relative_to(DST)).is_file()]

    failures = []
    for path in sorted(DST.rglob('*')) if args.go else []:
        if not path.is_file():
            continue
        body = path.read_text(encoding='utf-8', errors='replace')
        for pattern, label in FORBIDDEN:
            for hit in re.finditer(pattern, body):
                line = body.count('\n', 0, hit.start()) + 1
                failures.append(f'{path.relative_to(ROOT)}:{line} {label}：{hit.group(0)}')

    for rel in planned:
        print(('更新 ' if args.go else '将更新 ') + rel)
    for note in applied:
        print('  脱敏 ' + note)
    for rel in stale:
        print(f'⚠ 公开副本里有上游已删除或被排除的文件，需手工确认：{rel}')
    if not planned:
        print('没有需要同步的改动。')

    if failures:
        print('\n✗ 同步后扫描发现不应公开的内容，请修掉后重跑（已写入的文件请勿提交）：', file=sys.stderr)
        for f in failures:
            print('  ' + f, file=sys.stderr)
        return 1
    if args.go:
        print('\n✓ 扫描通过。接着运行 python3 scripts/build_index.py')
    else:
        print('\n预演完成，加 --go 实际写入。')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
