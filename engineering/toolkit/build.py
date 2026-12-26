import json,html,pathlib
from html.parser import HTMLParser
d=json.load(open('prices.json'))
groups=[
('01   Печатный редуктор',[
('jcal3','Металлический штангенциркуль, 150 мм','Проверить отверстия, толщину деталей и посадки. Для контроля межосевого расстояния 160 мм удобнее взять 200 мм или пользоваться шаблоном. Проверить ноль и повторяемость.',0),
('jfile0','Надфили FIT, 5 шт.','Убрать заусенцы после печати. Зубья не подтачивать для устранения систематического заедания. Записать, где оно возникает.',2),
('jsc2','Весы ULTREAN до 5 кг с шагом 1 г','Взвесить каждую деталь и лапу по отдельности. Можно использовать имеющиеся кухонные весы. Для измерения силы опоры нужна тензобалка.',2),
('jhex0','Метрические шестигранники 1,5–10 мм','Для крепежа при сборке кассет. В списке продавца есть 1,5, 2, 2,5 и 3 мм. Для ручной прокрутки на печатной подставке ключи не требуются.',2)]),
('02   Один двигатель и проводка',[
('jmult0','Мультиметр UNI-T UT33C+','Проверить полярность и напряжение. Прозванивать только при отключённом питании. Для измерения температуры проверить наличие термопары в комплекте.',2),
('lab0','Лабораторный источник до 30 В, 10 А','Сверить режимы ограничения тока и напряжения. В проекте сервоприводы рассчитаны на 6–12 В. Блок для раздельных проб. 30 В на мотор не подавать.',2),
('jtic0','Бокорезы VIRA, 115 мм','Для тонких медных проводов и хвостов стяжек. Стальной штифт ими не резать.',2),
('jstr3','Стриппер 0,08–10 мм²','Для аккуратной зачистки проводов. Проверить диапазон по фактическому кабелю. Для готовых шлейфов можно отложить.',2),
('jsold0','Паяльная станция Element T12, 75 Вт','Для соединений на плате и кабелей. Уже есть регулируемый паяльник с подходящим жалом — используйте его. Уточнить комплектацию станции.',2)]),
('03   Стенд и измерение усилия',[
('jscales','Тензобалка до 10 кг и HX711','Для медленного измерения силы через площадку и рычаг. Проверить совместимость логики с ESP32. Для регистрации ударов этот вариант не закладывался.',2),
('jcl1','Две струбцины KROFT, 50 × 150 мм','Для примерки и временной фиксации при разметке. Силовой стенд должен иметь рассчитанное крепление к верстаку.',2),
('jeye1','Закрытые очки JSG-2201','Использовать при механической обработке. Сверить маркировку защиты от удара. Установить отдельный защитный экран на стенд.',2),
('stop1','Кнопка аварийного останова с фиксацией','Для цепи управления отключением. Требуются подходящий силовой аппарат DC и запрет автоматического перезапуска. При отключении суставы могут сложиться.',2)])]
d['jscales']=d['scale1']
s='';total=other=0;ids=[]
for title,items in groups:
 l=h=0;s+='<div class="group"><h2>'+title+'</h2><b></b></div><section>'
 for key,name,desc,state in items:
  a=d[key];i=a['id'];ids.append(i)
  assert a['avail'] and a['url'].endswith(i+'/') and a['url'].startswith('https://www.ozon.ru/product/')
  lo,hi=sorted([a['pp'],a['p']]);l+=lo;h+=hi
  options=''.join(f'<option value="{j}"'+(' selected' if j==state else '')+'>'+word+'</option>' for j,word in enumerate(['Купить','Есть','Позже']))
  s+=f'<div class="line" data-low="{lo}" data-high="{hi}"><div><a href="{html.escape(a["url"])}" rel="noreferrer" target="_blank">{html.escape(name)} ↗</a><small>Ozon {i} · {html.escape(a["shop"])}</small><small>{html.escape(desc)}</small></div><span>{lo:,} / {hi:,} ₽</span><select aria-label="{html.escape(name)}">{options}</select></div>'.replace(f'{lo:,} / {hi:,}',f'{lo:,} / {hi:,}'.replace(',',' '))
 s+='</section>';print(title,l,h);total+=l;other+=h
assert len(ids)==len(set(ids))==13
print('SUM',total,other)
import csv
with open('Tools.csv','w',encoding='utf-8-sig',newline='') as cf:
 w=csv.writer(cf,delimiter=';')
 w.writerow(['Группа','Позиция','Ozon','Цена 1 ₽','Цена 2 ₽','Ссылка','Применение'])
 for group,items in groups:
  for key,title,note,_ in items:
   p=d[key]
   w.writerow([group,title,p['id'],min(p['pp'],p['p']),max(p['pp'],p['p']),p['url'],note])
page=open('index.tpl').read().replace('%%ITEMS%%',s)
assert page.count('<a href=')==page.count('<select ')==13
class Check(HTMLParser):
 def handle_starttag(self,tag,attrs):
  if tag=='div' and dict(attrs).get('class')=='line':
   objects.append(dict(low=dict(attrs)['data-low'],high=dict(attrs)['data-high']))
  if tag=='option' and 'selected' in dict(attrs):objects[-1]['value']=dict(attrs)['value']
objects=[];Check().feed(page)
js=page.split('<script>')[1].split('</script>')[0]
open('check.js','w').write('let obj='+json.dumps(objects)+';'+"""
for(let r of obj){r.dataset={low:r.low,high:r.high};r.querySelector=()=>r}
const store={counter:{},sum:{}};
const document={getElementById:n=>store[n],addEventListener:()=>{},querySelectorAll:()=>[0,4,9].map((n,i)=>({previousElementSibling:{querySelector:()=>({})},querySelectorAll:()=>obj.slice(n,[4,9,13][i])}))};
"""+js+"""
function test(n,lo,hi){recalc();if(!store.counter.textContent.endsWith(' '+n)||store.sum.textContent!==fmt(lo,hi))throw Error('wrong');console.log(store.sum.textContent)}
test(1,1061,1178);for(let r of obj)r.value='1';test(0,0,0);for(let r of obj)r.value='0';test(13,"""+str(total)+','+str(other)+');')
open('Paw160-Tools.html','x').write(page)
