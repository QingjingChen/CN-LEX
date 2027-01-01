# =============================================================================
# 国家法律法规数据库（https://flk.npc.gov.cn）爬取脚本 —— 初学者版
#
# 这个脚本能做什么？
#   1. --codes    查看官网左侧所有筛选标签（分类、制定机关、时效性）和它们的编号
#   2. --catalog  抓取“目录”：全站（或某一类）每部法律的 id + 标签，存成一张 Excel 能打开的表
#                 —— 以后要找某部法律的 id，就到这张表里查
#   3. --search   按关键词 + 标签检索，只在屏幕上显示结果
#   4. --batch    按关键词 + 标签批量下载：Word 原件、PDF 原件、纯文本、元数据 + 总表 index.csv
#   5. 直接写 id 或网址：下载单部
#
# 准备工作（只需做一次）：
#   pip install requests python-docx
#
# 常用命令（在终端里运行；PY 是 Python 解释器的路径）：
#   PY=~/.venvs/temporallex/bin/python
#   $PY 法律法规数据库爬取.py --codes                                   # 看所有标签和编号
#   $PY 法律法规数据库爬取.py --catalog                                 # 全站目录 → 目录/catalog.csv
#   $PY 法律法规数据库爬取.py --catalog --type 法律                      # 只要“法律”这一类的目录
#   $PY 法律法规数据库爬取.py --search 宪法 --type 宪法                  # 只看列表，不下载
#   $PY 法律法规数据库爬取.py --batch 宪法 --type 宪法                   # 批量下载
#   $PY 法律法规数据库爬取.py --batch "" --type 监察法规                 # 关键词留空 = 这一类全部
#   $PY 法律法规数据库爬取.py --batch "" --type 地方性法规 --org 北京 --year 2026 --status 有效 --nopdf
#   $PY 法律法规数据库爬取.py 2c909fdd678bf17901678bf5a483004b          # 下载单部（传 id 或网址）
#
# 筛选参数（都可以不写；写了几个，就要同时满足几个）：
#   --type   分类，名称或编号都行：宪法 / 法律 / 刑法 / 修正案 / 行政法规 / 监察法规 / 地方法规 / 地方性法规 / 司法解释 …
#   --org    制定机关：全国人大及其常委会 / 全国人大常委会 / 国务院 / 国家监察委员会 / 最高人民法院 / 北京 / 上海 …
#   --status 时效性：有效 / 已修改 / 已废止 / 尚未生效
#   --year   公布年份，例如 2018
#   --out    保存到哪个文件夹
#   --nopdf  不下载 PDF（PDF 很大，宪法正文就有十几 MB）
#   --limit  最多下载多少部（默认 200，防止一不小心下载几万部）
#
# 中途断了怎么办？再运行一次同样的命令即可：已经下载好的文件会自动跳过（断点续传）。
# =============================================================================

import csv          # 写 .csv 表格
import json         # 保存元数据（.json 文件）
import os           # 建文件夹、拼文件路径、判断文件是否存在
import re           # 正则表达式：清洗文字
import sys          # 读取命令行参数
import time         # 两次请求之间暂停一下
from urllib.parse import parse_qs, urlparse   # 从网址里取出 id

import docx         # python-docx：读取 Word 文件里的文字
import requests     # 发送网络请求

# -----------------------------------------------------------------------------
# 一、基本设置
# -----------------------------------------------------------------------------

BASE = "https://flk.npc.gov.cn/law-search"     # 所有接口的公共前缀

# 请求头：告诉服务器“我是从官网页面来的浏览器”。不需要登录，也不需要 Token
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Referer": "https://flk.npc.gov.cn/",
    "Content-Type": "application/json;charset=utf-8",
}

# 时效性：官网用数字表示，这里给每个数字配上中文名
STATUS = {1: "已废止", 2: "已修改", 3: "有效", 4: "尚未生效"}

