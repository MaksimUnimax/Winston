"""Illustrative mass budget, not measured nor a material prescription."""
import csv,json
s=json.load(open('test/parts.json'))
def vol(*idx):return sum(q*v for n,(q,v,a) in s.items() if n[0].isdigit() and int(n[:2]) in idx)
rows=[
('Распечатки корпусов и звеньев',vol(1,2,3,4,8,9,10,11,13,14,15,16,17,18,19,20,22),1.25,0.40,'Условно 40% эффективного объёма с периметрами. Проверить нарезкой.'),
('Комплекты зубчатых колёс',vol(5,6,7),1.15,1,'Сплошной полимер для оценки массы, его прочность не подтверждена.'),
('Валы D I O W',sum(q*v for n,(q,v,a) in s.items() if n.startswith('shaft')),7.85,1,'Стальные тела по STEP'),
('Установочный диск 21',vol(21),2.70,1,'Лёгкий сплав как сценарий массы. При стали добавить около 98 г.'),
('Заготовки фланцев 12',vol(12),2.70,1,'Лёгкий сплав'),
('Шина 23',vol(23),1.2,.55,'Условная полая шина'),
('12 малых и 2 больших подшипника',1,12*12.1+2*28.8,1,'Оценка 12,1 и 28,8 г, уточнить по фактическим деталям.'),
('Три двигателя',1,210,1,'Предварительно на все три, уточнить при получении.'),
('Остальной крепёж, проводка и стопор',1,100,1,'Предварительный резерв, взвесить.')]
M=0
with open('test/mass.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['Узел','Объём см3','Плотность г/см3','Доля материала','Расчёт г','Что принято'])
 for t,v,d,r,info in rows:
  g=v*d*r;M+=g;w.writerow([t,round(v,2) if v!=1 else '',d if v!=1 else '',r if v!=1 else '',round(g,1),info])
 w.writerow(['Лапа',None,None,None,round(M,1)]);w.writerow(['Четыре плюс корпус 1 кг',None,None,None,round(4*M+1000,1)])
robot=(4*M+1000)/1000;force=robot*9.81*.7*1.5;K=.181*force+.8
print('one g, robot kg, N, Nm, K reserve, W reserve, ratio for 1.4x',M,robot,force,K,18.828768/K,5/(.05*force),K*1.4/(16*.0980665*.75))
