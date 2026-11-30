from pathlib import Path
import json, base64, re, xml.etree.ElementTree as E

ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'build/layout.json').read_text())
P=json.loads((ROOT/'build/pipe_gaps.json').read_text())
S='http://www.w3.org/2000/svg';I='http://www.inkscape.org/namespaces/inkscape';X='http://www.w3.org/1999/xlink'
E.register_namespace('',S);E.register_namespace('inkscape',I);E.register_namespace('xlink',X)
def n(tag,attrs=None,parent=None,**kw):
 a={k.replace('_','-'):str(v) for k,v in (attrs or {}).items()};a.update({k.replace('_','-'):str(v) for k,v in kw.items()})
 e=E.Element('{'+S+'}'+tag,a)
 if parent is not None:parent.append(e)
 return e
def named(e,name):e.set('{'+I+'}label',name);return e
root=n('svg',dict(width=1920,height=1080,viewBox='0 0 1920 1080',version='1.1'))
n('title',parent=root).text='ЛОС-40 / Мнемосхема / 1920×1080'
n('desc',parent=root).text=f'Редактируемая мнемосхема: 51 электрозатвор, 9 фильтров, 1 компрессор К1, 2 дозатора СД1/СД2 в исходную воду, {len(D["pressure_sensors"])} точек измерения давления PE: на входе и выходе каждой ступени. Входные затворы расположены перед тройниками фильтров и верхнего сброса. Цвет труб меняется только у оборудования и затворов. {P["gaps"]} несоединённых пересечения показаны разрывами. Трубы под затворами отсутствуют.'
defs=n('defs',parent=root)
for key,c0,c1 in [('navy','#3B5363','#203646'),('active','#06A9FF','#0089EF')]:
 g=n('linearGradient',dict(id=key,x1=0,y1=0,x2=0,y2=1),defs)
 n('stop',dict(offset=0,stop_color=c0),g);n('stop',dict(offset=1,stop_color=c1),g)
files=['WTP_filters_F1_1_on.png','WTP_filters_F2_1_on.png','WTP_compressors_K1_off.png','WTP_valves_vertical_complete_closed_off.png','WTP_valves_vertical_complete_open_off.png','WTP_valves_vertical_complete_unknown_off.png','WTP_valves_horizontal_complete_open_off.png','user.png','WTP_dosing_SD1_off.png','WTP_dosing_SD2_off.png']
sizes=[(102,155),(102,152),(80,61),(51,46),(51,46),(51,46),(46,50),(48,48),(50,135),(50,135)]
base=ROOT/'assets'
for j,f in enumerate(files):
 w,h=sizes[j];im=n('image',dict(id=f'asset{j}',width=w,height=h),defs)
 im.set('{'+X+'}href','data:image/png;base64,'+base64.b64encode((base/f).read_bytes()).decode())
def layer(name,key):
 g=n('g',dict(id=key),root);g.set('{'+I+'}groupmode','layer');named(g,name);return g
def use(parent,index,x=0,y=0,name=None,mirror=False):
 g=n('g',dict(transform=f'translate({x+sizes[index][0]} {y}) scale(-1 1)' if mirror else f'translate({x} {y})'),parent)
 if name:named(g,name)
 u=n('use',parent=g);u.set('{'+X+'}href',f'#asset{index}');return g
def rect(parent,x,y,w,h,fill,stroke=None,r=0,name=None):
 a=dict(x=x,y=y,width=w,height=h,fill=fill)
 if stroke:a.update(stroke=stroke,stroke_width=1.2)
 if r:a.update(rx=r,ry=r)
 e=n('rect',a,parent)
 if name:named(e,name)
 return e
