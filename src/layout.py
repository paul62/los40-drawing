import json, math, html, base64
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
(ROOT/'build').mkdir(exist_ok=True)
routes=[]; junctions={}; equipment=[]; valves=[]; labels=[]; arrows=[]; pressure_sensors=[]
COLORS={'raw':'#092D56','s1':'#2F7BB2','s2':'#79BEDD','s3':'#D8F5FB','drain':'#F06A55','wash':'#2E995D','air':'#A1C6D2','dose':'#32C45E'}
def route(name,kind,pts): routes.append(dict(name=name,kind=kind,points=pts))
def dot(x,y,kind): junctions[(x,y)]=kind
def label(name,text,x,y,w=160,h=24,size=18,bold=False,align='LEFT',color=None):
 labels.append(dict(name=name,text=text,x=x,y=y,w=w,h=h,size=size,bold=bold,align=align,color=color))
def valve(name,num,role,x,y,orientation='V',state='closed',tag=None):
 valves.append(dict(name=name,num=str(num),role=role,x=x,y=y,orientation=orientation,state=state,tag=tag))
 if tag is None:
  tag=[x-21,y-70,42,25] if orientation=='H' else [x-54,y-52,42,20]
 text=str(num) if name.startswith('Z') else name.split(' / ')[0][1:].replace('.','')+str(int(num))
 label(name+' / Номер',text,*tag,16,True,'CENTER')
def arrow(kind,x,y,direction): arrows.append(dict(kind=kind,x=x,y=y,direction=direction))
def pressure(stage,side,kind,tap_x,tap_y,x,y):
 name=f'PE / {stage} ступень / {side}'
 pressure_sensors.append(dict(name=name,stage=stage,side=side,kind=kind,tap=[tap_x,tap_y],x=x,y=y,r=10))
 label(name+' / Обозначение','PE',x-10,y-10,20,20,10,True,'CENTER')

# Global headers follow the three-stage drawing, with raw-water feed only at top.
route('К3Н / Подача сверху','raw',[(90,116),(90,142)])
route('К3Н / Верхняя магистраль','raw',[(70,142),(785,142)])
dot(90,142,'raw')
route('АО / Общая линия воздуха I ступени','air',[(414,115),(1385,115)])
route('К4Н / I → II ступень','s1',[(70,485),(983,485)])
route('К4Н / Спуск к II ступени','s1',[(108,485),(108,585),(956,585)])
route('К8 / Верхний сбор сброса','drain',[(72,511),(851,511)])
route('К8 / Общий сбор сброса','drain',[(72,511),(72,951),(60,951)])
route('К8 / Нижний сбор сброса','drain',[(72,951),(1701,951)])
route('К8Н / Подача промывной воды','wash',[(12,978),(1767,978)])
route('К8Н / Подъём к I ступени','wash',[(48,978),(48,537),(917,537)])
route('К5Н / II → III ступень','s2',[(343,925),(984,925),(984,585),(1892,585)])
route('К6Н / Выход III ступени','s3',[(1273,925),(1908,925)])
for p,k in [((108,485),'s1'),((72,511),'drain'),((72,951),'drain'),((48,978),'wash'),((984,925),'s2')]:dot(*p,k)

