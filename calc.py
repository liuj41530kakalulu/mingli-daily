"""黄历 + 时辰吉凶(lunar_python) + 六爻金钱卦(najia)，精简文本输出。用法: python3 -I calc.py YYYY-MM-DD（日本日期）"""
import sys, secrets, datetime
from lunar_python import Solar
from najia import Najia
d = datetime.date.fromisoformat(sys.argv[1])
lu = Solar.fromYmdHms(d.year, d.month, d.day, 12, 0, 0).getLunar()
j = "、".join
print(f"【黄历】{d} 农历{lu.getMonthInChinese()}月{lu.getDayInChinese()} | {lu.getYearInGanZhiExact()}年 {lu.getMonthInGanZhiExact()}月 {lu.getDayInGanZhi()}日")
print(f"建除:{lu.getZhiXing()} 值神:{lu.getDayTianShen()}({lu.getDayTianShenType()}) 冲:{lu.getDayChongDesc()} 煞:{lu.getDaySha()} 旬空:{lu.getDayXunKong()} 节:{lu.getJieQi() or lu.getPrevJie().getName()+'后'}")
print(f"宜:{j(lu.getDayYi())}\n忌:{j(lu.getDayJi())}\n吉神:{j(lu.getDayJiShen())} | 凶煞:{j(lu.getDayXiongSha())}")
print("【时辰】(日本当地时间)")
for t in lu.getTimes()[4:13]:  # 辰~晚子(23:00-24:00)
    print(f"{t.getZhi()}时 {t.getMinHm()}-{t.getMaxHm()} {t.getGanZhi()} {t.getTianShen()}{t.getTianShenLuck()} 冲{t.getChongDesc()}")
def toss():
    return {3: 3, 0: 4, 1: 1, 2: 2}[sum(secrets.randbelow(2) for _ in range(3))]
g = Najia(verbose=0).compile(params=[toss() for _ in range(6)], gender="男", date=f"{d} 08:00", title="今日运势")
print("【六爻】\n" + g.render().strip())