PAGE_SIZE = 200     # 检索时每页取多少条（实测 500 也可以，200 比较稳妥）


def http(method, url, **kwargs):
    """
    发送网络请求，失败时自动重试。
    官网连续访问久了偶尔会断开连接或超时，这时等一会儿再试：
    第 1 次失败等 10 秒，第 2 次等 30 秒，第 3 次等 60 秒；4 次都失败才真正报错。
    """
    waits = [10, 30, 60]
    for attempt in range(len(waits) + 1):
        try:
            r = requests.request(method, url, **kwargs)
            r.raise_for_status()              # 服务器返回 4xx/5xx 错误时也算失败
            return r
        except requests.RequestException as e:
            if attempt == len(waits):
                raise
            print(f"    网络问题（{type(e).__name__}），{waits[attempt]} 秒后重试……")
            time.sleep(waits[attempt])


# -----------------------------------------------------------------------------
# 二、标签编号表（分类、制定机关）
# -----------------------------------------------------------------------------

def get_enum():
    """
    向官网要“标签编号表”，返回两棵“树”：
      flfgfl —— 法律法规分类（宪法、法律、行政法规、监察法规、地方法规、司法解释 …）
      zdjgfl —— 制定机关（全国人大、国务院、最高人民法院、各省市 …）
    每个节点长这样：{"name": "法律", "codeId": 101, "children": [子节点, ...]}
    """
    r = http("GET", f"{BASE}/search/enumData", headers=HEADERS, timeout=20)
    return r.json()["data"]


def flatten(tree):
    """
    把树“摊平”成列表：每一项是 (名称, 编号, 自己和所有下级的编号列表, 层级)。

    为什么要“所有下级的编号”？
    实测发现：只传父级编号（例如 法律=101、地方法规=221）会查到 0 条！
    必须把下面所有子类的编号一起传（101, 102, 110, 120 …），官网前端也是这么做的。
    """
    result = []

    def collect(node):                       # 收集某个节点自己 + 所有后代的编号
        codes = [node["codeId"]]
        for child in node.get("children") or []:
            codes += collect(child)
        return codes

    def visit(node, level):                  # 依次访问每个节点
        for child in node.get("children") or []:
            result.append((child["name"], child["codeId"], collect(child), level))
            visit(child, level + 1)

    visit(tree, 0)
    return result


def find_codes(flat_list, wanted):
    """
    根据名称（如“法律”）或编号（如“101”）找出要传给接口的编号列表。
    有重名的（比如好几个“修改、废止的决定”），取第一个，也就是层级最高的那个；
    要指定某一个，就写它的编号（--codes 能看到）。
    """
    if wanted is None:
        return []
    for name, code, codes, level in flat_list:
        if wanted == name or wanted == str(code):
            return codes
    if wanted.isdigit():                      # 标签表里没有、但官网实际在用的编号（如 9999 = 未归到省份的市级法规）
        return [int(wanted)]
    raise SystemExit(f"找不到标签：{wanted}。先运行  --codes  看看有哪些标签可以用。")


def code_to_name(flat_list):
    """“编号 → 名称”对照字典，用来把检索结果里的编号翻译成中文。"""
    return {code: name for name, code, codes, level in flat_list}


def print_codes(enum):
    """打印所有标签和编号，缩进表示上下级。"""
    for title, key in (("【法律法规分类】 --type", "flfgfl"), ("【制定机关】 --org", "zdjgfl")):
        print("\n" + title)
        for name, code, codes, level in flatten(enum[key]):
            print("    " * level + f"{name} = {code}")
    print("\n【时效性】 --status")
    for num, name in STATUS.items():
        print(f"{name} = {num}")
    print("\n【公布年份】 --year  直接写年份，例如 2018")


# -----------------------------------------------------------------------------
# 三、检索
# -----------------------------------------------------------------------------

def clean(text):
    """去掉标题里的高亮标签 <em class='highlight'>…</em>，只留文字。"""
    return re.sub(r"<[^>]+>", "", text or "")


