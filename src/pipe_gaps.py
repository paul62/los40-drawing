import json, math, importlib.util
from pathlib import Path

PROJECT=Path(__file__).resolve().parents[1]
root=PROJECT/'build'
root.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('layout',PROJECT/'src/layout.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

# Keep the hydraulic graph, color boundaries and symbol positions unchanged.
# Split at genuine junctions; crossing lines remain independent graph edges.
split_points=set(m.junctions)
for s in m.color_segments:split_points.update([tuple(s['a']),tuple(s['b'])])
edges=[]
for i,s in enumerate(m.color_segments):
 a,b=tuple(s['a']),tuple(s['b']);vert=a[0]==b[0]
 points=[p for p in split_points if (p[0]==a[0] and min(a[1],b[1])<=p[1]<=max(a[1],b[1]))] if vert else [p for p in split_points if p[1]==a[1] and min(a[0],b[0])<=p[0]<=max(a[0],b[0])]
 points.sort(key=lambda p:p[1] if vert else p[0])
 for p,q in zip(points,points[1:]):
  if p!=q:edges.append(dict(a=p,b=q,kind=s['kind'],source=i))

graph={}
for i,e in enumerate(edges):
 for k in ['a','b']:graph.setdefault(e[k],[]).append((i,k))
trim={};curves=[]
for point,incident in graph.items():
 if len(incident)!=2:continue
 (i,k),(j,l)=incident;e,f=edges[i],edges[j]
 if m.COLORS[e['kind']]!=m.COLORS[f['kind']]:continue
 other=lambda edge,key:edge['b' if key=='a' else 'a']
 u=other(e,k);v=other(f,l)
 du=math.dist(point,u);dv=math.dist(point,v)
 u=((u[0]-point[0])/du,(u[1]-point[1])/du)
 v=((v[0]-point[0])/dv,(v[1]-point[1])/dv)
 if abs(u[0]*v[0]+u[1]*v[1])>1e-6:continue
 r=min(4,du/2,dv/2)
 p=(point[0]+u[0]*r,point[1]+u[1]*r)
 q=(point[0]+v[0]*r,point[1]+v[1]*r)
 trim[(i,k)]=p;trim[(j,l)]=q
 sweep=1 if (-u[0])*v[1]-(-u[1])*v[0]>0 else 0
 curves.append(dict(name=f'Поворот / R{r:g} / {point[0]},{point[1]}',kind=e['kind'],d=f'M{p[0]:g} {p[1]:g}A{r:g} {r:g} 0 0 {sweep} {q[0]:g} {q[1]:g}'))

crosses=set()
for s in m.segments:
 if not s['vertical']:continue
 x=s['a'][0];lo,hi=sorted([s['a'][1],s['b'][1]])
 for h in m.horiz:
  y=h['a'][1]
  if lo+8<y<hi-8 and min(h['a'][0],h['b'][0])<x<max(h['a'][0],h['b'][0]) and (x,y) not in m.junctions:crosses.add((x,y))

paths=[]
for i,e in enumerate(edges):
 a=trim.get((i,'a'),e['a']);b=trim.get((i,'b'),e['b'])
 vertical=a[0]==b[0];axis=1 if vertical else 0;fixed=a[1-axis]
 lo,hi=sorted([a[axis],b[axis]]);excluded=[]
 if vertical:
  excluded += [(cy-8,cy+8) for cx,cy in crosses if cx==fixed and lo<cy<hi]
 for v in m.valves:
  if vertical and v['orientation']=='V' and v['x']==fixed:excluded.append((v['y']-23,v['y']+23))
  if not vertical and v['orientation']=='H' and v['y']==fixed:excluded.append((v['x']-23,v['x']+23))
 intervals=[(lo,hi)]
 for q0,q1 in excluded:
  updated=[]
  for p0,p1 in intervals:
   if q1<=p0 or q0>=p1:updated.append((p0,p1));continue
   if p0<q0:updated.append((p0,min(p1,q0)))
   if p1>q1:updated.append((max(p0,q1),p1))
  intervals=updated
 d=''
 for p0,p1 in intervals:
  if p1-p0<0.01:continue
  d+=f'M{fixed:g} {p0:g}L{fixed:g} {p1:g}' if vertical else f'M{p0:g} {fixed:g}L{p1:g} {fixed:g}'
 if not d:continue
 paths.append(dict(name=f'Труба / {e["kind"]} / {e["a"][0]},{e["a"][1]} → {e["b"][0]},{e["b"][1]}',kind=e['kind'],d=d))
paths+=curves

# Outlines render below every colored core, so tees join without dark seams.
import html
outline=[];core=[]
for i,p in enumerate(paths):
 outline.append(f'<path id="edge_{i}" d="{p["d"]}" fill="none" stroke="#4D6978" stroke-width="7" stroke-linejoin="round" stroke-linecap="butt"/>')
 core.append(f'<path id="pipe_{i}" d="{p["d"]}" fill="none" stroke="{m.COLORS[p["kind"]]}" stroke-width="4" stroke-linejoin="round" stroke-linecap="butt"/>')
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><g id="Contours">'+''.join(outline)+'</g><g id="Flows">'+''.join(core)+'</g></svg>'
data=dict(svg=svg,names={f'pipe_{i}':p['name'] for i,p in enumerate(paths)},gaps=len(crosses),corners=len(curves),paths=len(paths),radius=4)
(root/'pipe_gaps.json').write_text(json.dumps(data,ensure_ascii=False))
print(json.dumps({k:v for k,v in data.items() if k not in ['svg','names']}))
