<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Paw160 J16 • Стенд одной лапы</title><style>
*{box-sizing:border-box}body{margin:0;background:#f2f5f5;color:#142f40;font:16px/1.49 system-ui,sans-serif}
main{max-width:1130px;margin:auto;padding:28px 20px 70px}header{display:flex;align-items:center;justify-content:space-between;gap:8px}b,h1,h2{line-height:1.15}h1{font-size:clamp(28px,5vw,47px);letter-spacing:-.04em;margin:19px 0 10px}p{max-width:86ch}h2{font-size:23px;margin:26px 0 8px}small,.dim{font-size:14px;color:#516875}small{display:block}header,.tag{font-weight:700;color:#08776e;font-size:13px;letter-spacing:.08em;text-transform:uppercase}
.panel,details{background:#fff;border:1px solid #d5e0e0;border-radius:16px;padding:18px}.layout{display:grid;grid-template-columns:1.6fr 1fr;gap:16px;align-items:start}
label{display:flex;flex-direction:column;gap:9px;font-size:15px;margin-top:12px}input{width:100%;margin:2px 0;accent-color:#08776e}button,select{font:inherit;font-weight:600;background:white;color:#193e51;border:1px solid #b1c7cb;border-radius:8px;padding:8px 11px}button{background:#13394d;color:white;cursor:pointer}select{max-width:100%}svg{display:block;width:100%;background:#f6fafb;border-radius:10px;margin:10px 0}.row,.tools{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}.row{padding:9px 0;border-bottom:1px solid #dce5e7}.row b{font-variant-numeric:tabular-nums;color:#07695e}.info{background:#fff3dd;border-left:4px solid #e29a32;margin-top:16px;padding:12px 16px;font-size:14px;color:#6b4615}
details{margin:8px 0;padding:14px}summary{font-weight:700;cursor:pointer}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;min-width:660px;font-size:14px;margin-top:10px}td,th{text-align:left;padding:10px 8px;vertical-align:top;border-bottom:1px solid #dce5e7}td:first-child{min-width:180px}td:last-child{width:51%}a{color:#036c6d}input:disabled{opacity:.35}#cost{font-size:20px;font-weight:700}
@media(max-width:780px){.layout{grid-template-columns:1fr}main{padding:16px 10px}.panel{padding:12px}header{font-size:11px}}
</style>
<main><header><span>PAW 160 &nbsp; / &nbsp; J16 &nbsp; · &nbsp; A</span><span>26.12.2026 &nbsp; · &nbsp; ОДНА ЛАПА</span></header>
<h1>Как лапа проходит ступень</h1>
<p>Двигайте ползунок. При переносе верхняя ось H закреплена. В опыте с опорой она опускается на 30 мм. Это расчёт для одной плоскости без управления железом.</p>
<div class="layout"><div class="panel">
<div class="tools"><select id="mode" aria-label="Опыт"><option value="down">Перенос вниз</option><option value="up">Перенос вверх</option><option value="loaded">Опора со стопором</option></select><button id="go">Показать ход</button></div>
<svg id="fig" viewBox="0 0 628 474" aria-label="Схема лапы на лестнице в боковой проекции"></svg>
<label>Ход опыта <input type="range" id="step" min="0" max="1000" value="0"></label>
<div class="tools"><label>Подъём, мм <select id="rise"><option>150</option><option>160</option><option>170</option><option selected>180</option></select></label><label>Проступь, мм <select id="run"><option>270</option><option>280</option><option selected>300</option></select></label></div>
<p class="dim" id="desc"></p></div>
<div class="panel"><div class="tag">Положение осей</div><div id="values"></div>
<h2>Запас по моменту</h2><label><strong id="massText"></strong><input id="mass" type="range" min="3" max="8" value="6.5" step=".1"></label>
<label><strong id="effText"></strong><input id="eff" type="range" min=".5" max=".9" value=".75" step=".01"></label><div id="reserve"></div>
<div class="info" id="caution"></div>
</div></div>
<h2>Условия расчёта</h2><p>На одну опору приходится 70% веса. Множитель для плавного переноса нагрузки равен 1,5. Горизонтальная сила ограничена 10% вертикальной. Для колена взяты максимальные плечи 160 и 210 мм, плюс 0,8 Н·м на местные нагрузки. Для фиксатора отдельно проверяется сила по касательной вплоть до полной расчётной вертикальной. Это верхние оценки в заданных пределах, они не зависят от положения ползунка.</p>
<p class="dim">Момент привода 16 кгс·см при 12 В, передача 16 к 1. Цель для испытания фиксатора 5 Н·м. Геометрия траектории не проверяет сцепление, удары, деформацию шины или устойчивость всего робота. Передачи и ступица из пробного набора рассчитаны только на ручную примерку.</p>
<h2>Что нашлось на Ozon</h2><p id="cost">27 629 / 29 963 ₽ за перечисленные позиции</p><p>Цены из выдачи для Москвы на 26.12.2026. Слева меньшая цена из карточки, справа вторая цена. Скидка и доставка зависят от аккаунта и адреса. Наименования открывают карточки. Стоимость изготовления, защиты и части крепежа в сумму не включена.</p>
%%SHOP%%
</main><script>
const el=id=>document.getElementById(id),fmt=(n,i=1)=>n.toFixed(i).replace('.',','),row=(l,r)=>'<div class="row"><span>'+l+'</span><b>'+r+'</b></div>';
const deg=x=>x*180/Math.PI;
function ik(x,z,h){const dx=x+20,dz=z-h,r=Math.hypot(dx,dz),f=Math.sqrt(25600-r*r/4)/r,k=-20+dx/2+dz*f,l=h+dz/2-dx*f;return {k,l,a:deg(Math.atan2(k+20,h-l)),b:deg(2*Math.acos(r/320)),d:Math.atan2(z-l,x-k)}}
function render(){
const a=el('mode').value,t=+el('step').value/1000,n=+el('rise').value,m=+el('run').value,p=(a=='down'?1-t:t)*(n+175);
let h=345,x=-65,z=50;
if(a=='loaded'){h-=30*t;let d0=ik(-65,50,345).d;for(let j=0;j<40;j++)x=-65-50*(ik(x,50,h).d-d0)}
else if(p<n+20)z+=p;else if(p<=n+155){x+=p-n-20;z=n+70}else{x=70;z=n+70-(p-n-155)}
let {k,l,b,d}=ik(x,z,h),alpha=ik(x,z,h).a;
const gear=(X,Y,A)=>'<g transform="translate('+X+' '+Y+') rotate('+A+')"><polygon points="-44,-19 -23,-43 3,-46 43,-40 82,-29 104,-9 104,9 82,29 43,40 3,46 -23,43 -44,19" fill="#d2e0e6" stroke="#28485b" stroke-width="2"/><circle r="23" fill="#528091"/><circle cx="45" r="13" fill="#7897a5"/><circle cx="81" r="9" fill="#648294"/></g>';
const txt=(X,Y,S,C='#1a3748')=>'<text x="'+(314+X)+'" y="'+(438-Y)+'" font-size="16" font-family="system-ui" text-anchor="middle" fill="'+C+'" font-weight="600">'+S+'</text>';
let svg='<g transform="translate(314 438) scale(1 -1)"><path d="M -314 -35 H314 V'+(2*n)+' H'+m+' V'+n+' H0 V0 H-'+m+' V-35 Z" fill="#dbe3e6" stroke="#79909b" stroke-width="2"/>';
if(a!='loaded')svg+='<path d="M-65 50 V'+(n+70)+' H70 V'+(n+50)+'" stroke="#ce7b18" stroke-width="3" fill="none" stroke-dasharray="6 5"/>';
svg+=gear(-20,h,0)+'<path d="M-20 '+h+' L'+k+' '+l+'" stroke="#547282" stroke-width="40" stroke-linecap="round"/>'+gear(k,l,alpha+90)+'<path d="M'+k+' '+l+' L'+x+' '+z+'" stroke="#128882" stroke-width="36" stroke-linecap="round"/>';
svg+='<g transform="translate('+x+' '+z+') rotate('+deg(d)+')"><circle r="44" stroke="#203946" stroke-width="12" fill="#8dcdc5"/><path d="M0 0 H39" stroke="white" stroke-width="5"/><circle r="16" fill="#14394b"/></g><circle cx="-20" cy="'+h+'" r="14" fill="#14394b"/><circle cx="'+k+'" cy="'+l+'" r="14" fill="#14394b"/></g>';
el('fig').innerHTML=svg+txt(-20,h-6,'H','#fff')+txt(k,l-6,'K','#fff')+txt(x,z-6,'W','#fff')+txt(m*.6,n-25,'↑ '+n+' мм')+txt(-m*.6,-24,m+' мм');
el('desc').textContent=a=='loaded'?'Стенд с кареткой. При заблокированном колесе его ось сместилась на '+fmt(x+65,2)+' мм. Голень поворачивается вместе с колесом.':'Стенд с неподвижной осью H. В воздухе лапа разгружена. Прямые отрезки задают контрольные точки. Перед подачей на привод нужны плавные переходы.';
el('values').innerHTML=row('Угол бедра H',fmt(alpha)+'°')+row('Сгиб колена K',fmt(b)+'°')+row('Центр W, мм',fmt(x)+' / '+fmt(z))+row('Высота H',fmt(h)+' мм');
const mass=+el('mass').value,eff=+el('eff').value,F=mass*9.81*.7*1.5,T=F*(.16+.1*.21)+.8,M=16*.0980665*16*eff;
el('massText').textContent='Масса робота '+fmt(mass)+' кг';el('effText').textContent='КПД редуктора '+fmt(eff*100,0)+' %';
el('reserve').innerHTML=row('Усилие на опоре',fmt(F)+' Н')+row('Требуется на K',fmt(T,2)+' Н·м')+row('Доступно по расчёту',fmt(M,2)+' Н·м')+row('Запас привода K',fmt(M/T,2)+'×')+row('Цель для стопора / нагрузка',fmt(5/(F*.05),2)+'×');
el('caution').textContent=(M/T<1.3||F*.05>5?'Нужен пересчёт привода или стопора. ':'')+'Запас зависит от КПД и массы. Износ, прочность зубьев, удержание при обесточивании и нагрев требуют отдельных испытаний.';
}
let timer;function stop(){clearInterval(timer);timer=null;el('go').textContent='Показать ход'}
for(const id of ['step','mode','rise','run','mass','eff'])el(id).oninput=()=>{stop();if(id==='mode')el('step').value=0;render()};
el('go').onclick=()=>{if(timer){stop();return}if(+el('step').value>=1000)el('step').value=0;el('go').textContent='Пауза';timer=setInterval(()=>{el('step').value=Math.min(1000,+el('step').value+4);render();if(+el('step').value>=1000)stop()},28)};render();
</script></html>
