import { astro } from 'iztro';
const a = astro.bySolar('2000-11-21', 8, '男', true, 'zh-CN');
const out = {
  solarDate:a.solarDate, lunarDate:a.lunarDate, chineseDate:a.chineseDate,
  time:a.time, timeRange:a.timeRange, sign:a.sign, zodiac:a.zodiac,
  earthlyBranchOfSoulPalace:a.earthlyBranchOfSoulPalace,
  earthlyBranchOfBodyPalace:a.earthlyBranchOfBodyPalace,
  soul:a.soul, body:a.body, fiveElementsClass:a.fiveElementsClass,
  palaces: a.palaces.map(p=>({
    index:p.index, name:p.name, isBodyPalace:p.isBodyPalace, isOriginalPalace:p.isOriginalPalace,
    heavenlyStem:p.heavenlyStem, earthlyBranch:p.earthlyBranch,
    majorStars:p.majorStars.map(s=>({name:s.name,type:s.type,scope:s.scope,brightness:s.brightness,mutagen:s.mutagen})),
    minorStars:p.minorStars.map(s=>({name:s.name,type:s.type,brightness:s.brightness,mutagen:s.mutagen})),
    adjectiveStars:p.adjectiveStars.map(s=>s.name),
    changsheng12:p.changsheng12, boshi12:p.boshi12, jiangqian12:p.jiangqian12, suiqian12:p.suiqian12,
    decadal:p.decadal, ages:p.ages
  }))
};
console.log(JSON.stringify(out,null,1));
