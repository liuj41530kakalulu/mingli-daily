"""塔罗三牌阵查牌（牌义数据：github.com/ekelen/tarot-api，出自 A.E. Waite《The Pictorial Key to the Tarot》1911）
编号：1-22 大阿卡纳（1=愚者 … 22=世界），23-36 权杖，37-50 圣杯，51-64 宝剑，65-78 星币（每组 Ace→King）
用法: python3 -I tarot.py card_data.json 12 45r 70u   （r=逆位 u=正位，不写则随机）"""
import sys, json, secrets
ZH_MAJ = ["愚者","魔术师","女祭司","女皇","皇帝","教皇","恋人","战车","力量","隐者","命运之轮","正义","倒吊人","死神","节制","恶魔","高塔","星星","月亮","太阳","审判","世界"]
SUITS = [("wands","权杖"),("cups","圣杯"),("swords","宝剑"),("pentacles","星币")]
RANK = ["ace","two","three","four","five","six","seven","eight","nine","ten","page","knight","queen","king"]
RANK_ZH = ["一","二","三","四","五","六","七","八","九","十","侍从","骑士","皇后","国王"]
cards = json.load(open(sys.argv[1]))["cards"]
maj = sorted([c for c in cards if c["type"] == "major"], key=lambda c: c["value_int"])
deck = [(c, ZH_MAJ[i]) for i, c in enumerate(maj)]
for s, zh in SUITS:
    for r, rz in zip(RANK, RANK_ZH):
        c = next(c for c in cards if c["type"] == "minor" and c["name_short"].startswith(s[:2]) and c["value"] == r)
        deck.append((c, f"{zh}{rz}"))
assert len(deck) == 78
pos = ["现状", "阻碍/关键", "建议/结果"]
seen = set()
for i, arg in enumerate(sys.argv[2:5]):
    n = int(arg.rstrip("ruRU")); assert 1 <= n <= 78 and n not in seen, f"编号{n}无效或重复"; seen.add(n)
    o = arg[-1].lower()
    rev = (o == "r") if o in "ru" else bool(secrets.randbelow(2))
    c, zh = deck[n - 1]
    print(json.dumps({"位置": pos[i], "编号": n, "牌": f"{zh}（{c['name']}）", "正逆": "逆位" if rev else "正位",
                      "牌义": c["meaning_rev"] if rev else c["meaning_up"]}, ensure_ascii=False))
