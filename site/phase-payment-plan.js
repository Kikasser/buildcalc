(function(){'use strict';
function calculate(v){if(Object.values(v).some(n=>!Number.isFinite(n)||n<0)||v.tax>100||v.contingency>100||v.deposit+v.start+v.progress>100)return null;const total=(v.materials+v.labour+v.extras)*(1+v.tax/100),a=total*v.deposit/100,b=total*v.start/100,c=total*v.progress/100,remain=total-a-b-c,reserve=total*v.contingency/100;return[total,a,b,c,Math.max(0,remain),reserve,total+reserve,v.cash-total-reserve]}
if(typeof module!=='undefined'&&module.exports){module.exports={calculate};return}
const data=JSON.parse(document.getElementById('decision-data').textContent), $=id=>document.getElementById(id);
const lang=document.documentElement.lang, es=lang==='es', fmt=new Intl.NumberFormat(es?'es-ES':'en-GB',{maximumFractionDigits:2});
const form=$('decision-form'), metrics=$('decision-results'), error=$('decision-error'), exportButton=$('decision-export');
const safeFormat=(n,unit)=>n===null||!Number.isFinite(n)?(es?'No aplicable':'Not applicable'):fmt.format(n)+(unit?' '+unit:'');
function read(){return Object.fromEntries(data.fields.map(f=>[f[0],form.elements[f[0]].valueAsNumber]))}
function update(event){const v=read(); let r=null;try{if(form.checkValidity()&&Object.values(v).every(Number.isFinite))r=calculate(v)}catch{}
 metrics.replaceChildren();exportButton.disabled=!r;error.textContent=r?'':es?'Revisa los datos y los límites indicados.':'Check the inputs and indicated limits.';if(!r)return;if(event?.isTrusted){window.portfolioTrack?.('calculator_used');window.portfolioTrack?.('result_generated');}
 r.forEach((value,i)=>{const item=document.createElement('div'),l=document.createElement('small'),d=document.createElement('strong');item.className='metric';l.textContent=data.metrics[i][0];d.textContent=safeFormat(value,data.metrics[i][1]);item.append(l,d);metrics.append(item)});
}
form.addEventListener('input',update);form.addEventListener('submit',e=>{e.preventDefault();update(e)});
form.addEventListener('reset',()=>setTimeout(update,0));
$('decision-print').addEventListener('click',()=>window.print());
exportButton.addEventListener('click',e=>{const v=read(),r=calculate(v);if(!r)return;if(e.isTrusted)window.portfolioTrack?.('download_requested');const rows=[...data.fields.map(f=>[f[1],v[f[0]]]),...data.metrics.map((m,i)=>[m[0],r[i]??''])];const csv=rows.map(row=>row.map(x=>'"'+String(x).replace(/"/g,'""')+'"').join(';')).join('\r\n');const url=URL.createObjectURL(new Blob(['\uFEFF',csv],{type:'text/csv;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download=data.slug+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)});
update();})();