for j,C in enumerate([300,620,940],1):
 name=f'Ф1.{j}';F=C-155;R=C-63;Y=310
 equipment.append(dict(name=name,asset=0,x=C-51,y=183,w=102,h=155))
 label(name+' / Обозначение',name,C+12,154,64,20,18,True,'CENTER')
 route(name+' / 1 / Подача К3Н','raw',[(F,142),(F,Y)])
 route(name+' / 1 / Вход в верх фильтра','raw',[(F,Y),(R,Y),(R,159),(C,159),(C,183)])
 dot(F,142,'raw');dot(F,Y,'raw')
 valve(name+' / Затвор 1',1,'Подача до тройника фильтра и верхнего сброса',F,238,'V','open',[F+24,225,42,25])
 route(name+' / 2 / Верхний сброс в К8','drain',[(F,Y),(F,511)])
 valve(name+' / Затвор 2',2,'Сброс сверху',F,430)
 route(name+' / Нижний распределитель','s1',[(C-89,366),(C+114,366)])
 route(name+' / Нижний патрубок','s1',[(C,338),(C,366)])
 for X,n,k,target,role in [(C-89,3,'drain',511,'Сброс снизу'),(C-23,4,'wash',537,'Промывная вода'),(C+43,6,'s1',485,'Выход на II ступень')]:
  route(name+f' / {n} / '+role,k,[(X,366),(X,target)])
  valve(name+f' / Затвор {n}',n,role,X,430,'V','open' if n==6 else 'closed')
  dot(X,366,'s1');dot(X,target,k)
 dot(C,366,'s1');dot(F,511,'drain')
 route(name+' / 5 / Воздух АО','air',[(C+114,115),(C+114,366)])
 valve(name+' / Затвор 5',5,'Воздух',C+114,310)
 dot(C+114,115,'air');dot(C+114,366,'s1')

for stage,centers,kind in [(2,[300,580,860],'s1'),(3,[1230,1510,1790],'s2')]:
 outkind='s2' if stage==2 else 's3'
 for j,C in enumerate(centers,1):
  name=f'Ф{stage}.{j}';F=C-155;R=C-63;Y=750
  equipment.append(dict(name=name,asset=1,x=C-51,y=626,w=102,h=152))
  label(name+' / Обозначение',name,C+12,597,64,20,18,True,'CENTER')
  route(name+' / 1 / Подача',kind,[(F,585),(F,Y)])
  route(name+' / 1 / Вход в верх фильтра',kind,[(F,Y),(R,Y),(R,602),(C,602),(C,626)])
  dot(F,585,kind);dot(F,Y,kind)
  valve(name+' / Затвор 1',1,'Подача до тройника фильтра и верхнего сброса',F,678,'V','open',[F+24,665,42,25])
  route(name+' / 2 / Верхний сброс в К8','drain',[(F,Y),(F,951)])
  valve(name+' / Затвор 2',2,'Сброс сверху',F,870)
  route(name+' / Нижний распределитель',outkind,[(C-89,806),(C+43,806)])
  route(name+' / Нижний патрубок',outkind,[(C,778),(C,806)])
  for X,n,k,target,role in [(C-89,3,'drain',951,'Сброс снизу'),(C-23,4,'wash',978,'Промывная вода'),(C+43,5,outkind,925,'Выход')]:
   route(name+f' / {n} / '+role,k,[(X,806),(X,target)])
   valve(name+f' / Затвор {n}',n,role,X,870,'V','open' if n==5 else 'closed')
   dot(X,806,outkind);dot(X,target,k)
  dot(C,806,outkind);dot(F,951,'drain')

for n,X,Y,start,end,kind,tag in [(1,70,310,142,485,'raw',[16,250,32,25]),(2,956,720,585,925,'s1',[920,660,24,25]),(3,1892,730,585,925,'s2',[1850,665,30,25])]:
 route(f'Z{n} / Обход {n} ступени',kind,[(X,start),(X,end)])
 valve(f'Z{n}',f'Z{n}','Обводная линия / положение неопределённо',X,Y,'V','unknown',tag)
 dot(X,start,kind);dot(X,end,'s'+str(n))

# One source-scale compressor connected to the air manifold.
equipment.append(dict(name='К1',asset=2,x=1450,y=165,w=80,h=61))
route('К1 / Выход в линию АО','air',[(1385,115),(1385,196),(1450,196)])
dot(1385,115,'air')

