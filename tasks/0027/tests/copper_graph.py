"""Physical copper connectivity and shortest planar paths through filled copper.

Paths are geometric metrics, not EM return-current predictions. Visibility paths
use exported 1 um copper polygons; complexity limits yield unavailable results.
"""
from __future__ import annotations
from collections import Counter,defaultdict
import heapq
import math
import numpy as np
import shapely
from shapely import prepare
from shapely.geometry import Point,LineString,shape
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree


class GeometryUnavailable(RuntimeError):
    pass


class _BoundaryPrefilter:
    def __init__(self,copper):
        polygons=list(copper.geoms) if hasattr(copper,'geoms') else [copper]
        rows=[]
        for polygon in polygons:
            if polygon.geom_type!='Polygon':continue
            for ring in (polygon.exterior,*polygon.interiors):
                points=np.asarray(ring.coords,dtype=float)
                rows.append(np.stack((points[:-1],points[1:]),axis=1))
        self.coordinates=np.concatenate(rows) if rows else np.empty((0,2,2))
        if len(self.coordinates)>2048:
            lengths=np.hypot(*(self.coordinates[:,1]-self.coordinates[:,0]).T)
            ids=np.unique(np.concatenate((np.linspace(0,len(lengths)-1,1536,dtype=int),np.argsort(lengths)[-512:])))
            self.coordinates=self.coordinates[ids]
        self.edges=shapely.linestrings(self.coordinates)

    def covers(self,copper,origin,targets,segments):
        out=np.zeros(len(segments),dtype=bool)
        if not len(self.coordinates):return shapely.covers(copper,segments)
        c=self.coordinates[:,0];d=self.coordinates[:,1];e=d-c
        a=np.asarray(origin,dtype=float)
        sa=e[:,0]*(a[1]-c[:,1])-e[:,1]*(a[0]-c[:,0])
        ca=c-a;da=d-a
        for offset in range(0,len(segments),128):
            points=targets[offset:offset+128];vectors=points-a
            sb=e[None,:,0]*(points[:,None,1]-c[None,:,1])-e[None,:,1]*(points[:,None,0]-c[None,:,0])
            sc=vectors[:,None,0]*ca[None,:,1]-vectors[:,None,1]*ca[None,:,0]
            sd=vectors[:,None,0]*da[None,:,1]-vectors[:,None,1]*da[None,:,0]
            hits=(((sa>0)&(sb<0))|((sa<0)&(sb>0))) & (((sc>0)&(sd<0))|((sc<0)&(sd>0)))
            has=np.any(hits,axis=1);reject=np.zeros(len(points),dtype=bool)
            local=segments[offset:offset+128]
            if np.any(has):
                selected=np.argmax(hits[has],axis=1)
                reject[has]=shapely.crosses(local[has],self.edges[selected])
            row=np.zeros(len(points),dtype=bool)
            row[~reject]=shapely.covers(copper,local[~reject])
            out[offset:offset+128]=row
        return out


