"""Physical copper route witnesses under simultaneous length/via budgets.

Only actual exported copper and plated transitions can support a returned path.
Failure to find a mesh witness is inconclusive; callers retain their exact fallback.
"""
from collections import defaultdict
import math,heapq
import shapely
from shapely.geometry import Point,LineString
from shapely.strtree import STRtree
from copper_graph import CopperGraph,GeometryUnavailable

class WitnessGraph(CopperGraph):
    def bounded_witness(self, source_pin, target_pin, max_length_mm, max_transitions):
        if not math.isfinite(max_length_mm) or max_length_mm<=0 or type(max_transitions) is not int or max_transitions<0:
            raise ValueError('Finite positive length and nonnegative integer transition budgets required')
        starts=self.pin_ports(source_pin);ends=self.pin_ports(target_pin)
        nets={p['net'] for p in starts+ends}
        if len(nets)!=1 or not next(iter(nets)):raise ValueError('Nominated endpoints must share one physical net')
        net=next(iter(nets))
        # A triangulation supplies a feasible route only. Every returned route
        # edge is checked against exported copper before it can bound the exact
        # visibility search; no mesh distance is used as the accepted metric.
        if not hasattr(shapely,'constrained_delaunay_triangles'):return None
        cache=getattr(self,'_upper_meshes',{})
        if net not in cache:
            nodes=[];index={};adj=defaultdict(dict);trees={};triangles={};triangle_ids={}
            def node(layer,point):
                tag=(layer,*map(float,point))
                if tag not in index:index[tag]=len(nodes);nodes.append(tag)
                return index[tag]
            def link(i,j):
                if i==j:return
                w=math.dist(nodes[i][1:],nodes[j][1:])
                if nodes[i][0]!=nodes[j][0]:w=0.
                adj[i][j]=w;adj[j][i]=w
            for layer in self.data['layers']:
                copper=self.layer_geometry(net,layer);shapely.prepare(copper)
                try:parts=list(shapely.constrained_delaunay_triangles(copper).geoms)
                except Exception:return None
                triangles[layer]=parts;trees[layer]=STRtree(parts);triangle_ids[layer]=[]
                for tri in parts:
                    corners=list(tri.exterior.coords)[:-1]
                    mids=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(corners,corners[1:]+corners[:1])]
                    centre=tuple(tri.centroid.coords[0])
                    ids=[node(layer,point) for point in corners+mids+[centre]]
                    triangle_ids[layer].append(ids)
                    for at,x in enumerate(ids):
                        for y in ids[:at]:link(x,y)
            def contact(layer,point):
                if not self.layer_geometry(net,layer).covers(Point(point)):raise GeometryUnavailable('Physical port centre outside copper')
                i=node(layer,point)
                for k in trees[layer].query(Point(point),predicate='intersects'):
                    for j in triangle_ids[layer][int(k)]:link(i,j)
                return i
            for port in (p for p in self.ports if p['net']==net):
                ids=[contact(layer,port['position_mm']) for layer in port['layers']]
                if port['plated']:
                    for i in ids[1:]:link(ids[0],i)
            vias=defaultdict(list)
            for obj in (self.objects[i] for i in self.by_net[net]):
                if obj['kind']=='via':vias[obj['via_id']].append(contact(obj['layer'],obj['position_mm']))
            for ids in vias.values():
                for i in ids[1:]:link(ids[0],i)
            cache[net]=(nodes,index,adj);self._upper_meshes=cache
        nodes,index,adj=cache[net]
        source=[index[(layer,*map(float,p['position_mm']))] for p in starts for layer in p['layers']]
        target={index[(layer,*map(float,p['position_mm']))] for p in ends for layer in p['layers']}
        def h(i):return min(math.dist(nodes[i][1:],nodes[j][1:]) for j in target)
        distance={(i,0):0. for i in source};previous={}
        queue=[(h(i),0.,i,0) for i in source];heapq.heapify(queue)
        while queue:
            _,cost,i,changes=heapq.heappop(queue);state=(i,changes)
            if cost!=distance[state]:continue
            if i in target:
                states=[state]
                while states[-1] in previous:states.append(previous[states[-1]])
                ids=[s[0] for s in reversed(states)]
                # Straighten only within the same copper layer, and retain
                # every physical barrel transition in the witness.
                clean=[ids[0]];at=0
                while at<len(ids)-1:
                    stop=at
                    while stop+1<len(ids) and nodes[ids[stop+1]][0]==nodes[ids[at]][0]:stop+=1
                    if stop==at:at+=1;clean.append(ids[at]);continue
                    chosen=at+1
                    for j in range(stop,at,-1):
                        if self.layer_geometry(net,nodes[ids[at]][0]).covers(LineString([nodes[ids[at]][1:],nodes[ids[j]][1:]])):
                            chosen=j;break
                    at=chosen;clean.append(ids[at])
                length=0.;transitions=0
                for x,y in zip(clean,clean[1:]):
                    if nodes[x][0]!=nodes[y][0]:
                        if math.dist(nodes[x][1:],nodes[y][1:])>1e-9:raise ValueError('Nonlocal barrel transition')
                        transitions+=1;continue
                    edge=LineString([nodes[x][1:],nodes[y][1:]])
                    if not self.layer_geometry(net,nodes[x][0]).covers(edge):return None
                    length+=edge.length
                if length>max_length_mm+1e-9 or transitions>max_transitions:return None
                return dict(connected=True,net=net,source=source_pin,target=target_pin,
                    planar_length_mm=length,layer_transitions=transitions,
                    path=[dict(layer=nodes[i][0],xy_mm=list(nodes[i][1:])) for i in clean],
                    method='feasible_copper_path_v1',scope='A witnessed copper path within both declared length and layer-transition budgets; no global-optimality claim')
            for j,w in adj[i].items():
                count=changes+(nodes[i][0]!=nodes[j][0]);alt=cost+w
                if count>max_transitions or alt+h(j)>4*max_length_mm:continue
                if any(distance.get((j,k),math.inf)<=alt for k in range(count+1)):continue
                nxt=(j,count);distance[nxt]=alt;previous[nxt]=state;heapq.heappush(queue,(alt+h(j),alt,j,count))
        return None


