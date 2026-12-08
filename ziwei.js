// 紫微流日/流时(iztro)，精简文本输出。用法: node ziwei.js 日本日期 本命公历 时辰序号(0早子..12晚子) 性别
const { astro } = require('iztro');
const [date, birth, hour, gender, mode] = process.argv.slice(2);
const a = astro.bySolar(birth, +hour, gender, true, 'zh-CN');
const fmt = p => [...p.majorStars.map(s => s.name + (s.brightness || '') + (s.mutagen ? '化' + s.mutagen : '')), ...p.minorStars.map(s => s.name)].join(' ') || '空宫';
const TH = ['红鸾', '天喜', '咸池', '天姚', '贪狼', '廉贞', '文昌', '文曲', '流昌', '流曲', '日昌', '日曲', '时昌', '时曲', '日鸾', '日喜', '时鸾', '时喜'];
function show(h, key, label) {
  const s = h[key], m = ['禄', '权', '科', '忌'].map((k, i) => s.mutagen[i] + '化' + k).join(' ');
  const lines = [`${label} ${s.heavenlyStem}${s.earthlyBranch} 四化:${m}`];
  for (const w of ['迁移', '官禄', '夫妻']) {
    const i = s.palaceNames.indexOf(w), p = a.palaces[i];
    const flow = (s.stars && s.stars[i] || []).map(x => x.name);
    const th = [...p.majorStars, ...p.minorStars, ...p.adjectiveStars].map(x => x.name).concat(flow).filter(n => TH.includes(n));
    lines.push(`  ${w}→本命${p.name}(${p.earthlyBranch}) ${fmt(p)}${flow.length ? ' 流曜:' + flow.join(' ') : ''}${w === '夫妻' && th.length ? ' 桃花:' + th.join(' ') : ''}`);
  }
  return lines.join('\n');
}
const SHI = ['早子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥', '晚子'];
if (mode === '--json') {
  const W = { 禄: 1, 权: 0.5, 科: 0.5, 忌: -1 }, out = {};
  for (const [zhi, idx] of [['午', 6], ['未', 7], ['酉', 9], ['亥', 11], ['子', 12]]) {
    const s = a.horoscope(date, idx).hourly; let sc = 0; const note = [];
    ['禄', '权', '科', '忌'].forEach((k, i) => {
      const star = s.mutagen[i];
      for (const w of ['迁移', '官禄']) {
        const p = a.palaces[s.palaceNames.indexOf(w)];
        if ([...p.majorStars, ...p.minorStars].some(x => x.name === star)) { sc += W[k]; note.push(w + star + '化' + k); }
      }
    });
    out[zhi] = { score: sc, note: note.join('、') || '迁移官禄无四化' };
  }
  console.log(JSON.stringify(out));
  process.exit(0);
}
console.log('【紫微】本命命宫:' + fmt(a.palace('命宫')) + ' 身宫:' + a.palaces.find(p => p.isBodyPalace).earthlyBranch);
console.log(show(a.horoscope(date, +hour), 'daily', '流日'));
for (let i = 4; i <= 12; i++) console.log(show(a.horoscope(date, i), 'hourly', `流时·${SHI[i]}时`));