def search(keyword="", page=1, type_codes=None, org_codes=None, status=None, year=None):
    """
    检索一页结果。两个坑：
      ① 请求里的字段一个都不能少，少了会报“系统异常”；
      ② orderByParam 必须是 {...} 对象，写成字符串也会报错。
    """
    body = {
        "searchContent": keyword,             # 关键词；"" 表示不限关键词
        "searchRange": 1,                     # 在哪找关键词：1=标题，2=正文
        "searchType": 2,                      # 1=精确匹配，2=模糊匹配
        "flfgCodeId": type_codes or [],       # 分类编号列表
        "zdjgCodeId": org_codes or [],        # 制定机关编号列表
        "sxx": [status] if status else [],    # 时效性
        "gbrqYear": [year] if year else [],   # 公布年份
        "gbrq": [],                           # 公布日期区间（不用）
        "sxrq": [],                           # 施行日期区间（不用）
        "orderByParam": {"order": "-1", "sort": ""},   # 默认排序
        "pageNum": page,                      # 第几页
        "pageSize": PAGE_SIZE,                # 每页多少条
    }
    r = http("POST", f"{BASE}/search/list", json=body, headers=HEADERS, timeout=60)
    result = r.json()
    for row in result.get("rows", []):
        row["title"] = clean(row["title"])
    return result


def search_all(keyword="", **filters):
    """一页一页地翻，直到取完所有结果。返回 (结果列表, 官网报告的总数)。"""
    rows, page = [], 1
    while True:
        result = search(keyword, page=page, **filters)
        batch = result.get("rows", [])
        rows += batch
        total = result.get("total") or 0
        if not batch or len(rows) >= total:   # 取完了（或者这一页是空的）
            # 去重：翻到很深的页数时，官网偶尔会把同一部法律返回两次
            unique = list({r["bbbs"]: r for r in rows}.values())
            if len(unique) < len(rows):
                print(f"提示：去掉了 {len(rows) - len(unique)} 条重复。结果很多时可能也漏了几条，"
                      f"可以加上 --type 或 --year 分批抓，会更完整。")
            return unique, total
        page += 1
        time.sleep(0.5)                       # 翻页之间歇一下


def row_labels(r, type_name, org_name):
    """把检索结果里的一条，整理成带中文标签的一行（用于目录表）。"""
    return {
        "bbbs(id)": r["bbbs"],
        "标题": r["title"],
        "法律性质": r.get("flxz"),
        "分类": type_name.get(r.get("flfgCodeId"), r.get("flfgCodeId")),
        "制定机关": r.get("zdjgName"),
        "制定机关分类": org_name.get(r.get("zdjgCodeId"), r.get("zdjgCodeId")),
        "公布日期": r.get("gbrq"),
        "施行日期": r.get("sxrq"),
        "公布年份": (r.get("gbrq") or "")[:4],
        "时效性": STATUS.get(r.get("sxx"), r.get("sxx")),
        "详情页": f"https://flk.npc.gov.cn/detail?id={r['bbbs']}",
    }


def write_csv(path, rows):
    """写 csv 表格。encoding="utf-8-sig" 让 Excel 打开时中文不乱码。"""
    if not rows:
        return
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


# -----------------------------------------------------------------------------
# 四、详情与下载
# -----------------------------------------------------------------------------

def get_details(bbbs):
    """
    取一部法律的详细信息。bbbs 就是这部法律的 id（32 位字母数字）。
    内容包括：标题、公布日期、施行日期、时效性、制定机关、
              lsyg（历次版本）、content（章节目录）等。
    """
    r = http("GET", f"{BASE}/search/flfgDetails", params={"bbbs": bbbs}, headers=HEADERS, timeout=30)
    result = r.json()
    if result.get("code") != 200:
        raise RuntimeError(result.get("msg"))
    return result["data"]


