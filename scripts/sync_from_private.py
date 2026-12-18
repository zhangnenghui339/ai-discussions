"""Sync authorised discussion files from the private repository, then refuse unsafe content.

The private repository is the source of truth. This script copies what may be public,
rewrites what must be blunted, and fails loudly rather than publishing a surprise.
"""
from pathlib import Path
import argparse
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = Path('/root/claude-workspace/personal-ai-context/temp-ai-discussions/founder-diagnosis')
DST = ROOT / 'founder-diagnosis'

# Never published, in any form. See the 公开边界 table in README.md.
EXCLUDE = {'2026-12-17-session-handoff.md'}

# Published only as a derived, redacted file under a different name.
DERIVED = {'context.md': 'context-public.md'}

BANNER = '''> **公开版说明**：本文件由私有仓库的 `context.md` 生成（`scripts/sync_from_private.py`），不是原件。
> **已删除**：个人存款、房贷、月度生活开支的具体数值，以及由其推算的现金流测算；一处第三方负责人的指代已去标识化；指向私有仓库的来源链接改为纯文本。
> **已保留**：目标与约束的定性描述、能力结构与事实边界、全部问答、收敛状态与未决问题池。
> 接手 AI 若需要资金约束的具体数值才能做预算判断，请向本人索取，**不要自行假设数字**。

'''

# Applied to every Markdown file: server-local paths say nothing useful publicly.
GLOBAL_REDACTIONS = [
    (re.compile(r'`/root/[^`]*`'), '`（服务器本地路径，不公开）`'),
]

# Required: every rule here must match, or the sync fails. An upstream rewrite of one of
# these passages must be reviewed by a human before it can reach the public copy.
CONTEXT_REDACTIONS = [
    ('- 隐私：保留与创业决策相关的资金约束和个人自述，不包含联系方式、家庭成员姓名、具体联系人名单等。'
     '本人转交给其他 AI 前可自行删除敏感内容。',
     '- 隐私：不包含联系方式、家庭成员姓名、具体联系人名单等。公开版另已删除个人存款、房贷与月度生活开支的'
     '具体数值及由其推算的现金流测算，相关约束改为定性描述。'),

    ('| 财务状况 | 自述存款 60 万元，月房贷 1 万元，月日常开销约 8000 元 |',
     '| 财务状况 | 有一笔自有存款作为跑道，另有房贷与固定月度生活开支（**具体数值不公开**）|'),

    ('| 风险边界 | 自述可接受最长 24 个月无收入，存款剩 10 万元时开始找工作；两个条件发生冲突时如何处理尚未确定 |',
     '| 风险边界 | 自述可接受最长 24 个月无收入，并设有一条「存款余额触发线」，跌破即开始找工作'
     '（**数值不公开**）；两个条件发生冲突时如何处理尚未确定 |'),

    ('资金情景测算：假定存款全部可支配、无其他收支，24 个月基础生活支出约 43.2 万元，期末余额约 16.8 万元；'
     '保留 10 万元求职储备后，理论额外支出空间为 6.8 万元（平均约 2833 元/月），尚未计入社保、医疗等费用。'
     '**这不是已确认创业预算。**',
     '资金情景测算（**具体数值不公开**）：按本人设定的求职触发线扣除求职储备后，理论安全跑道约 20–24 个月，'
     '而这段时间里可用于验证的额外支出空间**很薄**——按月摊平只相当于一次小额实验的量级，且尚未计入社保、医疗等费用。'
     '**这不是已确认创业预算。** 接手 AI 不要据此自行假设一个预算数字。'),

    ('答：可接受 24 个月无收入；60 万元存款剩 10 万元时开始找工作。月基础开销约 1.8 万元。'
     '具体项目预算和两个触发条件冲突时的优先级未确定。',
     '答：可接受 24 个月无收入；存款跌破自设的触发线即开始找工作（**金额不公开**）。'
     '月基础开销为一个固定数（**不公开**）。具体项目预算和两个触发条件冲突时的优先级未确定。'),

    ('7. 在 24 个月与 10 万余额两个约束下，如何分配 30/90/180 天预算和实际现金流止损？',
     '7. 在「24 个月」与「存款余额触发线」这两个约束下，如何分配 30/90/180 天预算和实际现金流止损？'),

    ('直播多推由紫鸟老板提出并参考 OneStream',
     '直播多推由前合作方的一位负责人提出并参考 OneStream'),

    ('以下为本人 GitHub 知识库的相关文件，仓库为私有，接手 AI 可能无法访问；本文已尽量自包含。',
     '以下为本人 GitHub 知识库的相关文件。**仓库为私有，链接已移除**，接手 AI 无法访问；本文已尽量自包含，'
     '需要原件时向本人索取。'),

    (re.compile(r'^- \[([^\]]+)\]\(https://github\.com/zhangnenghui339/personal-ai-context[^)]*\)$', re.M),
     r'- \1（私有仓库文件，不公开）'),
]

