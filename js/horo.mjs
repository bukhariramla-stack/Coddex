import { astro } from 'iztro';
const a = astro.bySolar('2000-11-21', 8, '男', true, 'zh-CN');
const out={};
for (const d of ['2026-08-29','2025-11-21','2027-01-01','2029-01-01']) {
  const h = a.horoscope(d);
  out[d] = {
    lunarDate:h.lunarDate, solarDate:h.solarDate,
    decadal:{index:h.decadal.index, heavenlyStem:h.decadal.heavenlyStem, earthlyBranch:h.decadal.earthlyBranch,
             palaceNames:h.decadal.palaceNames, mutagen:h.decadal.mutagen, stars:h.decadal.stars?.map(s=>s.map(x=>x.name))},
    age:{index:h.age.index, nominalAge:h.age.nominalAge},
    yearly:{index:h.yearly.index, heavenlyStem:h.yearly.heavenlyStem, earthlyBranch:h.yearly.earthlyBranch,
            palaceNames:h.yearly.palaceNames, mutagen:h.yearly.mutagen, stars:h.yearly.stars?.map(s=>s.map(x=>x.name)),
            yearlyDecStar:h.yearly.yearlyDecStar},
    monthly:{index:h.monthly.index, heavenlyStem:h.monthly.heavenlyStem, earthlyBranch:h.monthly.earthlyBranch, mutagen:h.monthly.mutagen},
  };
}
console.log(JSON.stringify(out,null,1));
