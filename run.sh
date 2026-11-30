#!/usr/bin/env bash
# 用法: bash run.sh 本命公历(如2004-5-5) 时辰序号 性别   —— 日期自动取日本今天
set -e
cd "$(dirname "$0")"
pip install --break-system-packages -q lunar_python najia >/dev/null 2>&1
[ -d node_modules/iztro ] || npm i --silent iztro >/dev/null 2>&1
[ -d tarot ] || git clone -q --depth 1 https://github.com/ekelen/tarot-api.git tarot
D=$(TZ=Asia/Tokyo date +%F)
python3 -I calc.py "$D"
node ziwei.js "$D" "$1" "$2" "$3"
