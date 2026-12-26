#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《虚饰作品》v1.6 日志只读统计脚本（QA 作品集辅助工具，初版）。

用途：对归档日志（_raw）或游戏 logs 目录做只读统计，复核 testcases.md /
report.md 里观察项的次数。不修改文件、不判定缺陷、不自动给出报告结论。

用法（仓库根目录）：
    python scripts/analyze_log.py                      # 默认扫描 _raw
    python scripts/analyze_log.py <文件或目录>...        # 可多个，目录递归 .log / .log.gz
    python scripts/analyze_log.py "…\\logs" --top 15
    python scripts/analyze_log.py _raw --out _raw\\summary.txt

统计项：总行数、ERROR/WARN 条数、固定观察指标次数、ERROR/WARN 归一化 Top N
（数字/UUID 归一；示例行脱敏：用户目录→<USER>、UUID→<UUID>）。
跳过：debug*.log / debug-*.log.gz（避免与运行日志重复计数）；kubejs、telemetry
子目录（KubeJS 的 client/server/startup.log 不是 MC 会话日志）。
"""
import argparse
import collections
import gzip
import io
import os
import re
import sys

UUID_RE = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
USER_RE = re.compile(r"(?i)([A-Z]:\\Users\\)[^\\\s\]\)]+")
HOME_RE = re.compile(r"(/home/)[^/\s]+")
KEEPUP_RE = re.compile(r"Can't keep up! Running (\d+)ms or (\d+) ticks behind")
REC_RE = re.compile(r"^\[[^\]]+\] \[[^\]/]+/(ERROR|WARN)\] \[([^\]]+)\]: (.*)$")
NUM_RE = re.compile(r"\d+(?:\.\d+)?")

METRICS = [
    "Can't keep up!",
    "IM state inconsistent",
    "dead thread",
    "revive instead of reviveCaps",
    "MixinTaintDetector",
    "BufferBuilders have been leaked",
    "成功保存",
    "加入了游戏",
]


def read_text(path):
    if path.endswith(".gz"):
        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
            return f.read()
    with io.open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def sanitize(s):
    s = USER_RE.sub(r"\1<USER>", s)
    s = HOME_RE.sub(r"\1<USER>", s)
    s = UUID_RE.sub("<UUID>", s)
    return s


def normalize(msg):
    msg = UUID_RE.sub("<UUID>", msg)
    msg = NUM_RE.sub("<N>", msg)
    msg = re.sub(r"\s+", " ", msg).strip()
    return msg[:160]


def collect_files(paths):
    files, skipped = [], 0
    for p in paths:
        if os.path.isfile(p):
            files.append(p)
        elif os.path.isdir(p):
            for root, dirs, names in os.walk(p):
                dirs[:] = [d for d in sorted(dirs) if d.lower() not in ("kubejs", "telemetry")]
                for n in sorted(names):
                    if not (n.endswith(".log") or n.endswith(".log.gz")):
                        continue
                    full = os.path.join(root, n)
                    if "debug" in n.lower():
                        skipped += 1
                    else:
                        files.append(full)
        else:
            print("路径不存在，已忽略:", p, file=sys.stderr)
    return files, skipped


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="只读统计 Minecraft 日志（不判缺陷）")
    ap.add_argument("paths", nargs="*", default=None, help="日志文件或目录（默认 _raw）")
    ap.add_argument("--top", type=int, default=10, help="ERROR/WARN 分组 Top N（默认 10）")
    ap.add_argument("--out", help="把统计结果另存为文本（默认只打印到终端）")
    args = ap.parse_args(argv)
    paths = args.paths or ["_raw"]

    files, skipped = collect_files(paths)
    if not files:
        print("未找到 .log / .log.gz 文件:", paths)
        return 2

    out = []
    w = out.append
    w("日志只读统计（analyze_log.py 初版）")
    w("路径: " + "; ".join(paths))
    w("文件: %d 个（跳过 debug 日志 %d 个）" % (len(files), skipped))
    w("")
    w("--- 每文件概览 ---")
    w("%-34s %8s %7s %7s" % ("文件", "行数", "ERROR", "WARN"))
    counts = {m: 0 for m in METRICS}
    keepup_max = (0, 0)
    groups = {"ERROR": collections.Counter(), "WARN": collections.Counter()}
    samples = {"ERROR": {}, "WARN": {}}
    tot_lines = tot_err = tot_warn = 0

    for f in files:
        lines = read_text(f).splitlines()
        err = warn = 0
        for line in lines:
            if "/ERROR]" in line or "/WARN]" in line:
                m = REC_RE.match(line)
                if m:
                    lvl = m.group(1)
                    logger = m.group(2).split("/")[0]
                    key = (logger, normalize(m.group(3)))
                    groups[lvl][key] += 1
                    if key not in samples[lvl]:
                        samples[lvl][key] = sanitize(line)
                    if lvl == "ERROR":
                        err += 1
                    else:
                        warn += 1
            for name in METRICS:
                counts[name] += line.count(name)
            if "Can't keep up!" in line:
                km = KEEPUP_RE.search(line)
                if km:
                    ms, tk = int(km.group(1)), int(km.group(2))
                    if ms > keepup_max[0]:
                        keepup_max = (ms, tk)
        tot_lines += len(lines)
        tot_err += err
        tot_warn += warn
        w("%-34s %8d %7d %7d" % (os.path.basename(f)[:34], len(lines), err, warn))
    w("%-34s %8d %7d %7d" % ("合计", tot_lines, tot_err, tot_warn))
    w("")
    w("--- 固定指标（全量）---")
    for name in METRICS:
        extra = ""
        if name == "Can't keep up!" and keepup_max[0]:
            extra = "（最大 %d ms / %d ticks）" % keepup_max
        w("%-30s %6d 次%s" % (name, counts[name], extra))

    for lvl in ("ERROR", "WARN"):
        w("")
        w("--- %s Top %d（归一化分组，示例已脱敏）---" % (lvl, args.top))
        w("%5s  %-40s %s" % ("次数", "logger", "归一化消息"))
        for (logger, nmsg), n in groups[lvl].most_common(args.top):
            w("%5d  %-40s %s" % (n, logger[:40], nmsg[:110]))
            w("       例: %s" % samples[lvl][(logger, nmsg)][:190])

    report = "\n".join(out)
    print(report)
    if args.out:
        with io.open(args.out, "w", encoding="utf-8") as fh:
            fh.write(report + "\n")
        print("\n已写入:", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
