"""Trace topology normalization and isolated KiCad witness serialization."""
from collections import defaultdict
from pathlib import Path
import itertools,json,math,subprocess
import pcbnew as k

EPS=2e-6
def xy(p):return (round(p.x/1e6,6),round(p.y/1e6,6))
def pt(p):return k.VECTOR2I(round(p[0]*1e6),round(p[1]*1e6))
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def length(a,b):return math.dist(a,b)
def on(p,a,b):
 d=sub(b,a);v=sub(p,a);l=length(a,b)
 return l>EPS and abs(cross(d,v))<=EPS*l and -EPS<=sum(x*y for x,y in zip(v,d))<=l*l+EPS*l
def collinear(a,b,c):
 u=sub(b,a);v=sub(c,b)
 return abs(cross(u,v))<EPS*(length(a,b)+length(b,c)) and sum(x*y for x,y in zip(u,v))>0
def octilinear(a,b,tol):
 angle=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
 return abs((angle+22.5)%45-22.5)<=tol
def simplify(points):
 out=[]
 for p in points:
  if out and length(p,out[-1])<EPS:continue
  while len(out)>1 and collinear(out[-2],out[-1],p):out.pop()
  out.append(p)
 return out

def normalize(board):
 """Split endpoint/interior junctions, collapse collinear degree-two chains."""
 raw=[];vias=[];arcs=[]
 for t in board.GetTracks():
  if isinstance(t,k.PCB_VIA):vias.append(t);continue
  if isinstance(t,k.PCB_ARC):arcs.append(t);continue
  a,b=xy(t.GetStart()),xy(t.GetEnd())
  if length(a,b)>EPS:raw.append(dict(a=a,b=b,net=t.GetNetname(),code=t.GetNetCode(),layer=t.GetLayer(),width=t.GetWidth()/1e6))
 raw.sort(key=lambda e:(e['net'],e['layer'],e['width'],*sorted((e['a'],e['b']))))
 cuts=[{s['a'],s['b']} for s in raw]
 for i,s in enumerate(raw):
  for j in range(i):
   t=raw[j]
   if (s['net'],s['layer'])!=(t['net'],t['layer']):continue
   for p in (s['a'],s['b']):
    if on(p,t['a'],t['b']):cuts[j].add(p)
   for p in (t['a'],t['b']):
    if on(p,s['a'],s['b']):cuts[i].add(p)
   u,v=sub(s['b'],s['a']),sub(t['b'],t['a']);den=cross(u,v)
   if abs(den)>EPS:
    f=cross(sub(t['a'],s['a']),v)/den
    p=tuple(round(s['a'][n]+f*u[n],6) for n in (0,1))
    if on(p,s['a'],s['b']) and on(p,t['a'],t['b']):cuts[i].add(p);cuts[j].add(p)
  for v in vias:
   if v.GetNetname()==s['net'] and on(xy(v.GetPosition()),s['a'],s['b']):cuts[i].add(xy(v.GetPosition()))
 edges=[];seen=set();adj=defaultdict(list)
 for s,points in zip(raw,cuts):
  points=sorted(points,key=lambda p:length(s['a'],p))
  for a,b in zip(points,points[1:]):
   if length(a,b)<=EPS:continue
   key=(s['net'],s['layer'],s['width'],*sorted((a,b)))
   if key in seen:continue
   seen.add(key);e=dict(s,a=a,b=b);idx=len(edges);edges.append(e)
   for p in (a,b):adj[(s['net'],s['layer'],p)].append(idx)
 pads=[p for f in board.GetFootprints() for p in f.Pads()]
 def terminal(node):
  net,layer,p=node
  if len(adj[node])!=2:return True
  if any(v.GetNetname()==net and length(p,xy(v.GetPosition()))<EPS for v in vias):return True
  if any(a.GetNetname()==net and a.GetLayer()==layer and (length(p,xy(a.GetStart()))<EPS or length(p,xy(a.GetEnd()))<EPS) for a in arcs):return True
  return any(q.GetNetname()==net and q.IsOnLayer(layer) and q.HitTest(pt(p)) for q in pads)
 visited=set();chains=[]
 def walk(start,edgeid):
  points=[start[2]];ids=[];node=start;eid=edgeid
  while eid not in visited:
   visited.add(eid);ids.append(eid);e=edges[eid]
   p=e['b'] if e['a']==node[2] else e['a'];points.append(p)
   node=(e['net'],e['layer'],p)
   if terminal(node):break
   nxt=next(x for x in adj[node] if x!=eid)
   if abs(edges[nxt]['width']-e['width'])>EPS:break
   eid=nxt
  # A normalized edge carries all underlying split-edge identities.
  merged=[]
  for i,eid in enumerate(ids):
   a,b=points[i:i+2]
   if merged and collinear(merged[-1]['a'],a,b):merged[-1]['b']=b;merged[-1]['ids'].append(eid)
   else:merged.append(dict(edges[eid],a=a,b=b,ids=[eid]))
  if merged:chains.append(merged)
 for node in sorted(adj):
  if terminal(node):
   for eid in adj[node]:
    if eid not in visited:walk(node,eid)
 for i,e in enumerate(edges):
  if i not in visited:walk((e['net'],e['layer'],e['a']),i)
 return edges,chains,pads,vias,arcs