# Original dosing symbols; both discharge into raw water before the first filter.
equipment += [dict(name='СД1',asset=8,x=1710,y=165,w=50,h=135),dict(name='СД2',asset=9,x=1820,y=165,w=50,h=135)]
route('Дозирование / Общая линия в исходную воду','dose',[(116,142),(116,128),(1845,128)])
route('СД1 / Выход в общую линию дозирования','dose',[(1735,165),(1735,128)])
route('СД2 / Выход в общую линию дозирования','dose',[(1845,165),(1845,128)])
dot(116,142,'raw');dot(1735,128,'dose');dot(1845,128,'dose')

# Six pressure measurements: one at each stage inlet and outlet.
# Pressure symbols are kept in free spaces beside the associated collectors.
pressure(1,'Вход','raw',440,142,440,180)
pressure(1,'Выход','s1',405,485,405,447)
pressure(2,'Вход','s1',470,585,470,620)
pressure(2,'Выход','s2',655,925,655,907)
pressure(3,'Вход','s2',1400,585,1400,620)
pressure(3,'Выход','s3',1585,925,1585,907)
label('I ступень','I СТУПЕНЬ · К3Н → К4Н',224,83,420,20,18,True)
label('II ступень','II СТУПЕНЬ · К4Н → К5Н',165,549,430,24,18,True)
label('III ступень','III СТУПЕНЬ · К5Н → К6Н',1075,549,500,24,18,True)
label('К3Н / Наименование','К3Н · Исходная вода',12,86,190,20,14,True)
label('АО / Наименование','АО · Воздух',690,83,190,20,17)
label('К8 / Наименование','К8',8,925,32,20,13,True)
label('К8Н / Наименование','К8Н',8,950,32,20,13,True)
label('Компрессор / Заголовок','КОМПРЕССОР',1220,83,380,20,18,True)
label('К1 / Обозначение','К1',1545,181,60,25,20,True,'CENTER')
label('Компрессор / Примечание','Линия воздуха АО',1220,245,380,24,18)
label('Дозирование / Заголовок','ДОЗАТОРЫ',1650,83,250,20,18,True)
label('СД1 / Обозначение','СД1',1705,307,60,24,18,True,'CENTER')
label('СД2 / Обозначение','СД2',1815,307,60,24,18,True,'CENTER')
label('Дозирование / Примечание','В исходную воду',1480,140,220,20,14,False,'CENTER')
label('Затворы / Заголовок','ЗАТВОР XYZ: СТУПЕНЬ · ФИЛЬТР · ПОЗИЦИЯ',1220,354,630,26,18,True)
label('Затворы / Общие назначения','1 — подача      2 — сброс сверху      3 — сброс снизу',1220,394,650,25,18)
label('Затворы / Промывка','4 — промывная вода',1220,426,640,24,18)
label('Затворы / I ступень','I ступень:  5 — воздух · 6 — выход',1220,458,640,24,18)
label('Затворы / II–III ступени','II и III ступени:  5 — выход',1220,490,640,24,18)

for kind,x,y,d in [('raw',90,130,'D'),('s1',135,485,'L'),('s1',125,585,'R'),('s2',964,925,'R'),('s2',1004,585,'R'),('s3',1898,925,'R'),('drain',68,951,'L'),('wash',26,978,'R'),('dose',1610,128,'L')]:arrow(kind,x,y,d)

# Compile pipe vectors. Horizontal segments draw first; vertical crossings use
# explicit background-backed bridge arcs. Only registered junctions are joined.
segments=[]
for r in routes:
 for a,b in zip(r['points'],r['points'][1:]):
  segments.append(dict(a=a,b=b,kind=r['kind'],name=r['name'],vertical=a[0]==b[0]))
