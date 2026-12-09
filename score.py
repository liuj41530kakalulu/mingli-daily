"""发布吉时打分（确定性规则，任何模型跑出来都一样）
用法: python3 -I score.py YYYY-MM-DD 原局四支(如 申辰申巳) 用神五行 喜神五行 < ziwei_scores.json
规则（子平「用神为主、神煞为辅」）：
  1) 时柱天干、地支本气五行：用神 +2，喜神 +1，其余（忌神/闲神）-1
     例外1：金生水生木的「杀印相生」——天干为用神水、地支为金时，地支不扣分（金去生水）
     例外2：发内容 = 输出 = 甲木的食伤（火）。火若有水护（同柱见水或合出水局）为「伤官佩印」，
            该火不扣分反 +0.5；无水护的火视为泄身，照旧 -1
  2) 时支与原局四支 + 流日支 + 流月支：三合/半合成用神局 +2、喜神局 +1、忌神局 -1；
     六合化用神 +1、化忌神 -1
  3) 时支冲原局：冲日支/年支 -2，冲月支/时支 -1
  4) 黄道 +0.5，黑道 -0.5（神煞只作微调）
  5) 紫微流时迁移/官禄宫：化禄 +1，化权/化科 +0.5，化忌 -1（由 ziwei.js --json 提供）
  6) 候选：日本 12:00–14:30（午、未）、21:00–24:00（亥、晚子）；另含酉时 17:00–18:59（小红书固定时段）；戌时排除
"""
import sys, json, datetime
from lunar_python import Solar

WX = {"甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土", "己": "土", "庚": "金", "辛": "金", "壬": "水", "癸": "水",
      "子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火", "午": "火", "未": "土", "申": "金", "酉": "金", "戌": "土", "亥": "水"}
SANHE = [("申子辰", "水"), ("亥卯未", "木"), ("寅午戌", "火"), ("巳酉丑", "金")]
LIUHE = {frozenset("子丑"): "土", frozenset("寅亥"): "木", frozenset("卯戌"): "火", frozenset("辰酉"): "金", frozenset("巳申"): "水", frozenset("午未"): "土"}
CHONG = {frozenset(p) for p in ["子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"]}
CANDIDATE = {"酉": ("17:00–18:59", "16:00–17:59"), "午": ("12:00–12:59", "11:00–11:59"), "未": ("13:00–14:30", "12:00–13:30"), "亥": ("21:00–22:59", "20:00–21:59"), "子": ("23:00–23:59", "22:00–22:59")}

d = datetime.date.fromisoformat(sys.argv[1])
natal = list(sys.argv[2])          # 年 月 日 时 四支
yong, xi = sys.argv[3], sys.argv[4]
zw = json.load(sys.stdin)          # {"午": {"score":x,"note":...}, ...}
lu = Solar.fromYmdHms(d.year, d.month, d.day, 12, 0, 0).getLunar()
day_zhi, month_zhi = lu.getDayZhi(), lu.getMonthZhiExact()

def wx_score(w):
    return 2 if w == yong else 1 if w == xi else -1

rows = []
for t in lu.getTimes()[4:13]:
    zhi, gan = t.getZhi(), t.getGan()
    if zhi not in CANDIDATE:
        continue
    s, why = 0.0, []
    others = natal + [day_zhi, month_zhi]
    shui_ju = any(zhi in trio and w == "水" and any(o in trio and o != zhi for o in others) for trio, w in SANHE)
    has_water = WX[gan] == "水" or WX[zhi] == "水" or shui_ju
    def elem(label, ch):
        w = WX[ch]
        if w == "火" and has_water:
            return 0.5, f"{label}{ch}火=食伤(输出)有水护,伤官佩印+0.5"
        if w == "火":
            return -1, f"{label}{ch}火=食伤无水护,泄身-1"
        v = wx_score(w); return v, f"{label}{ch}{w}{v:+g}"
    g, n = elem("干", gan); s += g; why.append(n)
    if WX[gan] == yong and WX[zhi] == "金":
        why.append(f"支{zhi}金生{yong}(杀印相生)+0")
    else:
        z, n = elem("支", zhi); s += z; why.append(n)
    for trio, w in SANHE:
        if zhi in trio and any(o in trio and o != zhi for o in others):
            v = 2 if w == yong else 1 if w == xi else -1
            s += v; why.append(f"{trio}局{w}{v:+g}")
    for o in set(others):
        w = LIUHE.get(frozenset(zhi + o))
        if w and o != zhi:
            v = 1 if w in (yong, xi) else -1
            s += v; why.append(f"{zhi}{o}合{w}{v:+g}")
    for i, o in enumerate(natal):
        if frozenset(zhi + o) in CHONG:
            v = -2 if i in (0, 2) else -1
            s += v; why.append(f"冲原局{'年月日时'[i]}支{o}{v:+g}")
    hd = 0.5 if t.getTianShenLuck() == "吉" else -0.5
    s += hd; why.append(f"{t.getTianShen()}{'黄道' if hd > 0 else '黑道'}{hd:+g}")
    z = zw.get(zhi, {"score": 0, "note": "无"})
    s += z["score"]; why.append(f"紫微{z['note']}{z['score']:+g}")
    rows.append((s, zhi, t.getGanZhi(), why))

rows.sort(key=lambda r: -r[0])
print("【发布吉时打分】（〔抖音〕晚子时、〔小红书〕酉时为固定时段；其余为高峰备选，分高者在前）")
for s, zhi, gz, why in rows:
    jp, bj = CANDIDATE[zhi]
    tag = {"子": "〔抖音〕", "酉": "〔小红书〕"}.get(zhi, "")
    print(f"{tag}{gz}时 日本{jp}（北京{bj}） 总分{s:+.1f} | " + "；".join(why))
