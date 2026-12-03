'use strict';
/* Pure quantity / cost models, no external data or price feeds. */
const BC = {
  roundUp(n){return Math.ceil(n-1e-10)},
  wallpaper(v){const drop=v.height+v.trim/100,cut=v.repeat>0?this.roundUp(drop/(v.repeat/100))*(v.repeat/100):drop, strips=this.roundUp(v.width/v.rollWidth), per=Math.floor((v.rollLength+1e-10)/cut);if(!per)throw Error('invalid');const rolls=this.roundUp(strips/per);return [strips,cut,per,rolls,rolls*v.price]},
  skirting(v){const net=v.perimeter-v.openings;if(net<0)throw Error('invalid');const required=net*(1+v.waste/100),n=this.roundUp(required/v.piece);return [net,required,n,n*v.piece,n*v.price]},
  gravel(v){const vol=v.length*v.width*v.depth/100*(1+v.waste/100),mass=vol*v.density, bags=this.roundUp(mass/v.bag);return [vol,mass,bags,bags*v.bag,bags*v.price]},
  adhesive(v){const mass=v.area*v.rate*(1+v.waste/100),n=this.roundUp(mass/v.bag);return [mass,n,n*v.bag,n*v.price]},
  budget(rows,reserve,tax){const base=rows.reduce((s,r)=>s+r.qty*r.price+r.labour,0),cont=base*reserve/100,vat=(base+cont)*tax/100;return {base,cont,vat,total:base+cont+vat}},
  quote(rows){return rows.map(r=>({name:r.name,base:r.base,extras:r.extras,tax:(r.base+r.extras)*r.tax/100,total:(r.base+r.extras)*(1+r.tax/100)}))}
};
if(typeof module!=='undefined')module.exports=BC;
if(typeof document!=='undefined'){
 const root=document.querySelector('[data-calc]');
 if(root){
  const lang=document.documentElement.lang, currency=document.querySelector('#bc-currency'), money=n=>new Intl.NumberFormat(lang,{style:'currency',currency:currency.value}).format(n), num=n=>new Intl.NumberFormat(lang,{maximumFractionDigits:3}).format(n), kind=root.dataset.calc, msg=root.dataset.invalid, err=root.querySelector('.bc-error');
  const showError=(visible)=>{err.hidden=!visible;err.textContent=visible?msg:''};
  const read=()=>Object.fromEntries([...root.querySelectorAll('[data-key]')].map(i=>[i.dataset.key,i.valueAsNumber]));
  const valid=inputs=>inputs.every(i=>Number.isFinite(i.valueAsNumber)&&i.valueAsNumber>=Number(i.min||0)&&(!i.hasAttribute('max')||i.valueAsNumber<=Number(i.max)));
  const result=(out)=>{root.querySelectorAll('[data-result]').forEach((el,i)=>{el.textContent=Number.isFinite(out[i])?(el.dataset.result==='money'?money(out[i]):num(out[i])+(el.dataset.result?' '+el.dataset.result:'')):'—'})};
  const simple=()=>{try{if(!valid([...root.querySelectorAll('[data-key]')]))throw Error('invalid');const out=BC[kind](read());if(out.some(n=>!Number.isFinite(n)))throw Error('invalid');result(out);showError(false)}catch{result([]);showError(true)}};
  if(!['budget','quote'].includes(kind)){root.addEventListener('input',simple);root.addEventListener('change',simple);simple()}
  else {
   const table=root.querySelector('tbody'), template=root.querySelector('template'), status=root.querySelector('.bc-status'), totalEls=[...root.querySelectorAll('[data-result]')], storageKey='buildcalc-field-'+kind+'-'+lang;
   function rows(){return [...table.rows].map(tr=>Object.fromEntries([...tr.querySelectorAll('[data-col]')].map(i=>[i.dataset.col,i.type==='number'?i.valueAsNumber:i.value.trim()])))}
   function append(data={}){const row=template.content.firstElementChild.cloneNode(true);row.querySelectorAll('[data-col]').forEach(i=>{if(i.dataset.col in data)i.value=data[i.dataset.col]});table.append(row)}
   function calculate(){const rs=rows();if(!rs.length||!valid([...root.querySelectorAll('input[type=number]')])){showError(true);result([]);table.querySelectorAll('[data-row-total]').forEach(e=>e.textContent='—');return null}showError(false);
    if(kind==='budget'){const b=BC.budget(rs,Number(root.querySelector('#bc-reserve').value),Number(root.querySelector('#bc-tax').value));rs.forEach((r,i)=>table.rows[i].querySelector('[data-row-total]').textContent=money(r.qty*r.price+r.labour));result([b.base,b.cont,b.vat,b.total]);return {rs,out:b}}
    const out=BC.quote(rs), min=Math.min(...out.map(r=>r.total)), max=Math.max(...out.map(r=>r.total));out.forEach((r,i)=>table.rows[i].querySelector('[data-row-total]').textContent=money(r.total));result([min,max,max-min]);return {rs,out}
   }
   function download(){const data=calculate();if(!data)return;const quote=v=>'"'+String(v??'').replace(/"/g,'""')+'"';const safe=v=>typeof v==='string'&&/^[=+\-@\t\r]/.test(v)?"'"+v:v;
    const fields=[...template.content.querySelectorAll('[data-col]')].map(i=>i.dataset.col), headlines=[...table.closest('table').querySelectorAll('th')].map(i=>i.textContent.trim()), header=[...headlines.slice(0,fields.length),headlines[fields.length],currency.value];
    const csv=[header,...data.rs.map((r,i)=>[...fields.map(k=>safe(r[k])),kind==='budget'?r.qty*r.price+r.labour:data.out[i].total,currency.value])];if(kind==='budget')csv.push([], ...Object.entries(data.out).map(([k,v],i)=>[totalEls[i]?.parentElement.querySelector('small')?.textContent||k,v,currency.value]));
    const blob=new Blob(['\ufeff'+csv.map(r=>r.map(quote).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}), a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='buildcalc-'+kind+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
   }
   root.addEventListener('input',calculate);root.addEventListener('change',calculate);root.addEventListener('click',e=>{const btn=e.target.closest('button[data-action]');if(!btn)return;const a=btn.dataset.action;if(a==='add'){append();calculate()}else if(a==='remove'){if(table.rows.length>1){btn.closest('tr').remove();calculate()}}else if(a==='csv')download();else if(a==='print')window.print();else if(a==='save'){const d=calculate();if(!d)return;try{localStorage.setItem(storageKey,JSON.stringify({rows:d.rs,currency:currency.value,reserve:root.querySelector('#bc-reserve')?.value,tax:root.querySelector('#bc-tax')?.value}));status.textContent=root.dataset.saved}catch{status.textContent=root.dataset.unavailable}}else if(a==='delete'){try{localStorage.removeItem(storageKey);status.textContent=root.dataset.deleted}catch{status.textContent=root.dataset.unavailable}}else if(a==='load'){try{const d=JSON.parse(localStorage.getItem(storageKey)||'null');if(!d||!Array.isArray(d.rows)||!d.rows.length){status.textContent=root.dataset.empty;return}table.replaceChildren();d.rows.slice(0,200).forEach(append);currency.value=d.currency;if(kind==='budget'){root.querySelector('#bc-reserve').value=d.reserve;root.querySelector('#bc-tax').value=d.tax}calculate();status.textContent=root.dataset.loaded}catch{status.textContent=root.dataset.unavailable}}});
   calculate()
  }
 }
 document.querySelectorAll('.bc-nav details').forEach(el=>el.addEventListener('toggle',()=>{if(el.open)document.querySelectorAll('.bc-nav details[open]').forEach(other=>{if(other!==el)other.open=false})}));
 document.addEventListener('click',e=>{if(!e.target.closest('.bc-nav'))document.querySelectorAll('.bc-nav details[open]').forEach(el=>el.open=false)});document.addEventListener('keydown',e=>{if(e.key==='Escape')document.querySelectorAll('.bc-nav details[open]').forEach(el=>{el.open=false;el.querySelector('summary').focus()})});
}