def canonical_paths(a,b):
 """Finite endpoint postures: straight, HV/VH, 45-degree and symmetric escapes."""
 dx,dy=b[0]-a[0],b[1]-a[1];sx=1 if dx>=0 else -1;sy=1 if dy>=0 else -1;d=min(abs(dx),abs(dy))
 paths=[[a,b],[a,(b[0],a[1]),b],[a,(a[0],b[1]),b],
  [a,(a[0]+sx*d,a[1]+sy*d),b],[a,(b[0]-sx*d,b[1]-sy*d),b]]
 for f in (.25,.5,.75):
  if abs(dx)>=abs(dy):
   x=a[0]+sx*(abs(dx)-d)*f
   paths.append([a,(x,a[1]),(x+sx*d,b[1]),b])
  else:
   y=a[1]+sy*(abs(dy)-d)*f
   paths.append([a,(a[0],y),(b[0],y+sy*d),b])
 seen=set()
 for path in paths:
  path=simplify(path);key=tuple(path)
  if key not in seen and len(path)>=2 and all(octilinear(x,y,.001) for x,y in zip(path,path[1:])):
   seen.add(key);yield path


def replacements(points,max_segments):
 def two(a,b):
  dx,dy=b[0]-a[0],b[1]-a[1];sx=1 if dx>=0 else -1;sy=1 if dy>=0 else -1;d=min(abs(dx),abs(dy))
  return [[a,b],[a,(b[0],a[1]),b],[a,(a[0],b[1]),b],
   [a,(a[0]+sx*d,a[1]+sy*d),b],[a,(b[0]-sx*d,b[1]-sy*d),b]]
 a,b=points[0],points[-1];candidates=two(a,b)
 for m in points[1:-1]:
  for left,right in itertools.product(two(a,m),two(m,b)):candidates.append(left+right[1:])
 seen=set();old=sum(length(x,y) for x,y in zip(points,points[1:]))
 for path in candidates:
  path=simplify(path);key=tuple(path)
  if key in seen:continue
  seen.add(key)
  if len(path)-1>max_segments or len(path)<2:continue
  if not all(octilinear(x,y,.001) for x,y in zip(path,path[1:])):continue
  if sum(length(x,y) for x,y in zip(path,path[1:]))>old+EPS:continue
  yield path


if __name__=='__main__':
 import sys
 req=json.loads(Path(sys.argv[2]).read_text());b=k.LoadBoard(req['candidate'])
 # Retain SWIG handles through SaveBoard. Releasing removed objects early can
 # invalidate KiCad 9's connectivity cache during native zone filling.
 removed_tracks=list(b.GetTracks())
 for t in removed_tracks:
  if (not isinstance(t,(k.PCB_VIA,k.PCB_ARC)) or isinstance(t,k.PCB_VIA) and t.m_Uuid.AsString() in req['remove_vias']):b.Remove(t)
 new_tracks=[]
 for s in req['edges']+[dict(req['exemplar'],a=a,b=bp) for a,bp in zip(req['path'],req['path'][1:])]:
  t=k.PCB_TRACK(b);t.SetStart(pt(s['a']));t.SetEnd(pt(s['b']));t.SetWidth(round(s['width']*1e6));t.SetLayer(s['layer']);t.SetNetCode(s['code']);b.Add(t);new_tracks.append(t)
 b.BuildConnectivity()
 for z in b.Zones():z.UnFill()
 if b.Zones() and not k.ZONE_FILLER(b).Fill(b.Zones()):raise RuntimeError('Probe zone refill failed')
 k.SaveBoard(req['output'],b)