def text(parent,label,content,x,y,w,h,size=18,bold=False,align='LEFT',color='#172934'):
 if not content:return
 lines=content.split('\n');line=size*1.15
 y0=y+(h-len(lines)*line)/2+size*.88
 xx=x+w/2 if align=='CENTER' else x+w if align=='RIGHT' else x
 t=n('text',dict(x=xx,y=y0,fill=color,font_family='Arial, Liberation Sans, sans-serif',font_size=size,font_weight=700 if bold else 400,text_anchor={'LEFT':'start','CENTER':'middle','RIGHT':'end'}[align]),parent)
 t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
 named(t,label)
 for j,s in enumerate(lines):n('tspan',dict(x=xx,y=y0+j*line),t).text=s
 return t

rect(root,0,0,1920,1080,'#EFF9FC',name='Фон панели')
pipes=layer('01 / Трубы','pipes')
source=E.fromstring(P['svg']);paths=[]
for el in source.iter('{'+S+'}path'):
 if el.get('id','').startswith('pipe_'):
  k=el.get('id');paths.append((el.get('d'),el.get('stroke'),P['names'][k]))
for key,label,width,color in [('outlines','Контуры',7,None),('flows','Вода / Осветление по ступеням',4,None),('highlights','Белая полоса / Объём',.8,'white')]:
 g=n('g',dict(id=key),pipes);named(g,label)
 for j,(d,c,name) in enumerate(paths):
  a=dict(id=f'{key}-{j}',d=d,fill='none',stroke='#4D6978' if key=='outlines' else c if key=='flows' else 'white',stroke_width=width,stroke_linejoin='round',stroke_linecap='butt')
  if key=='highlights':a.update(transform='translate(-.8 -.8)',stroke_opacity=.68)
  named(n('path',a,g),name)
dirs={'R':'M-7 -7L7 0L-7 7Z','L':'M7 -7L-7 0L7 7Z','D':'M-7 -7L0 7L7 -7Z'}
for a in D['arrows']:
 named(n('path',dict(d=dirs[a['direction']],transform=f'translate({a["x"]} {a["y"]})',fill=D['colors'][a['kind']],stroke='#4D6978',stroke_width=1.2),pipes),'Направление / '+a['kind'])
for sensor in D['pressure_sensors']:
 tx,ty=sensor['tap'];x,y,r=sensor['x'],sensor['y'],sensor['r']
 end_y=y-r if ty<y else y+r
 d=f'M{tx} {ty}L{x} {end_y}'
 group=n('g',parent=pipes);named(group,sensor['name']+' / Отбор давления')
 n('path',dict(d=d,fill='none',stroke='#4D6978',stroke_width=4),group)
 n('path',dict(d=d,fill='none',stroke=D['colors'][sensor['kind']],stroke_width=2),group)

eq=layer('02 / Оборудование','equipment')
for e in D['equipment']:use(eq,e['asset'],e['x'],e['y'],e['name'],mirror=e.get('mirror',False))
for sensor in D['pressure_sensors']:
 named(n('circle',dict(cx=sensor['x'],cy=sensor['y'],r=sensor['r'],fill='white',stroke='#4D6978',stroke_width=1.5),eq),sensor['name'])
valves=layer('03 / Электрозатворы — 51','valves')
for v in D['valves']:
 horizontal=v['orientation']=='H';index=6 if horizontal else 5 if v['state']=='unknown' else 4 if v['state']=='open' else 3
 code=v['name'].split(' / ')[0][1:].replace('.','')+str(int(v['num'])) if not v['name'].startswith('Z') else v['name']
 name=v['name'] if v['name'].startswith('Z') else v['name'].split(' / ')[0]+' / Затвор '+code
 use(valves,index,v['x']-(23 if horizontal else 36),v['y']-(37 if horizontal else 23),name)

labels=layer('04 / Подписи','labels')
for l in D['labels']:
 if l['name'].endswith(' / Номер'):rect(labels,l['x'],l['y'],l['w'],l['h'],'white','#537187',3,l['name']+' / Ячейка')
 text(labels,l['name'],l['text'],l['x'],l['y'],l['w'],l['h'],l['size'],l['bold'],l['align'])