def power_branch_metrics(graph, objects, policy, bounds):
    if policy.get('path_metric')!='feasible-copper-path-v1':raise ValueError('Explicit witnessed-path policy required')
    from path_budget_geometry import path_budget_metrics,finite_number
    factor=finite_number(policy['endpoint_distance_factor'],'endpoint distance factor',True)
    allowance=finite_number(policy['escape_allowance_mm'],'escape allowance',True)
    cap=bounds['max_path_layer_transitions']['max']
    if type(cap) not in (int,float) or not math.isfinite(cap) or cap<0 or int(cap)!=cap:raise ValueError('Integer transition bound required')
    legs=objects['feed_legs']+objects['return_legs'];width=policy.get('minimum_routed_track_width_mm')
    retained=graph.objects
    if width is not None:
        width=finite_number(width,'minimum routed track width',True)
        tolerance=finite_number(policy['width_tolerance_mm'],'width tolerance',True)
        retained=[o for o in graph.objects if o['kind'] not in {'track','arc'} or o['width_mm']>=width-tolerance]
    solver=WitnessGraph(dict(graph.data,objects=retained));routes=[]
    for leg in legs:
        a,b=solver.pin_ports(leg['source']),solver.pin_ports(leg['target'])
        lower=min(math.dist(p['position_mm'],q['position_mm']) for p in a for q in b)
        row=solver.bounded_witness(leg['source'],leg['target'],factor*lower+allowance,int(cap))
        if row is None:return None
        routes.append(row)
    def branch(rows):
        return dict(legs=rows,connected=True,planar_length_mm=sum(r['planar_length_mm'] for r in rows),
            layer_transitions=sum(r['layer_transitions'] for r in rows),scope='Sum of witnessed physical copper legs')
    metrics=dict(feed=branch(routes[:len(objects['feed_legs'])]),returning=branch(routes[len(objects['feed_legs']):]),
        connected=True,net_geometry=[graph.net_geometry(net) for net in sorted({r['net'] for r in routes})],
        parallel_contact_groups=objects.get('parallel_contact_groups',[]),
        scope='Physical supply and return paths satisfying simultaneous length, transition and routed-width budgets')
    metrics.update(path_budget_metrics(graph,legs,policy,routes=routes))
    return metrics