def download(bbbs, save_path, fmt="docx"):
    """
    下载原件。fmt="docx" 是 Word，fmt="pdf" 是 PDF。
    官网先给一个临时下载链接（1 小时内有效），再用这个链接下载文件。
    返回结果里还有一个 urlIn，那是官网内网地址，外面访问不了，不要用。
    """
    r = http("GET", f"{BASE}/download/pc", params={"format": fmt, "bbbs": bbbs, "fileId": ""},
                     headers=HEADERS, timeout=30)
    url = r.json()["data"]["url"]             # 临时下载链接
    file = http("GET", url, timeout=180)     # 真正下载文件
    with open(save_path, "wb") as f:          # "wb" = 以二进制方式写入
        f.write(file.content)


def safe_filename(title):
    """把标题里不能出现在文件名中的字符（如 / : * ?）换成下划线。"""
    return re.sub(r'[\\/:*?"<>|\n]', "_", title).strip()


def save_one(bbbs, folder=".", pdf=True):
    """
    下载一部法律，存 4 个文件：
      xxx.json  元数据（全部字段，原样保存）
      xxx.docx  Word 原件
      xxx.pdf   PDF 原件（加 --nopdf 就不下载）
      xxx.txt   纯文本（从 Word 里提取的文字）
    已经存在的文件会跳过，所以中断后重跑可以接着下载。
    """
    os.makedirs(folder, exist_ok=True)        # 文件夹不存在就新建
    info = get_details(bbbs)
    # 文件名 = 标题 + 公布日期，避免同名的不同版本互相覆盖
    base = os.path.join(folder, safe_filename(f"{info['title']}_{info.get('gbrq') or '无日期'}"))

    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)

    # 已经有 .docx 或 .doc（老式 Word）就不再下载
    if not os.path.exists(base + ".docx") and not os.path.exists(base + ".doc"):
        download(bbbs, base + ".docx", "docx")
    if pdf and not os.path.exists(base + ".pdf"):
        download(bbbs, base + ".pdf", "pdf")

    if not os.path.exists(base + ".txt"):
        with open(base + ".txt", "w", encoding="utf-8") as f:
            f.write(word_to_text(base))

    return info, base


def word_to_text(base):
    """
    从 Word 文件里取出文字。
    大多数文件是新式 .docx，用 python-docx 读取；
    少数老文件（比如 1999 年的）官网存的其实是老式 .doc，python-docx 读不了：
    这时把扩展名改成 .doc，再用 macOS 自带的 textutil 工具转成文字。
    """
    import subprocess
    if os.path.exists(base + ".docx"):
        try:
            return "\n".join(p.text for p in docx.Document(base + ".docx").paragraphs if p.text.strip())
        except Exception:
            os.rename(base + ".docx", base + ".doc")      # 其实是老式 .doc，改回正确的扩展名
    out = subprocess.run(["textutil", "-convert", "txt", "-stdout", base + ".doc"],
                         capture_output=True, text=True, check=True).stdout
    return "\n".join(line.strip() for line in out.splitlines() if line.strip())


# -----------------------------------------------------------------------------
# 五、命令行：读取你在终端里输入的参数
# -----------------------------------------------------------------------------

def get_option(args, name, default=None):
    """读取 “--name 值” 这种参数。例如 --year 2018 → "2018"。没写就返回 default。"""
    if name in args:
        return args[args.index(name) + 1]
    return default


def read_filters(args, enum):
    """把 --type / --org / --status / --year 翻译成接口需要的编号。"""
    types, orgs = flatten(enum["flfgfl"]), flatten(enum["zdjgfl"])
    status_text = get_option(args, "--status")
    status = {name: num for num, name in STATUS.items()}.get(status_text, status_text)
    year = get_option(args, "--year")
    filters = dict(
        type_codes=find_codes(types, get_option(args, "--type")),
        org_codes=find_codes(orgs, get_option(args, "--org")),
        status=int(status) if status else None,
        year=int(year) if year else None,
    )
    return filters, code_to_name(types), code_to_name(orgs)