class CopperGraph:
    def __init__(self,data):
        if data.get('schema')!='physical-copper-v1' or data.get('units')!='mm':
            raise ValueError('Unsupported copper geometry schema/units')
        self.data=data; self.objects=data['objects']; self.ports=data['ports']
        self.shapes=[shape(o['geometry']) for o in self.objects]
        if any(not g.is_valid or g.is_empty for g in self.shapes): raise ValueError('Invalid copper geometry')
        self.by_net=defaultdict(list); self.by_port=defaultdict(list)
        for i,obj in enumerate(self.objects):
            self.by_net[obj['net']].append(i)
        for port in self.ports:
            self.by_port[(port['reference'],port['pad'])].append(port)
        self.parent=list(range(len(self.objects))); self.unions={}; self.paths={}
        grouped=defaultdict(list); vertical=defaultdict(list)
        for i,obj in enumerate(self.objects):
            grouped[obj['net'],obj['layer']].append(i)
            if obj['kind']=='via': vertical[('via',obj['via_id'])].append(i)
            elif obj['kind']=='pad' and obj['net']:
                port=next(p for p in self.by_port[(obj['reference'],obj['pad'])] if p['id']==obj['port_id'])
                if port['plated']: vertical[('pad',obj['port_id'])].append(i)
        for ids in grouped.values():
            geometries=[self.shapes[i] for i in ids]; tree=STRtree(geometries)
            for local,g in enumerate(geometries):
                for other in tree.query(g,predicate='intersects'):
                    self.join(ids[local],ids[int(other)])
        for ids in vertical.values():
            for i in ids[1:]: self.join(ids[0],i)

    def find(self,i):
        while self.parent[i]!=i:
            self.parent[i]=self.parent[self.parent[i]]; i=self.parent[i]
        return i

    def join(self,a,b):
        self.parent[self.find(a)]=self.find(b)

    def net_geometry(self,net):
        ids=self.by_net.get(net,[])
        if not ids: raise ValueError(f'Unknown physical net {net}')
        objects=[self.objects[i] for i in ids]
        layers=sorted({o['layer'] for o in objects})
        points=[p for p in self.ports if p['net']==net]
        return dict(net=net,physical_port_ids=[p['id'] for p in points],
          connected_components=len({self.find(i) for i in ids}),
          track_length_mm=sum(o.get('length_mm',0) for o in objects if o['kind'] in {'track','arc'}),
          widths_mm=sorted({o['width_mm'] for o in objects if 'width_mm' in o}),
          via_ids=sorted({o['via_id'] for o in objects if o['kind']=='via'}),
          layers=layers,copper_area_mm2={layer:self.layer_geometry(net,layer).area for layer in layers},
          scope='Geometric topology/length only; no current rating, impedance or thermal claim')

    def layer_geometry(self,net,layer):
        key=(net,layer)
        if key not in self.unions:
            self.unions[key]=unary_union([self.shapes[i] for i in self.by_net[net] if self.objects[i]['layer']==layer])
        prepare(self.unions[key])
        return self.unions[key]

    def pin_ports(self,pin):
        ports=self.by_port.get(tuple(pin),[])
        if not ports: raise ValueError('Unknown physical pin '+'.'.join(pin))
        return ports

    def shortest_path(self,source,target,max_vertices=768):
        # max_vertices is a historical implementation budget, not an authored
        # acceptance limit. Lazy, vectorized exact search uses bounded memory
        # instead of rejecting otherwise valid copper on its vertex count.
        key=(tuple(source),tuple(target),max_vertices)
        if key in self.paths: return self.paths[key]
        starts=self.pin_ports(source); ends=self.pin_ports(target)
        nets={p['net'] for p in starts+ends}
        if len(nets)!=1 or not next(iter(nets)): raise ValueError('Copper path requires pins on the same named net')
        net=next(iter(nets))
        lower=min(math.dist(a['position_mm'],b['position_mm']) for a in starts for b in ends)
        def outcome(connected,length=None,path=()):
            return dict(connected=connected,net=net,source=source,target=target,
                planar_length_mm=length,path=list(path),
                **(dict(layer_transitions=sum(a['layer']!=b['layer'] for a,b in zip(path,path[1:]))) if connected else {}),
                scope='Shortest planar path in exported copper polygons; vertical barrel length excluded; not an EM return prediction')
        for a in starts:
            for b in ends:
                if math.dist(a['position_mm'],b['position_mm'])!=lower: continue
                for layer in sorted(set(a['layers']) & set(b['layers'])):
                    segment=LineString([a['position_mm'],b['position_mm']]) if lower else Point(a['position_mm'])
                    if self.layer_geometry(net,layer).covers(segment):
                        row=outcome(True,lower,[dict(layer=layer,xy_mm=p) for p in (a['position_mm'],b['position_mm'])])
                        self.paths[key]=row;return row
        # A physical component mismatch proves disconnection without a dense
        # geometric search. Do not infer connectivity from matching net names.
        port_roots=defaultdict(set)
        for i in self.by_net[net]:
            obj=self.objects[i]
            if obj['kind']=='pad':port_roots[obj['port_id']].add(self.find(i))
        source_roots=set().union(*(port_roots[p['id']] for p in starts))
        target_roots=set().union(*(port_roots[p['id']] for p in ends))
        if source_roots and target_roots and not source_roots.intersection(target_roots):
            row=outcome(False);self.paths[key]=row;return row
        # A validated mesh route supplies only an upper bound, never the
        # accepted distance. The following visibility search remains exact.
        upper=None
        try:
            from power_path_witness import WitnessGraph
            if not hasattr(self,'_visibility_witness'):
                self._visibility_witness=WitnessGraph(self.data)
            witness=self._visibility_witness.bounded_witness(source,target,1e12,max(64,len(self.data['layers'])*len(self.by_net[net])))
            if witness is not None:upper=witness['planar_length_mm']
        except GeometryUnavailable:
            pass
        # Cache the exact static visibility vertices for repeated rules on a net.
        cache=getattr(self,'_visibility_nodes',{})
        if net not in cache:
            base=[];lookup={};vertical=defaultdict(list)
            def add(layer,point):
                tag=(layer,*map(float,point))
                if tag not in lookup:lookup[tag]=len(base);base.append(tag)
                return lookup[tag]
            for layer in self.data['layers']:
                geometry=self.layer_geometry(net,layer)
                polygons=[orient(p,sign=1.0) for p in (list(geometry.geoms) if hasattr(geometry,'geoms') else [geometry]) if p.geom_type=='Polygon']
                rings=[ring for p in polygons for ring in (p.exterior,*p.interiors)]
                occurrences=Counter(tuple(point) for ring in rings for point in list(ring.coords)[:-1])
                for ring in rings:
                    coords=list(ring.coords)[:-1]
                    for i,p in enumerate(coords):
                        a,b=coords[i-1],coords[(i+1)%len(coords)]
                        cross=(p[0]-a[0])*(b[1]-p[1])-(p[1]-a[1])*(b[0]-p[0])
                        if cross < -1e-12 or occurrences[tuple(p)]>1:add(layer,p)
            for obj in (self.objects[i] for i in self.by_net[net]):
                if obj['kind']=='via':vertical['v/'+obj['via_id']].append(add(obj['layer'],obj['position_mm']))
            for p in (p for p in self.ports if p['net']==net and p['plated']):
                for layer in p['layers']:vertical['p/'+p['id']].append(add(layer,p['position_mm']))
            cache[net]=(base,lookup,vertical);self._visibility_nodes=cache
        base,lookup,vertical=cache[net];nodes=list(base);index=dict(lookup)
        def node(layer,point):
            tag=(layer,*map(float,point))
            if tag not in index:index[tag]=len(nodes);nodes.append(tag)
            return index[tag]
        start_ids=[];end_ids=[]
        for ports,ids in ((starts,start_ids),(ends,end_ids)):
            for p in ports:
                for layer in p['layers']:
                    if not self.layer_geometry(net,layer).covers(Point(p['position_mm'])):
                        raise GeometryUnavailable('Pin centre is outside exported pad copper; contact model required')
                    ids.append(node(layer,p['position_mm']))
        points=np.asarray([n[1:] for n in nodes],dtype=float)
        h=np.min(np.hypot(points[:,None,0]-points[end_ids,0],points[:,None,1]-points[end_ids,1]),axis=1)
        from_start=np.min(np.hypot(points[:,None,0]-points[start_ids,0],points[:,None,1]-points[start_ids,1]),axis=1)
        by_layer={layer:np.asarray([i for i,n in enumerate(nodes) if n[0]==layer],dtype=int) for layer in self.data['layers']}
        vertical_edges=defaultdict(set)
        for ids in vertical.values():
            for i in ids:vertical_edges[i].update(j for j in ids if j!=i)
        targets=set(end_ids)
        def search(bound):
            eligible_nodes=from_start+h<=bound+1e-9
            layers={layer:ids[eligible_nodes[ids]] for layer,ids in by_layer.items()}
            dist=np.full(len(nodes),np.inf);dist[start_ids]=0.;prev={};closed=np.zeros(len(nodes),dtype=bool)
            queue=[(float(h[i]),0.,i) for i in set(start_ids)];heapq.heapify(queue)
            while queue:
                _,d,i=heapq.heappop(queue)
                if closed[i] or d!=dist[i]:continue
                if i in targets:
                    chain=[i]
                    while chain[-1] in prev:chain.append(prev[chain[-1]])
                    chain.reverse()
                    return outcome(True,float(d),[dict(layer=nodes[j][0],xy_mm=list(nodes[j][1:])) for j in chain])
                closed[i]=True
                neighbours=[(j,0.) for j in sorted(vertical_edges[i]) if not closed[j] and eligible_nodes[j]]
                layer=nodes[i][0];ids=layers[layer];delta=points[ids]-points[i]
                lengths=np.hypot(delta[:,0],delta[:,1])
                keep=(~closed[ids]) & (d+lengths<dist[ids]) & (d+lengths+h[ids]<=bound+1e-9)
                ids=ids[keep];lengths=lengths[keep]
                # Bounded batches avoid allocating a dense V*V visibility graph.
                for offset in range(0,len(ids),2048):
                    js=ids[offset:offset+2048];ls=lengths[offset:offset+2048]
                    segments=shapely.linestrings(np.stack((np.broadcast_to(points[i],points[js].shape),points[js]),axis=1))
                    copper=self.layer_geometry(net,layer)
                    filters=getattr(self,"_boundary_prefilters",{})
                    if (net,layer) not in filters:filters[net,layer]=_BoundaryPrefilter(copper);self._boundary_prefilters=filters
                    visible=(ls==0)|filters[net,layer].covers(copper,points[i],points[js],segments)
                    neighbours.extend((int(j),float(w)) for j,w in zip(js[visible],ls[visible]))
                for j,w in neighbours:
                    alt=d+w
                    if alt<dist[j]:dist[j]=alt;prev[j]=i;heapq.heappush(queue,(alt+float(h[j]),alt,j))
            return None
        # A found route with length <= U is globally shortest: every shorter
        # route and each of its bends must be inside d(start,p)+d(p,end)<=U.
        # An empty bounded search is never interpreted as disconnection.
        bounds=[1.05*lower+.25,1.2*lower+1.,1.8*lower+4.]
        if upper is not None:bounds=[b for b in bounds if b<upper]+[upper+1e-8]
        bounds.append(math.inf)
        for bound in bounds:
            row=search(bound)
            if row is not None:break
        if row is None:row=outcome(False)
        self.paths[key]=row
        return row

    def exposure(self,victim,aggressor):
        if victim==aggressor: raise ValueError('Victim and aggressor must differ')
        left=self.by_net.get(victim,[]); right=self.by_net.get(aggressor,[])
        if not left or not right: raise ValueError('Unknown sensitive/aggressor net')
        distances=[]; overlaps=[]; parallels=[]
        for i in left:
            a=self.objects[i]
            for j in right:
                b=self.objects[j]; gap=self.shapes[i].distance(self.shapes[j])
                row=dict(victim_object=a['id'],aggressor_object=b['id'],victim_layer=a['layer'],aggressor_layer=b['layer'],gap_mm=gap)
                if a['layer']==b['layer']: distances.append(row)
                elif self.shapes[i].intersects(self.shapes[j]): overlaps.append(dict(row,projected_area_mm2=self.shapes[i].intersection(self.shapes[j]).area))
                if a['kind']=='track' and b['kind']=='track':
                    va=[x-y for x,y in zip(a['end_mm'],a['start_mm'])]; vb=[x-y for x,y in zip(b['end_mm'],b['start_mm'])]
                    la=math.hypot(*va); lb=math.hypot(*vb)
                    if not la or not lb: continue
                    dot=abs(sum(x*y for x,y in zip(va,vb)))/(la*lb)
                    angle=math.degrees(math.acos(min(1,dot)))
                    unit=[x/la for x in va]
                    projection=[sum((x-y)*u for x,y,u in zip(p,a['start_mm'],unit)) for p in (b['start_mm'],b['end_mm'])]
                    overlap=max(0,min(la,max(projection))-max(0,min(projection)))
                    if overlap>0: parallels.append(dict(row,angle_deg=angle,projected_overlap_mm=overlap))
        return dict(victim=victim,aggressor=aggressor,nearest_same_layer=min(distances,key=lambda r:r['gap_mm']) if distances else None,
                    cross_layer_overlaps=overlaps,track_projection_pairs=parallels,
                    scope='Geometric exposure; no quantitative crosstalk guarantee; no angle/gap threshold silently inferred')
