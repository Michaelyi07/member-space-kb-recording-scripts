# -*- coding: utf-8 -*-
"""AC 机械校验：解析 docs/recording_scripts.md 与 docs/demo_data.md，
逐条断言验收标准，并做订单原词逐字对照与脱敏扫描。退出码 0 = 全过。"""
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(__file__).resolve().parent.parent
SCRIPT_MD = BASE / "docs" / "recording_scripts.md"
DEMO_MD = BASE / "docs" / "demo_data.md"

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))


def parse_segments(text: str) -> dict[int, list[list[str]]]:
    """返回 {段号: [行, ...]}，行 = 表格单元格列表。"""
    segs: dict[int, list[list[str]]] = {}
    cur = 0
    for line in text.splitlines():
        m = re.match(r"^## 第 (\d) 段", line)
        if m:
            cur = int(m.group(1))
            segs[cur] = []
            continue
        if cur and line.startswith("|") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if cells and cells[0] not in ("镜头序号", "段"):
                segs[cur].append(cells)
    return segs


def main() -> int:
    script_text = SCRIPT_MD.read_text(encoding="utf-8")
    demo_text = DEMO_MD.read_text(encoding="utf-8")
    segs = parse_segments(script_text)

    # AC1: 共 6 段，每段时长列合计 120-240
    check("AC1a 段数=6", len(segs) == 6, f"实际段数={len(segs)}")
    for n in sorted(segs):
        rows = segs[n]
        durs = [int(r[-1]) for r in rows if r and r[-1].isdigit()]
        total = sum(durs)
        ok = 120 <= total <= 240
        m = re.search(r"时长合计：.*= \*\*(\d+) 秒\*\*", script_text.split(f"## 第 {n} 段")[1].split("## 第")[0])
        declared = int(m.group(1)) if m else None
        check(
            f"AC1b 第{n}段时长合计={total}s 在120-240区间",
            ok and declared == total,
            f"镜头数={len(durs)} 声明值={declared}",
        )

    # AC2: 第 5 段包含选择大改并勾选通知岗位的镜头
    seg5 = [" | ".join(r) for r in segs.get(5, [])]
    hit5 = [r for r in seg5 if "大改" in r and "勾选" in r and "岗位" in r]
    check("AC2 第5段含大改+勾选通知岗位镜头", bool(hit5), hit5[0][:80] if hit5 else "未命中")

    # AC3: 第 6 段包含逐条确认后入库的镜头
    seg6 = [" | ".join(r) for r in segs.get(6, [])]
    hit6 = [r for r in seg6 if "逐条确认" in r and "入库" in r]
    check("AC3 第6段含逐条确认后入库镜头", bool(hit6), hit6[0][:80] if hit6 else "未命中")

    # AC4: 演示数据全部虚构 —— 5 条目 + 1 SOP + 1 交接草稿，且脱敏扫描无真实标识
    entries = re.findall(r"^### 条目 \d", demo_text, flags=re.M)
    check("AC4a 知识条目=5", len(entries) == 5, f"实际={len(entries)}")
    check("AC4b SOP=1", demo_text.count("## 二、SOP（1 份）") == 1)
    check("AC4c 离职交接文档草稿=1", demo_text.count("## 三、离职交接文档草稿") == 1)
    phones = re.findall(r"1[3-9]\d{9}", demo_text)
    emails = re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", demo_text)
    real_brands = [b for b in ("腾讯", "阿里巴巴", "字节跳动", "华为", "百度", "美团", "京东", "万科", "链家") if b in demo_text]
    check("AC4d 脱敏扫描：无手机号/邮箱/真实企业名", not phones and not emails and not real_brands,
          f"phone={phones} email={emails} brand={real_brands}")

    # 投标承诺的机械核对：每段 ≥1〔放大〕≥1〔停顿〕；六列表头逐字
    for n in sorted(segs):
        blob = " ".join(" | ".join(r) for r in segs[n])
        check(f"承诺 第{n}段含〔放大〕≥1", blob.count("〔放大〕") >= 1, f"count={blob.count('〔放大〕')}")
        check(f"承诺 第{n}段含〔停顿〕≥1", blob.count("〔停顿〕") >= 1, f"count={blob.count('〔停顿〕')}")
    headers = re.findall(r"^\| 镜头序号 \| 画面 \| 操作 \| 旁白全文 \| 字幕要点 \| 时长秒数 \|", script_text, flags=re.M)
    check("表格六列表头逐字（镜头序号/画面/操作/旁白全文/字幕要点/时长秒数）", len(headers) == 6, f"命中={len(headers)}")

    # 订单原词逐字对照（E233 闸）
    terms = ["知识库", "SOP", "题库", "空间与目录树", "条目编辑页", "标题", "正文", "出处",
             "适用岗位", "可见范围", "有效期", "负责人", "版本历史", "变更说明", "审定状态",
             "新建条目", "提交审核", "退回并写意见", "到期复审提醒", "续期", "修订", "归档",
             "小改", "大改", "勾选需通知的岗位", "离职交接文档草稿", "知识萃取 Agent",
             "逐条确认", "入库", "复核队列", "不得直接对外发送", "AI 不计算金额",
             "知识管理员", "录屏脚本", "演示数据清单"]
    missing = [t for t in terms if t not in script_text]
    check("订单原词逐字对照全部命中", not missing, f"缺失={missing}")

    # 汇总
    fails = [r for r in results if not r[1]]
    for name, ok, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" —— {detail}" if detail and not ok else ""))
    print(f"\n共 {len(results)} 项断言，通过 {len(results) - len(fails)}，失败 {len(fails)}")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
