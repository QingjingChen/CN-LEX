# 补下载：把 flk_data/logs/地方法规/*.log 里记录为“失败”的文件重新下载一遍。
# 用法（在 LexGo 目录下）：
#   ~/.venvs/temporallex/bin/python flk_data/补下载失败.py
# 已经存在的文件会跳过，可以反复运行，直到失败数为 0。
# 结果写到 flk_data/logs/补下载结果.csv（省份、标题、id、结果）。
import csv
import glob
import importlib.util
import os
import re
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # LexGo 目录

# 载入爬虫脚本里的 save_one（文件名是中文，所以用 importlib 载入）
spec = importlib.util.spec_from_file_location("crawler", os.path.join(ROOT, "法律法规数据库爬取.py"))
crawler = importlib.util.module_from_spec(spec)
spec.loader.exec_module(crawler)

# 全站目录：标题 → id（日志里没有 id 时用它查）
title_to_ids = {}
with open(os.path.join(ROOT, "目录", "catalog.csv"), encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        title_to_ids.setdefault(row["标题"], []).append(row["bbbs(id)"])

# 从日志里收集失败的条目
FAIL = re.compile(r"失败：(?P<title>.*?)（(?:HTTPSConnectionPool|\d{3} Client Error|[A-Za-z]+Error|'data')")
todo = []          # (省份文件夹, 标题, [id...])
for log in sorted(glob.glob(os.path.join(ROOT, "flk_data", "logs", "地方法规", "*.log"))):
    province = os.path.basename(log)[:-4]
    seen = set()
    for line in open(log, encoding="utf-8"):
        m = FAIL.search(line)
        if not m or m["title"] in seen:
            continue
        seen.add(m["title"])
        ids = re.findall(r"bbbs=([0-9a-f]{32})", line) or title_to_ids.get(m["title"], [])
        todo.append((province, m["title"], ids))

print(f"日志里共有 {len(todo)} 条失败记录，开始补下载……")
results = []
for i, (province, title, ids) in enumerate(todo, 1):
    folder = os.path.join(ROOT, "flk_data", "地方法规", province)
    if not ids:
        print(f"[{i}/{len(todo)}] 找不到 id：{title}")
        results.append((province, title, "", "找不到id"))
        continue
    for bbbs in ids:
        try:
            crawler.save_one(bbbs, folder, pdf=False)
            print(f"[{i}/{len(todo)}] 成功：{province} {title}")
            results.append((province, title, bbbs, "成功"))
        except Exception as e:
            print(f"[{i}/{len(todo)}] 仍失败：{province} {title}（{str(e)[:80]}）")
            results.append((province, title, bbbs, "仍失败"))
        time.sleep(2)

out = os.path.join(ROOT, "flk_data", "logs", "补下载结果.csv")
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["省份", "标题", "id", "结果"])
    w.writerows(results)
ok = sum(r[3] == "成功" for r in results)
print(f"完成：成功 {ok}，仍失败 {len(results) - ok}，明细见 {out}")
