import os,sys,pathlib,json,math,zipfile,shutil,csv,fitz
from pathlib import Path
out=Path('out')
out.mkdir(exist_ok=True)
kit=Path('kit')
s=json.load(open(kit/'test/parts.json'))
labels=['Калибр отверстий','Задняя стенка бедра','Бедро и задняя стенка колена','Передняя крышка','Стенка кассеты','Входной пиньон m0,8','Блок 72/18, m0,8 и m1','Выходное колесо 72, m1','Втулка входа','Проставка выхода','Кожух привода H или K','Крышка кожуха H или K','Заготовка фланца','Мост датчика','Стойка датчика','Голень','Кожух привода колеса','Крышка привода W','Мост стопора','Стойка стопора','Упор пружины','Диск фиксатора','Обод и ступица','Шина в собранном виде','Шаблон испытательного рычага','Подставка для прокрутки','Оправка для прокрутки','Пробная страховочная вставка']
def writer(path,rows):
 with open(kit/path,'w',encoding='utf-8-sig',newline='') as f:csv.writer(f,delimiter=';').writerows(rows)
r=[['STL','Назначение','В лапе','На первой пластине','Объём сплошной см3','X мм','Y мм','Z мм']]
for n,(q,v,bb) in sorted(s.items()):
 if not n[0].isdigit():continue
 i=int(n[:2]);r.append([n+'.stl',labels[i],q if 0<i<24 else 0,{0:1,5:1,6:1,7:1,9:1,21:1,25:1,26:2}.get(i,0),v,*[round(bb[t+3]-bb[t],2) for t in range(3)]])
assert len(r)==29 and sum(i[3] for i in r[1:])==9
writer('parts.csv',r)
head=['Дата и время','Опыт','Материал и ревизия','Плечо мм','Сила Н','Момент Нм','Угол H °','Угол K °','Положение стопора','Напряжение min В','Напряжение max В','Ток A','Температура °C','Люфт °','Смещение мм','Цикл','Результат и замечания']
writer('test/log.csv',[head]+[['',q]+['']*(len(head)-2) for q in ['01 / 16 оборотов','02 / мотор без нагрузки','03 / ось','04 / стопор','05 / момент','06 / перенос','07 / реакция','08 / циклы']])
writer('test/measure.csv',[['Узел','Что измерить','По проекту','Факт','Доработка']]+[q.split('|')+['',''] for q in [
'Принтер|Стол, сопло, материал, слой|A1 / 0,4 / PLA / 0,16',
'Калибр 00|Посадка 608, выбрать по факту|22,00 или 22,20',
'Калибр 00|Посадка 6807|47,22','Калибр 00|Втулка и вал|8,16 / 8,24',
'01, 02, 03|Оси O–I и I–D|45 и 36','Сервопривод|Артикул и прошивка|STS3250-C002 TTL',
'Сервопривод|Ход H и K без нагрузки|от 3,28 и 4,58 оборота',
'Корпус мотора|Длина, ширина, высота, ушки и вылет шлица|Окно 46,2 × 25,5, уточнить третью ось',
'Качалка|Диаметр, толщина, центральный винт, отверстия|Заготовка 12 без сверловки',
'Датчик H, K|Плата, магнит, осевой зазор, статус поля|Проверить для конкретного AS5600',
'Пара вал и ступица|Посадки, длина, осевые упоры|По месту',
'Стопор|Диаметр и ход, минимальная длина пружины|5 и 7, рабочая длина от 13',
'Стопор|Перо обоих выключателей, место крепления|По месту',
'Шина|Наружный диаметр под нагрузкой, сцепление с ободом|100 без нагрузки',
'Масса|Лапа целиком, вес корпуса отдельно|Цель до 1375 г при 1000 г на корпус']])
d=fitz.open(kit/'Paw160-J16.pdf');t=' '.join(p.get_text() for p in d)
for tag in ['J16','12,92','18,83','4,58','16 оборотов','5,00 Н','27 629','67,0 Н','80,7 Н','44,6 Н']:assert tag in t,tag
for bad in ['J12','10,12 Н','14,12 Н','12 к 1','12 оборотов','51,5 Н','3,44']:assert bad not in t,bad
assert len(d)==12 and len(d[-1].get_links())==20
q=list(csv.reader(open(kit/'Ozon.csv',encoding='utf-8-sig'),delimiter=';'))[1:]
assert [sum(int(v[k]) for v in q) for k in (6,7)]==[27629,29963]
assert all(v[9].endswith(v[3]+'/') and v[9].startswith('https://www.ozon.ru/product/') for v in q)
assert len(list((kit/'profiles').glob('*.dxf')))==17;assert 'invalid []' in open(kit/'test/step.txt').read()
assert not json.load(open(kit/'test/clashes.json'))
assert not any('12.' in p.name and 'J12' in p.name for p in kit.rglob('*'))
for f in kit.glob('Paw160-J16*'):shutil.copyfile(f,out/f.name)
files=sorted([f for f in kit.rglob('*') if f.is_file() and '__pycache__' not in str(f)])
with zipfile.ZipFile(out/'Paw160-J16-kit.zip','w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for f in files:z.write(f,'Paw160-J16/'+str(f.relative_to(kit)))
with zipfile.ZipFile(out/'Paw160-J16-kit.zip') as z:assert z.testzip() is None and len(z.namelist())==len(files)
print('zip contents',len(files),'BOM',len(q),'links',len(d[-1].get_links()))
for p in out.glob('Paw*'):print(p.name,p.stat().st_size)