def main():
    args = sys.argv[1:]                       # 你在脚本名后面输入的所有内容
    if not args:
        print("用法见文件开头的注释。例如： --codes   --catalog   --search 宪法   --batch 宪法 --type 宪法")
        return

    # 1) 查看所有标签和编号
    if args[0] == "--codes":
        print_codes(get_enum())
        return

    # 2) 目录 / 检索 / 批量下载 都要先检索
    if args[0] in ("--catalog", "--search", "--batch"):
        # 关键词：紧跟在命令后面、而且不是以 -- 开头的那个词；没有就是 ""（不限）
        keyword = args[1] if len(args) > 1 and not args[1].startswith("--") else ""
        filters, type_name, org_name = read_filters(args, get_enum())
        rows, total = search_all(keyword, **filters)
        print(f"官网显示共 {total} 部，实际取到 {len(rows)} 部")

        # 2a) 目录：只保存 id 和标签，不下载正文（全站几分钟就能抓完）
        if args[0] == "--catalog":
            path = get_option(args, "--out", "目录/catalog.csv")
            write_csv(path, [row_labels(r, type_name, org_name) for r in rows])
            print(f"目录已保存：{path}（用 Excel 打开，“bbbs(id)”那一列就是 id）")
            return

        # 2b) 检索：只在屏幕上显示前 50 条
        if args[0] == "--search":
            for r in rows[:50]:
                x = row_labels(r, type_name, org_name)
                print(x["bbbs(id)"], x["公布日期"], x["时效性"], x["分类"], x["制定机关"] or "", x["标题"])
            if len(rows) > 50:
                print("……只显示前 50 部。要全部列表用 --catalog，要下载用 --batch")
            return

        # 2c) 批量下载
        limit = int(get_option(args, "--limit", "200"))
        if len(rows) > limit:
            print(f"结果有 {len(rows)} 部，超过 --limit {limit}，只下载前 {limit} 部。需要更多就加大 --limit。")
            rows = rows[:limit]
        folder = get_option(args, "--out") or keyword or get_option(args, "--type") or "下载"
        pdf = "--nopdf" not in args

        table = []                            # 总表 index.csv 的每一行
        for i, r in enumerate(sorted(rows, key=lambda x: x.get("gbrq") or ""), 1):
            try:
                info, base = save_one(r["bbbs"], folder, pdf)
                versions = info.get("lsyg") or []          # 历次版本；没有就是空
                line = row_labels(r, type_name, org_name)
                line["历次版本数"] = len(versions)
                line["历次版本"] = "；".join(f"{v['gbrq']} {v['title']}" for v in versions)
                line["文件名"] = os.path.basename(base)
                table.append(line)
                print(f"[{i}/{len(rows)}] 已保存：{info.get('gbrq')} {info['title']}")
            except Exception as e:
                print(f"[{i}/{len(rows)}] 失败：{r['title']}（{e}）——重跑同一条命令会再试")
            time.sleep(2)                     # 每部之间停 2 秒，别给官网服务器添麻烦（也能减少被限速）

        write_csv(os.path.join(folder, "index.csv"), table)
        print(f"完成：{len(table)} 部，保存在 {folder}/，总表见 {folder}/index.csv")
        return

    # 3) 下载单部：传网址或 id
    target = args[0]
    bbbs = parse_qs(urlparse(target).query)["id"][0] if target.startswith("http") else target
    info, base = save_one(bbbs, ".", pdf="--nopdf" not in args)
    print("已保存：", info["title"], "| 公布", info.get("gbrq"), "| 施行", info.get("sxrq"),
          "| 时效", STATUS.get(info.get("sxx")))
    print("历次版本：", [(v["gbrq"], v["title"]) for v in (info.get("lsyg") or [])])


# 只有直接运行这个文件时才执行 main()
if __name__ == "__main__":
    main()