REDACTIONS = {
    'discussions/gemini.md': [
        ('存款 60 万、月固定支出约 1.8 万（未含社保/医疗）、10 万余额触发求职，理论安全跑道约 20–24 个月。',
         '存款与月固定支出的具体数字不公开（见隐私说明）；按本人设定的求职触发线计算，理论安全跑道约 20–24 个月。'),
        ('**动用存款本金**（须严格限额如 5–15 万并防假数据/降权风险）',
         '**动用存款本金**（须严格限额，并防假数据/降权风险）'),
        ('① 动用 5–15 万存款收购改造已有流水的微型老资产',
         '① 动用一笔有上限的存款本金收购改造已有流水的微型老资产'),
        ('仅在底子干净、数据可独立审计且严守资金安全垫（保留 ≥ 10 万求职红线）前提下单独评估是否出价收购。',
         '仅在底子干净、数据可独立审计且严守资金安全垫（保留求职红线以上的余额）前提下单独评估是否出价收购。'),
        ('仅在数据可独立审计且严守 ≥ 10 万求职红线时再单独评估收购。',
         '仅在数据可独立审计且严守求职红线时再单独评估收购。'),
        ('收购全程严守 **≥10 万现金底线**', '收购全程严守 **求职红线以上的现金底线**'),
    ],
    'discussions/claude.md': [
        ('**24 个月 / 10 万余额这套风险边界', '**24 个月 / 存款余额触发线这套风险边界'),
    ],
    'discussions/2026-12-16-ai-web-vs-shopify.md': [
        (re.compile(r'\[Gemini 第 11～12 轮原文快照\]\(https://github\.com/[^)]*\)'),
         'Gemini 第 11～12 轮原文快照（原始快照在私有仓库，公开版见本仓库 `founder-diagnosis/discussions/gemini.md`）'),
    ],
    'README.md': [
        ('2. [context.md](context.md)：完整交接底稿（历史问答、个人能力、约束、偏好、待验证盲点）。',
         '2. [context-public.md](context-public.md)：交接底稿的**公开脱敏版**（历史问答、个人能力、约束、偏好、'
         '待验证盲点；个人财务数值已删除）。原件 `context.md` 保留在私有仓库。'),
    ],
    'status.md': [
        (re.compile(r'- 📌 \*\*新会话从这里开始\*\*：\[2026-12-17-session-handoff\.md\][^\n]*'),
         '- 📌 本轮会话交接文件（`2026-12-17-session-handoff.md`）含本地路径与内部工具配置，**不在公开版中**。'),
    ],
}

# Anything matching these must never reach the public copy.
FORBIDDEN = [
    (r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', '邮箱地址'),
    (r'/root/', '本地绝对路径'),
    (r'personal-ai-context', '私有仓库引用'),
    (r'存款 ?60|60 ?万元存款|月固定支出约 ?1\.8|月基础开销约 ?1\.8|房贷 ?1 ?万|日常开销约 ?8000'
     r'|43\.2 ?万|16\.8 ?万|2833|10 ?万余额|剩 ?10 ?万元|≥ ?10 ?万|10 ?万求职|10 ?万现金'
     r'|保留 ?10 ?万|5[–-]15 ?万存款', '个人财务数字'),
    (r'紫鸟老板', '可识别的第三方个人'),
]


def apply(rules, text, *, require=False, label=''):
    applied = []
    for old, new in rules:
        before = text
        text = old.sub(new, text) if isinstance(old, re.Pattern) else text.replace(old, new)
        if text != before:
            applied.append(new if isinstance(new, str) else str(new))
        elif require:
            shown = old.pattern if isinstance(old, re.Pattern) else old
            raise SystemExit(
                f'✗ {label} 的必需脱敏规则没有匹配到任何内容，上游可能已改写该段落。\n'
                f'  请人工复核后再更新规则，不要跳过：{shown[:70]}…')
    return text, applied


def plan():
    for src in sorted(SRC.rglob('*')):
        if not src.is_file():
            continue
        rel = src.relative_to(SRC).as_posix()
        if rel in EXCLUDE:
            continue
        yield src, DERIVED.get(rel, rel), rel


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--go', action='store_true', help='write the files; otherwise only report')
    args = ap.parse_args()

    changed, notes, targets = [], [], set()
    for src, out, rel in plan():
        dst = DST / out
        targets.add(out)
        if src.suffix in {'.md', '.csv'}:
            text = src.read_text(encoding='utf-8')
            text, _ = apply(GLOBAL_REDACTIONS, text)
            if rel in DERIVED:
                text, hits = apply(CONTEXT_REDACTIONS, text, require=True, label=rel)
                text = BANNER + text
                notes.append(f'  由 {rel} 生成 {out}，应用 {len(hits)} 条必需脱敏规则')
            else:
                text, hits = apply(REDACTIONS.get(rel, []), text)
                for h in hits:
                    notes.append(f'  脱敏 {out}: {h[:30]}…')
            if not dst.is_file() or dst.read_text(encoding='utf-8') != text:
                changed.append(out)
            if args.go:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text(text, encoding='utf-8')
        else:
            if not dst.is_file() or dst.read_bytes() != src.read_bytes():
                changed.append(out)
            if args.go:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)

    stale = sorted(p.relative_to(DST).as_posix() for p in DST.rglob('*')
                   if p.is_file() and p.relative_to(DST).as_posix() not in targets)

    failures = []
    if args.go:
        for path in sorted(DST.rglob('*')):
            if not path.is_file():
                continue
            body = path.read_text(encoding='utf-8', errors='replace')
            for pattern, label in FORBIDDEN:
                for hit in re.finditer(pattern, body):
                    line = body.count('\n', 0, hit.start()) + 1
                    failures.append(f'{path.relative_to(ROOT)}:{line} {label}：{hit.group(0)}')

    for out in changed:
        print(('更新 ' if args.go else '将更新 ') + out)
    for note in notes:
        print(note)
    for rel in stale:
        print(f'⚠ 公开副本里有上游已删除或被排除的文件，需手工确认：{rel}')
    if not changed:
        print('没有需要同步的改动。')

    if failures:
        print('\n✗ 同步后扫描发现不应公开的内容，请修掉后重跑（已写入的文件请勿提交）：', file=sys.stderr)
        for f in failures:
            print('  ' + f, file=sys.stderr)
        return 1
    print('\n✓ 扫描通过。接着运行 python3 scripts/build_index.py' if args.go else '\n预演完成，加 --go 实际写入。')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
