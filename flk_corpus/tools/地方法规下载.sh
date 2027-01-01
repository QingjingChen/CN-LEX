#!/bin/zsh
# 地方法规全量下载：按省份分批（每省一个文件夹）+ 未归到省份的市级法规（官网编号 9999）。
# 已下载的会自动跳过，中断后重新运行即可续跑：
#   cd LexGo && nohup caffeinate -i zsh flk_data/地方法规下载.sh > flk_data/logs/地方法规.log 2>&1 &
cd "$(dirname "$0")/.."   # 切到 LexGo 目录（脚本放在 LexGo/flk_data/ 下）
PY=~/.venvs/temporallex/bin/python
mkdir -p flk_data/logs/地方法规
for p in 北京 天津 河北 山西 内蒙古 辽宁 吉林 黑龙江 上海 江苏 浙江 安徽 福建 江西 山东 河南 湖北 湖南 广东 广西 海南 重庆 四川 贵州 云南 西藏 陕西 甘肃 青海 宁夏 新疆 9999; do
  name=$p; [ "$p" = "9999" ] && name=市级_未归省
  # 总日志里已有“结束…完成”的省份直接跳过（重启电脑后续跑用）；想全部重扫补失败的，运行时加 RESCAN=1
  if [ -z "$RESCAN" ] && grep -q "=== $name 结束.*完成" flk_data/logs/地方法规.log 2>/dev/null; then
    echo "=== $name 已完成，跳过"; continue
  fi
  echo "=== $name 开始 $(date '+%F %T')"
  $PY -u 法律法规数据库爬取.py --batch "" --type 地方法规 --org $p --nopdf --limit 5000 \
      --out flk_data/地方法规/$name > "flk_data/logs/地方法规/${name}.log" 2>&1
  echo "=== $name 结束 $(date '+%F %T')：$(tail -1 flk_data/logs/地方法规/${name}.log)"
done
echo "=== 全部完成 $(date '+%F %T')"
