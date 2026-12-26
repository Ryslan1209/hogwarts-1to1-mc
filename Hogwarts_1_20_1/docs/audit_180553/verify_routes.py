"""Проверка модели прохождения 01 по экспорту аудита 18:05:53.
Python 3.10+ без пакетов. Читает только соседние таблицы. Не обращается к игре.
Четыре направления по полу. Лестницы моделируются по осевой дорожке.
Контрольная точка назначения перед картиной. Положение А соответствует экспорту.
"""
from pathlib import Path
from collections import deque, Counter
import csv, io, zipfile, math, itertools
out = Path(__file__).resolve().parent
b = {}
tw = {}
owner = {}
groups = [set() for _ in range(6)]
with zipfile.ZipFile(out / 'coordinates.zip') as archive:
    for name in ('tower.csv', 'approach.csv'):
        with archive.open(name) as stream, io.TextIOWrapper(stream,encoding='utf-8-sig',newline='') as f:
            reader = csv.reader(f, delimiter=';')
            next(reader)
            for row in reader:
                p = tuple(map(int, row[:3]))
                if name == 'tower.csv':
                    tw[p] = b[p] = row[4]
                    if row[3] == 'Марши и мостики':
                        owner[p] = 'moving'
                    if row[6]:
                        groups[int(row[6])-1].add(p)
                else:
                    b[p] = row[3]
assert len(tw)==88915
with (out/'entities.csv').open(encoding='utf-8-sig',newline='') as f:
    e=[{'Pos':list(map(float,r[:3])),'id':r[3]} for r in list(csv.reader(f,delimiter=';'))[1:]]
env=[]
for i, a in enumerate(groups):
    t = 9 if i%2 else -9
    bb = {(2*t-z,y,x) for x,y,z in a}
    assert len(a)==109 and len(bb)==109 and not (bb & (b.keys()-a))
    assert sum('carpeted_limestone' in b[p] for p in a)==24
    env.append((a,bb))
def csvfile(name,header,rows):
    with (out / name).open(encoding='utf-8-sig',newline='') as f:
        actual = list(csv.reader(f,delimiter=';'))[1:]
    expected = [[str(v) if v is not None else '' for v in row] for row in rows]
    assert actual==expected, name
def cross(p):
 x,y,z=p
 return y in range(73,122,8) and min(abs(x),abs(z))==14 and max(abs(x),abs(z)) in [15,16,17]
bad={p for p in tw if cross(p)}
assert len(bad)==168 and set(tw[p] for p in bad)=={'minecraft:stone_brick_wall'}
def group(g):
 comp=[];remain=set(g)
 while remain:
  q=[remain.pop()];cur=set(q)
  while q:
   x,y,z=q.pop()
   for v in [(x+1,y,z),(x-1,y,z),(x,y,z+1),(x,y,z-1)]:
    if v in remain:
     cur.add(v);remain.remove(v);q.append(v)
  comp.append(cur)
 return sorted(comp,key=len,reverse=True)
poses=[]
for i,(a,bb) in enumerate(env):
 py=72+i*8;px=pz=-9 if not i%2 else 9
 new={(px+pz-z,y,pz+x-px):b[x,y,z] for x,y,z in a}
 assert set(new)==bb and len(new)==109
 poses.append(({p:b[p] for p in a},new))
for a,bb in env:
 for p in a:del b[p]
avoid={(math.floor(t['Pos'][0]),math.floor(t['Pos'][1])-1,math.floor(t['Pos'][2])) for t in e if 'armor_stand' in t['id']}
def ok(x,y,z):
 return (x,y,z) not in avoid and b.get((x,y+1,z),'') in ('','minecraft:red_carpet') and (x,y+2,z) not in b
def walk(x,y,z):
 return b.get((x,y,z),'') in ('minecraft:dark_oak_planks','minecraft:spruce_planks','minecraft:red_wool','minecraft:yellow_terracotta','minecraft:polished_andesite','minecraft:polished_deepslate','create:cut_limestone_bricks','hogwarts_core:hogwarts_limestone_carved','minecraft:stone_bricks','hogwarts_core:hogwarts_limestone') and ok(x,y,z)
def link(adj,l,r):
 assert l in adj and r in adj,(l,r)
 adj[l].add(r);adj[r].add(l)
