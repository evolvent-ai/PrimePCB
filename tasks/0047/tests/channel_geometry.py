"""Bounded octilinear whole-board channel search; absence is never a proof."""
import heapq
import math
from shapely.geometry import LineString, Point, shape
from shapely.ops import unary_union
from shapely.prepared import prep
from copper_graph import GeometryUnavailable


def _connectors(a,b):
    dx=b[0]-a[0];dy=b[1]-a[1]
    sx=1 if dx>=0 else -1;sy=1 if dy>=0 else -1;d=min(abs(dx),abs(dy))
    for bend in ((a[0]+sx*d,a[1]+sy*d),(b[0]-sx*d,b[1]-sy*d)):
        result=[a]
        if math.dist(a,bend)>1e-10:result.append(bend)
        if math.dist(result[-1],b)>1e-10:result.append(b)
        yield result


def _length(path):return sum(math.dist(a,b) for a,b in zip(path,path[1:]))


def free_channel_domain(data,net,layer,width,clearance,edge_clearance,hole_clearance):
    if not data.get('board_boundary'):
        raise GeometryUnavailable('Closed board boundary required for channel search')
    if any(not math.isfinite(x) or x<0 for x in (width,clearance,edge_clearance,hole_clearance)) or width<=0:
        raise ValueError('Invalid channel width/clearances')
    # GEOS circular buffers use inscribed chords. Inflate the radius so the
    # polygon approximation contains the required circular exclusion distance.
    factor=1/math.cos(math.pi/32)
    board=shape(data['board_boundary'])
    if not board.is_valid:raise GeometryUnavailable('Invalid board boundary')
    free=board.buffer(-(edge_clearance+width/2)*factor,quad_segs=8)
    obstacles=[shape(o['geometry']) for o in data['objects'] if o['layer']==layer and o['net']!=net]
    if obstacles:
        free=free.difference(unary_union(obstacles).buffer((clearance+width/2)*factor,quad_segs=8))
    for area in data.get('routing_keepouts',[]):
        if area['prohibit_tracks'] and layer in area['layers']:
            free=free.difference(shape(area['geometry']).buffer(width/2*factor,quad_segs=8))
    for hole in data.get('drilled_holes',[]):
        if not hole['plated'] and layer in hole['layers']:
            free=free.difference(shape(hole['geometry']).buffer((hole_clearance+width/2)*factor,quad_segs=8))
    return free


def find_channel(free,start,end,*,grid_mm=.5,max_expanded=20000):
    """A* explores the full board, with real segment checks and endpoint escapes.

    It proves a feasible path when one is found. Grid/search exhaustion says
    nothing about continuous feasibility or global optimality.
    """
    if not math.isfinite(grid_mm) or grid_mm<=0 or not isinstance(max_expanded,int) or max_expanded<1:
        raise ValueError('Invalid channel search budget')
    start=tuple(start);end=tuple(end);ready=prep(free)
    clear=lambda path:ready.covers(LineString(path)) if len(path)>1 else ready.covers(Point(path[0]))
    if not ready.covers(Point(start)) or not ready.covers(Point(end)):
        return dict(status='BLOCKED',reason='ENDPOINT_OUTSIDE_CONSERVATIVE_FREE_DOMAIN',expanded=0)
    if math.dist(start,end)<1e-10:raise ValueError('Distinct channel endpoints required')
    direct=[p for p in _connectors(start,end) if clear(p)]
    if direct:
        path=min(direct,key=_length)
        return dict(status='FOUND',path_mm=path,length_mm=_length(path),expanded=0,optimality='No continuous/global optimality claim')
    minx,miny,maxx,maxy=free.bounds
    def xy(node):return (minx+node[0]*grid_mm,miny+node[1]*grid_mm)
    def attachments(endpoint):
        gx=round((endpoint[0]-minx)/grid_mm);gy=round((endpoint[1]-miny)/grid_mm);result={}
        for x in range(gx-2,gx+3):
            for y in range(gy-2,gy+3):
                node=(x,y);paths=[p for p in _connectors(endpoint,xy(node)) if clear(p)]
                if paths:result[node]=min(paths,key=_length)
        return result
    starts=attachments(start);ends=attachments(end)
    if not starts or not ends:return dict(status='BLOCKED',reason='GRID_ENDPOINT_ATTACHMENTS_UNRESOLVED',expanded=0)
    dist={n:_length(p) for n,p in starts.items()};previous={};queue=[]
    for n,d in dist.items():heapq.heappush(queue,(d+math.dist(xy(n),end),d,n))
    closed=set();edge_cache={};expanded=0
    while queue:
        _,cost,node=heapq.heappop(queue)
        if node in closed or cost!=dist[node]:continue
        closed.add(node);expanded+=1
        if expanded>max_expanded:return dict(status='BLOCKED',reason='CHANNEL_SEARCH_BUDGET_EXHAUSTED',expanded=expanded)
        if node in ends:
            nodes=[node]
            while nodes[-1] in previous:nodes.append(previous[nodes[-1]])
            nodes.reverse();path=starts[nodes[0]]+[xy(n) for n in nodes[1:]]+list(reversed(ends[node]))[1:]
            if not clear(path):raise GeometryUnavailable('Channel reconstruction failed continuous segment validation')
            return dict(status='FOUND',path_mm=path,length_mm=_length(path),expanded=expanded,
                        optimality='Feasible bounded-grid witness; no continuous/global optimality claim')
        p=xy(node)
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
            neighbor=(node[0]+dx,node[1]+dy);q=xy(neighbor)
            if not minx<=q[0]<=maxx or not miny<=q[1]<=maxy:continue
            key=tuple(sorted((node,neighbor)))
            if key not in edge_cache:edge_cache[key]=clear([p,q])
            if not edge_cache[key]:continue
            value=cost+grid_mm*math.hypot(dx,dy)
            if value<dist.get(neighbor,float('inf')):
                dist[neighbor]=value;previous[neighbor]=node
                heapq.heappush(queue,(value+math.dist(q,end),value,neighbor))
    return dict(status='BLOCKED',reason='NO_PATH_ON_DECLARED_GRID',expanded=expanded,
                conclusion='No infeasibility or layout-quality verdict')
