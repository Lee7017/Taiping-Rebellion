/* Time semantics: normalized Gregorian bounds are not claims of exact occurrence. */
(function(root){'use strict';
const precisions={year:'年',half:'半年',season:'季节',yearPart:'年初/中/末',month:'月',monthPart:'旬',day:'日'};
const types={instant:'单次发生',duration:'持续事件',uncertainRange:'发生于不确定区间',before:'某时以前',after:'某时以后',unknown:'时间不详'};
const calendars={gregorian:'公历',lunar:'农历/传统历法',reign:'年号纪年',other:'其他/未确定历法'};
const certainties={certain:'确定',approximate:'估计',disputed:'存疑'};
const pad=n=>String(n).padStart(2,'0');
const iso=(y,m,d)=>`${String(y).padStart(4,'0')}-${pad(m)}-${pad(d)}`;
const days=(y,m)=>new Date(Date.UTC(y,m,0)).getUTCDate();
function bounds(p){if(!p||!Object.hasOwn(precisions,p.precision)||!Number.isInteger(p.year)||p.year<1000||p.year>9998)throw Error('时间端点年份或精度无效');let y=p.year,m=p.month,d=p.day,a,b;
 const month=()=>{if(!Number.isInteger(m)||m<1||m>12)throw Error('月份须为 1—12');};
 switch(p.precision){case 'year':a=iso(y,1,1);b=iso(y,12,31);break;
 case 'half':if(!['first','second'].includes(p.halfYear))throw Error('请选择半年');a=iso(y,p.halfYear==='first'?1:7,1);b=iso(y,p.halfYear==='first'?6:12,p.halfYear==='first'?30:31);break;
 case 'season':{let s={spring:[3,5],summer:[6,8],autumn:[9,11],winter:[12,2]}[p.season];if(!s)throw Error('请选择季节');a=iso(y,s[0],1);let ey=y+(p.season==='winter'?1:0);b=iso(ey,s[1],days(ey,s[1]));break;}
 case 'yearPart':{let r={early:[1,4],middle:[5,8],late:[9,12]}[p.part];if(!r)throw Error('请选择年初、中、末');a=iso(y,r[0],1);b=iso(y,r[1],days(y,r[1]));break;}
 case 'month':month();a=iso(y,m,1);b=iso(y,m,days(y,m));break;
 case 'monthPart':month();if(!['early','middle','late'].includes(p.part))throw Error('请选择旬');a=iso(y,m,{early:1,middle:11,late:21}[p.part]);b=iso(y,m,{early:10,middle:20,late:days(y,m)}[p.part]);break;
 case 'day':month();if(!Number.isInteger(d)||d<1||d>days(y,m))throw Error('日期无效');a=b=iso(y,m,d);break;
 }return {lo:a,hi:b};}
function pointLabel(p){if(!p)return '';let y=p.year+'年';return y+({year:'',half:p.halfYear==='first'?'上半年':'下半年',season:{spring:'春',summer:'夏',autumn:'秋',winter:'冬'}[p.season],yearPart:{early:'初',middle:'中',late:'末'}[p.part],month:p.month+'月',monthPart:p.month+'月'+{early:'上旬',middle:'中旬',late:'下旬'}[p.part],day:p.month+'月'+p.day+'日'}[p.precision]??'');}
function validateTime(t){if(!t||!Object.hasOwn(types,t.type)||!Object.hasOwn(calendars,t.calendar)||!Object.hasOwn(certainties,t.certainty)||typeof t.originalText!=='string'||typeof t.conversionBasis!=='string')throw Error('时间结构不完整');if(t.calendar!=='gregorian'&&!t.originalText.trim())throw Error('非公历须保留原始日期');if(t.type==='unknown'){if(t.start||t.end)throw Error('未知日期不可包含公历端点');return true;}
 if(!t.start){if(t.calendar==='gregorian'||t.end)throw Error('缺少公历起点');return true;}
 if(t.calendar!=='gregorian'&&!t.conversionBasis.trim())throw Error('已换算的非公历日期须填写依据');let a=bounds(t.start);if(['duration','uncertainRange'].includes(t.type)){let b=bounds(t.end);if(a.lo>b.hi)throw Error('结束时间早于开始时间');if(t.type==='duration'&&a.lo>b.lo)throw Error('持续事件起止顺序不明确');}else if(t.end)throw Error('该类型不应有结束端点');return true;}
function windowOf(t){if(!t.start||['unknown','before','after'].includes(t.type))return null;let a=bounds(t.start),b=t.end?bounds(t.end):a;return {lo:a.lo,hi:b.hi,startMonth:a.lo.slice(0,7),endMonth:b.hi.slice(0,7)};}
function label(t){let s=t.start?pointLabel(t.start):'';if(t.type==='unknown'||!t.start)s=t.originalText||'时间不详';else if(t.end)s+='—'+pointLabel(t.end)+(t.type==='uncertainRange'?'间（具体时间不详）':'');else if(t.type==='before')s+='以前';else if(t.type==='after')s+='以后';if(t.certainty==='approximate'&&!s.startsWith('约'))s='约 '+s;if(t.certainty==='disputed')s+='（存疑）';return s;}
function state(t,m){let w=windowOf(t);if(!w||m<w.startMonth||m>w.endMonth)return null;if(t.type==='duration')return m===w.endMonth?'ending':'ongoing';if(t.type==='instant'&&['day','month','monthPart'].includes(t.start.precision))return 'new';return 'background';}
function monthOrdinal(m){let [y,n]=m.split('-').map(Number);return y*12+n;}
function progress(t,m){let w=windowOf(t);return w?Math.max(0,Math.min(1,(monthOrdinal(m)-monthOrdinal(w.startMonth)+1)/(monthOrdinal(w.endMonth)-monthOrdinal(w.startMonth)+1))):0;}
function visual(t){if(t.certainty!=='certain')return 'estimated';if(t.type==='duration')return 'duration';if(t.type==='instant'&&t.start&&['day','month','monthPart'].includes(t.start.precision))return 'exact';return 'uncertain';}
function migrate(v){if(v.schemaVersion===1){for(let e of v.events){let d=e.date.split('-').map(Number);e.time={originalText:e.date,calendar:'gregorian',type:'instant',certainty:'certain',start:{year:d[0],precision:d.length===3?'day':d.length===2?'month':'year',...(d.length>1?{month:d[1]}:{}),...(d.length>2?{day:d[2]}:{})},end:null,conversionBasis:''};delete e.date;delete e.datePrecision;}v.schemaVersion=2;}return v;}
const api={precisions,types,calendars,certainties,bounds,validateTime,windowOf,label,state,progress,visual,migrate,pointLabel};if(typeof module!=='undefined')module.exports=api;else root.AtlasTime=api;
})(typeof window!=='undefined'?window:globalThis);