def bfs(adj,start,goal):
 q=deque([start]);d={start:None}
 while q:
  v=q.popleft()
  if v==goal:
   path=[]
   while v: path.append(v);v=d[v]
   return path[::-1]
  for n in sorted(adj[v]):
   if n not in d:q.append(n);d[n]=v
 return []
def scenario(repair):
 if repair:
  for x,y,z in bad:
   if max(abs(x),abs(z))==16:b[x,y,z]='minecraft:red_carpet'
   else:b.pop((x,y,z))
 adj={};components=[]
 for f in range(8):
  y=64+8*f
  loz=-17 if f else -36
  hix=17 if f else 30
  reg={(x,y,z) for x in range(-17,hix+1) for z in range(loz,18) if walk(x,y,z) and (not f or max(abs(x),abs(z))>=14 or owner.get((x,y,z))=='moving')}
  if f:
   gal={p for p in reg if max(abs(p[0]),abs(p[2]))>=14}
   components.append(len(group(gal)))
  for x,_,z in reg:
   adj[x,y,z]=reg & {(x+1,y,z),(x-1,y,z),(x,y,z+1),(x,y,z-1)}
 for i in range(6):
  py=72+i*8;px=pz=-9 if not i%2 else 9
  for x in range(px-1,px+2):
   for z in range(pz-1,pz+2):
    assert ok(x,py,z)
    adj[x,py,z]=set()
  for x in range(px-1,px+2):
   for z in range(pz-1,pz+2):
    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
     p=(x+dx,py,z+dz)
     if p in adj:link(adj,(x,py,z),p)
 rise=[(0,64,5)]+[(0,y,y-59) for y in range(65,73)]+[(0,72,14)]
 for p in rise[1:-1]:
  assert ('stair' in b[p] or 'trick_step' in b[p]) and ok(*p)
  adj[p]=set()
 for p,q in zip(rise,rise[1:]):link(adj,p,q)
 start=(28,64,-32);target=(-17,120,0)
 print('repair',repair,'components',components,'entry',len(bfs(adj,start,(0,72,14))),'s1',len(bfs(adj,start,(-9,72,-9))))
 results=[]
 for state in itertools.product((0,1),repeat=6):
  sim=adj.copy()
  for i,ang in enumerate(state):
   py=72+i*8;px=pz=-9 if not i%2 else 9
   dx,dz=((1,0),(0,1))[ang]
   if i%2:dx*=-1;dz*=-1
   route=[(px+dx,py,pz+dz)]+[(px+k*dx,py+k-1,pz+k*dz) for k in range(2,10)]+[(px+10*dx,py+8,pz+10*dz)]
   cur=poses[i][ang]
   for k in range(2,10):
    for side in (-1,0,1):
     x,y,z=px+k*dx+side*dz,py+k-1,pz+k*dz+side*dx
     assert 'carpeted' in cur[x,y,z] and ok(x,y,z) and all((x,y+j,z) not in cur for j in (1,2))
   for p in route:sim[p]=set(sim.get(p,set()))
   for p,q in zip(route,route[1:]):link(sim,p,q)
  path=bfs(sim,start,target)
  results.append((''.join('AB'[v] for v in state),len(path)-1 if path else None))
  if repair and not any(state):csvfile('route_AAAAAA.csv',['X','Y пола','Z'],path)
 print('success',sum(v is not None for k,v in results),Counter(v for k,v in results))
 return results,components
with (out/'gallery_fix.csv').open(encoding='utf-8-sig',newline='') as f:
 rows=list(csv.reader(f,delimiter=';'))[1:]
 assert len(rows)==len(bad)==168
 assert {tuple(map(int,r[:3])) for r in rows}==bad
 for sx,sy,sz,a,c in rows:
  p=int(sx),int(sy),int(sz)
  assert a==b[p] and c==('minecraft:red_carpet' if max(abs(p[0]),abs(p[2]))==16 else 'minecraft:air')
if __name__=='__main__':
 orig,a=scenario(False); fixed,c=scenario(True)
 csvfile('route_tests.csv',['S1–S6','Путь по исходным блокам, рёбер (пусто — пути нет)','Модель после правки, рёбер'],[(k,v,n) for (k,v),(_,n) in zip(orig,fixed)])

 assert a==[8]*7 and c==[1]*7 and not any(v for _,v in orig) and all(v for _,v in fixed)
 print('OK  |  168  |  0/64  ->  64/64')