horiz=[s for s in segments if not s['vertical']]
compiled=[];bridge_count=0
color_segments=[]
for s in sorted(segments,key=lambda z:z['vertical']):
 a,b=s['a'],s['b'];d=f'M{a[0]} {a[1]}';masks=[]
 if s['vertical']:
  x=a[0];lo,hi=sorted([a[1],b[1]])
  crosses=sorted(set(h['a'][1] for h in horiz if lo+8<h['a'][1]<hi-8 and min(h['a'][0],h['b'][0])<x<max(h['a'][0],h['b'][0]) and (x,h['a'][1]) not in junctions))
  d=f'M{x} {lo}'
  for y in crosses:
   arc=f'M{x} {y-7}C{x-10} {y-7} {x-10} {y+7} {x} {y+7}'
   masks.append(arc)
   d+=f'L{x} {y-7}C{x-10} {y-7} {x-10} {y+7} {x} {y+7}';bridge_count+=1
  d+=f'L{x} {hi}'
 else:d+=f'L{b[0]} {b[1]}'
 parts=[]
 cuts=[];before=after=s['kind']
 if s['vertical']:
  if s['name'].startswith('Ф'):
   stage=int(s['name'][1]);inlet='raw' if stage==1 else 's'+str(stage-1);outlet='s'+str(stage)
   if ' / 2 / ' in s['name']:cuts=[430 if stage==1 else 870];before=inlet;after='drain'
   elif ' / 3 / ' in s['name']:cuts=[430 if stage==1 else 870];before=outlet;after='drain'
   elif ' / 4 / ' in s['name']:cuts=[430 if stage==1 else 870];before=outlet;after='wash'
   elif ' / 5 / Воздух' in s['name']:cuts=[310];before='air';after=outlet
  elif s['name'].startswith('Z'):
   stage=int(s['name'][1]);cuts=[310 if stage==1 else 720 if stage==2 else 730];before='raw' if stage==1 else 's'+str(stage-1);after='s'+str(stage)
  intervals=[lo]+[c for c in cuts if lo<c<hi]+[hi]
  for y0,y1 in zip(intervals,intervals[1:]):
   kind=before if not cuts or (y0+y1)/2<cuts[0] else after
   pd=f'M{x} {y0}'
   for cy in crosses:
    if y0<cy<y1:pd+=f'L{x} {cy-7}C{x-10} {cy-7} {x-10} {cy+7} {x} {cy+7}'
   pd+=f'L{x} {y1}'
   parts.append(dict(d=pd,kind=kind))
   color_segments.append(dict(a=(x,y0),b=(x,y1),kind=kind))
 else:
  parts=[dict(d=d,kind=s['kind'])]
  color_segments.append(dict(a=a,b=b,kind=s['kind']))
 compiled.append(dict(name=s['name'],kind=s['kind'],d=d,parts=parts,masks=masks,bounds=[min(a[0],b[0])-14,min(a[1],b[1])-8,abs(a[0]-b[0])+28,abs(a[1]-b[1])+16]))

# Water color changes at valves/equipment; reagent has its own color up to injection.
for (x,y),kind in junctions.items():
 connected=[]
 for seg in color_segments:
  (x0,y0),(x1,y1)=seg['a'],seg['b']
  if (x0==x1==x and min(y0,y1)<=y<=max(y0,y1)) or (y0==y1==y and min(x0,x1)<=x<=max(x0,x1)):
   connected.append(COLORS[seg['kind']])
 if (x,y)==(116,142):
  assert set(connected)=={COLORS['raw'],COLORS['dose']}, ((x,y),connected)
 else:
  assert len(set(connected))<=1, ((x,y),connected)

data=dict(pipes=compiled,junctions=[dict(x=x,y=y,kind=k) for (x,y),k in junctions.items()],equipment=equipment,valves=valves,labels=labels,arrows=arrows,pressure_sensors=pressure_sensors,colors=COLORS,bridgeCount=bridge_count)
assert len(valves)==51
assert len([v for v in valves if v['name'].startswith('Ф1.')])==18
assert len([v for v in valves if v['name'].startswith('Ф2.')])==15
assert len([v for v in valves if v['name'].startswith('Ф3.')])==15
assert len(set(v['name'] for v in valves))==51
(ROOT/'build/layout.json').write_text(json.dumps(data,ensure_ascii=False))
print(json.dumps(dict(valves=len(valves),equipment=len(equipment),pipes=len(compiled),bridges=bridge_count)))
