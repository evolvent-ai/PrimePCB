"""Exclude covered conductor serialization from nominal network totals."""
from collections import defaultdict
from shapely.geometry import shape
from shapely.ops import unary_union
from shapely.geometry import LineString
import math

def effective_objects(objects):
    areas=defaultdict(list)
    for obj in objects:
        if obj.get('kind') in {'zone','pad'} and obj.get('geometry'):
            areas[(obj['net'],obj['layer'])].append(shape(obj['geometry']))
    unions={key:unary_union(values) for key,values in areas.items()}
    covered=set();via_seen=set();duplicates=set();signatures=set()
    for obj in sorted(objects,key=lambda o:o['id']):
        oid=obj['id'];kind=obj.get('kind');key=(obj.get('net'),obj.get('layer'))
        if kind in {'track','arc'} and key in unions and unions[key].covers(shape(obj['geometry'])):
            covered.add(oid)
        if kind=='via':
            signature=(obj.get('net'),obj.get('via_id'))
            if signature in via_seen:duplicates.add(oid)
            via_seen.add(signature)
        elif kind in {'track','arc'}:
            geom=shape(obj['geometry']).normalize()
            signature=(kind,key,geom.wkb)
            if signature in signatures:duplicates.add(oid)
            signatures.add(signature)
    return covered,duplicates

def _lines(geometry):
    if geometry.is_empty: return []
    if geometry.geom_type == 'LineString': return [geometry]
    return [line for part in getattr(geometry, 'geoms', []) for line in _lines(part)]

def _merge(intervals):
    merged=[]
    for lo,hi in sorted(intervals):
        if merged and lo <= merged[-1][1]+1e-8: merged[-1][1]=max(hi,merged[-1][1])
        else: merged.append([lo,hi])
    return merged

def canonical_conductors(objects):
    """Union collinear/cocircular routes before estimating series R and L.

    Physical identifiers remain in the inventory. A canonical conductor is
    assigned once to the first source identifier; all other source objects
    retain an explicit zero allocation. The approximation excludes centerline
    portions whose full width is already contained in same-layer pads/planes.
    """
    areas=defaultdict(list);groups={};allocations={}
    covered_ids,duplicate_ids=effective_objects(objects)
    for obj in objects:
        if obj.get('kind') in {'zone','pad'}:
            areas[(obj['net'],obj['layer'])].append(shape(obj['geometry']))
    areas={key:unary_union(parts) for key,parts in areas.items()}
    for obj in objects:
        if obj.get('kind') not in {'track','arc'}: continue
        oid=obj['id'];allocations[oid]=[]
        if not all(key in obj for key in ['start_mm','end_mm','width_mm']):
            # Older exported fixtures carry only polygons and declared length.
            if oid not in covered_ids and oid not in duplicate_ids:
                allocations[oid]=[dict(obj,source_object_ids=[oid])]
            continue
        start,end=obj['start_mm'],obj['end_mm'];width=float(obj['width_mm'])
        if not (math.isfinite(width) and width>0):raise ValueError('Invalid conductor width')
        base=(obj['net'],obj['layer'],width)
        if obj['kind']=='track':
            dx,dy=end[0]-start[0],end[1]-start[1];length=math.hypot(dx,dy)
            if not length>0:raise ValueError('Zero-length conductor')
            ux,uy=dx/length,dy/length
            if ux < -1e-12 or (abs(ux)<=1e-12 and uy<0):ux,uy=-ux,-uy
            offset=-uy*start[0]+ux*start[1]
            key=('line',base,round(ux,10),round(uy,10),round(offset,7))
            interval=sorted([ux*start[0]+uy*start[1],ux*end[0]+uy*end[1]])
            params=(ux,uy,offset)
        else:
            mid=obj.get('mid_mm')
            if mid is None:raise ValueError('Arc midpoint missing')
            x1,y1=start;x2,y2=mid;x3,y3=end
            den=2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2))
            if abs(den)<1e-15:raise ValueError('Degenerate arc')
            cx=((x1*x1+y1*y1)*(y2-y3)+(x2*x2+y2*y2)*(y3-y1)+(x3*x3+y3*y3)*(y1-y2))/den
            cy=((x1*x1+y1*y1)*(x3-x2)+(x2*x2+y2*y2)*(x1-x3)+(x3*x3+y3*y3)*(x2-x1))/den
            radius=math.hypot(x1-cx,y1-cy)
            angles=[math.atan2(y-cy,x-cx)%(2*math.pi) for x,y in [start,mid,end]]
            a,m,b=angles
            if (m-a)%(2*math.pi)>(b-a)%(2*math.pi):a,b=b,a
            interval=[a,a+(b-a)%(2*math.pi)]
            key=('arc',base,round(cx,7),round(cy,7),round(radius,7));params=(cx,cy,radius)
        group=groups.setdefault(key,dict(obj=obj,params=params,intervals=[],sources=[]))
        group['sources'].append(oid)
        if key[0]=='arc' and interval[1]>2*math.pi:
            group['intervals'].extend([[interval[0],2*math.pi],[0,interval[1]-2*math.pi]])
        else:group['intervals'].append(interval)
    for key,group in sorted(groups.items()):
        sample=group['obj'];sources=sorted(set(group['sources']));owner=sources[0]
        plane=areas.get((sample['net'],sample['layer']))
        covered=plane.buffer(-sample['width_mm']/2) if plane is not None else None
        for lo,hi in _merge(group['intervals']):
            if key[0]=='line':
                ux,uy,offset=group['params']
                line=LineString([(ux*t-uy*offset,uy*t+ux*offset) for t in [lo,hi]])
            else:
                cx,cy,radius=group['params'];n=max(2,math.ceil((hi-lo)*radius/.01))
                line=LineString([(cx+radius*math.cos(lo+(hi-lo)*i/n),cy+radius*math.sin(lo+(hi-lo)*i/n)) for i in range(n+1)])
            visible=line.difference(covered) if covered is not None else line
            for part in _lines(visible):
                if part.length>1e-9:allocations[owner].append(dict(sample,length_mm=part.length,source_object_ids=sources))
    return allocations

def net_copper_area(objects):
    layers=defaultdict(list)
    for obj in objects:layers[obj['layer']].append(shape(obj['geometry']))
    return sum(unary_union(parts).area for parts in layers.values())