legend=n('g',parent=labels)
named(legend,'Условные обозначения')
rect(legend,112,177,540,273,'#EFF9FC','#AFC6D2',3,'Рамка')
text(legend,'Заголовок','УСЛОВНЫЕ ОБОЗНАЧЕНИЯ',124,187,516,28,17,True,'CENTER')
rect(legend,344,226,1,197,'#AFC6D2',name='Разделитель')
for j,(code,description) in enumerate([
 ('К1','Компрессор'),
 ('СД1, СД2','Дозаторы'),
 ('PE','Датчик давления'),
 ('Z1–Z3','Байпасные затворы'),
]):
 y=226+j*26
 text(legend,code,code,128,y,72,24,14,True)
 text(legend,description,description,202,y,136,24,14)
for j,(kind,description) in enumerate([
 ('raw','Исходная вода'),
 ('s1','Вода после I ступени'),
 ('s2','Вода после II ступени'),
 ('s3','Очищенная вода'),
 ('drain','Сброс'),
 ('wash','Промывочная вода'),
 ('air','Воздух'),
 ('dose','Раствор гипохлорита натрия'),
]):
 y=237+j*25
 for width,color in [(7,'#4D6978'),(4,D['colors'][kind])]:
  n('path',dict(d=f'M359 {y}H396',stroke=color,stroke_width=width),legend)
 text(legend,description,description,407,y-11,235,22,15)
for j,(color,state) in enumerate([('#31D63B','Открыт'),('#DCEAF0','Закрыт'),('#FFD644','Не определено')]):
 y=345+j*26
 rect(legend,128,y,13,13,color,'#456071',name=state)
 text(legend,state,state,150,y-5,150,23,14)

ui=layer('05 / Полосы панели','panel')
rect(ui,0,0,1920,81,'url(#navy)',name='Верхняя полоса')
text(ui,'ЛОС-40 / Заголовок панели','ЛОС-40',30,16,180,46,30,True,color='white')
text(ui,'Название экрана','Мнемосхема очистных сооружений',224,22,580,36,22,color='white')
for name,x,w in [('Роль пользователя',960,271),('Авторизация',1250,240),('Дата и время',1510,402)]:rect(ui,x,11,w,60,'#284254','#637E90',3,name)
use(ui,7,975,17,'Пользователь / Символ из архива')
for label,content,x,w,size,bold in [('Роль пользователя / Значение','ОПЕРАТОР',1030,190,22,True),('Авторизация / Кнопка','АВТОРИЗАЦИЯ',1260,220,22,True),('Дата / Значение','21.11.2026',1525,207,23,True),('Время / Нет текущих данных','—:—:—',1745,150,23,False)]:text(ui,label,content,x,24,w,31,size,bold,'CENTER','white')
rect(ui,0,989,1920,91,'#172E40',name='Нижняя полоса')
icons=json.loads((ROOT/'assets/nav_icons.json').read_text())
for j,(name,title) in enumerate([('Мнемосхема','МНЕМОСХЕМА'),('Настройки','НАСТРОЙКИ'),('Сообщения','СООБЩЕНИЯ /\nАРХИВ АВАРИЙ'),('Сервис','СЕРВИС'),('Резерв','')]):
 x=[8,390,773,1155,1538][j];g=n('g',parent=ui);named(g,name)
 r=rect(g,x,998,375,76,'url(#active)' if j==0 else 'url(#navy)','#4DC7FF' if j==0 else '#688494',name='Фон / '+name);r.set('stroke-width','2')
 if name in icons:
  ig=n('g',dict(transform=f'translate({x+12} 1012)'),g);named(ig,'Иконка / '+name)
  for path in E.fromstring(icons[name]):ig.append(path)
 text(g,'Кнопка / '+name,title,x+80,1007,278,58,25,True,color='white')

out=ROOT/'output';out.mkdir(exist_ok=True)
E.ElementTree(root).write(out/'LOS40_editable.svg',encoding='utf-8',xml_declaration=True)
print(json.dumps(dict(file=str(out/'LOS40_editable.svg'),bytes=(out/'LOS40_editable.svg').stat().st_size,valves=len(D['valves']),layers=5,paths=len(paths)),ensure_ascii=False))
