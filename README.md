# mingli-daily

每日运势早报用的计算脚本（只输出精简文本，不含任何个人命盘数据，命盘由调用方传参）。

- 黄历/时辰：[6tail/lunar-python](https://github.com/6tail/lunar-python)
- 紫微斗数流日流时：[SylarLong/iztro](https://github.com/SylarLong/iztro)
- 六爻装卦：[bopo/najia](https://github.com/bopo/najia)
- 塔罗牌义：[ekelen/tarot-api](https://github.com/ekelen/tarot-api)（A.E. Waite 1911）

```
bash run.sh 2004-5-5 5 男 申辰申巳 水 木       # 今日数据 + 发布吉时打分（规则见 score.py 开头）
python3 -I tarot.py tarot/static/card_data.json 12 45r 70u   # 塔罗三牌阵
```
塔罗编号：1–22 大阿卡纳（愚者→世界），23–36 权杖，37–50 圣杯，51–64 宝剑，65–78 星币（各组 一→十、侍从、骑士、皇后、国王）。
