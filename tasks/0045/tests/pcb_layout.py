"""Native deterministic layout checks; KiCad DRC certifies every routing rejection.

Geometry measurements use millimetres. Independent silk projections are not required.
Neither screen pixels, the oracle board nor submission-side rules are consulted.
"""
from collections import Counter
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
from spice import command

import pcbnew as k
from shapely import affinity
from shapely import set_precision
from shapely.geometry import LineString, Point, Polygon, shape
from shapely.ops import unary_union


from pcb_route_geometry import EPS, normalize, octilinear, length, replacements, canonical_paths, xy, pt


def polygons(poly):
    def ring(chain):
        return [xy(chain.CPoint(i)) for i in range(chain.PointCount())]
    result = []
    for i in range(poly.OutlineCount()):
        outer = ring(poly.Outline(i))
        if len(outer) >= 3:
            result.append(Polygon(outer, [ring(poly.Hole(i,j)) for j in range(poly.HoleCount(i))]))
    return unary_union(result).buffer(0)




def pad_shape(pad, layer):
    poly = k.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(poly, layer, 0, 1000, k.ERROR_OUTSIDE)
    return polygons(poly)


def board_shape(board):
    poly = k.SHAPE_POLY_SET()
    if not board.GetBoardPolygonOutlines(poly):
        raise ValueError('Cannot form board boundary')
    return polygons(poly)




def angle_error(value, target, period=360):
    return abs((value-target+period/2)%period-period/2)




def placement_checks(board, policy, fixed):
    p = policy['placement']; issues=[]; measurements=[]
    fp = {f.GetReference():f for f in board.GetFootprints()}
    for reference,footprint in sorted(fp.items()):
        if reference in fixed:continue
        error=angle_error(footprint.GetOrientationDegrees(),0,p['angle_step_deg'])
        if error>p['angle_tolerance_deg']:
            issues.append(dict(rule='component_orientation',reference=reference,orientation_deg=footprint.GetOrientationDegrees(),error_deg=error))
    for group in p['groups']:
        poses=[fp[r] for r in group['references']]; index=0 if group['axis']=='x' else 1
        across=[xy(f.GetPosition())[index] for f in poses]
        along=sorted(xy(f.GetPosition())[1-index] for f in poses)
        gaps=[b-a for a,b in zip(along,along[1:])]
        angles=[angle_error(f.GetOrientationDegrees(),group['orientation_deg'],180 if group['symmetric_180'] else 360) for f in poses]
        row=dict(group=group['id'],axis_spread_mm=max(across)-min(across),gaps_mm=gaps,orientation_errors_deg=angles)
        measurements.append(row)
        if (row['axis_spread_mm'] > p['axis_spread_mm']+EPS or min(gaps)<=EPS
                or max(angles)>p['angle_tolerance_deg']
                or (group['equal_spacing'] and max(gaps)-min(gaps)>p['gap_spread_mm']+EPS)):
            issues.append(dict(rule='group_alignment',**row))
    return dict(status='FAIL' if issues else 'PASS',violations=issues,measurements=measurements)


class Probe:
    def __init__(self, board, edges, candidate, pcb, work):
        self.board=board; self.edges=edges; self.candidate=Path(candidate); self.pcb=pcb
        self.work=Path(work); self.count=0; self.witnesses=[]; self.failed_probes=set()
        self.boundary=board_shape(board)
        self.pads=[p for f in board.GetFootprints() for p in f.Pads()]
        self.obstacles={}

    def clear_path(self,path,exemplar,old,check_corridor=True):
        route=self.pcb['layout_quality']['routing']; line=LineString(path)
        if check_corridor and not line.difference(LineString(old).buffer(route['corridor_margin_mm']+EPS)).is_empty:
            return False
        copper=line.buffer(exemplar['width']/2,quad_segs=8)
        if not self.boundary.buffer(-self.pcb['rules']['edge_clearance_mm']).covers(copper):
            return False
        key=(exemplar['net'],exemplar['layer'])
        if key not in self.obstacles:
            objects=[LineString([e['a'],e['b']]).buffer(e['width']/2,quad_segs=8)
                     for e in self.edges if e['net']!=key[0] and e['layer']==key[1]]
            objects += [pad_shape(p,key[1]) for p in self.pads if p.IsOnLayer(key[1]) and p.GetNetname()!=key[0]]
            for t in self.board.GetTracks():
                if isinstance(t,k.PCB_VIA) and t.GetNetname()!=key[0] and t.IsOnLayer(key[1]):
                    objects.append(Point(xy(t.GetPosition())).buffer(t.GetWidth(key[1])/2e6,quad_segs=8))
            self.obstacles[key]=unary_union(objects)
        return copper.distance(self.obstacles[key])+EPS >= self.pcb['rules']['clearance_mm']

    def test(self, removed=(), path=(), exemplar=None, remove_vias=(), rule='', original=()):
        # Deduplicate identical failed candidate boards. No successful witness
        # or acceptance requirement is omitted to satisfy an implementation cap.
        signature=json.dumps([sorted(removed),path,sorted(remove_vias)],sort_keys=True)
        if signature in self.failed_probes:return None
        self.count+=1
        folder=self.work/'layout-probes'/f'{self.count:04d}'; folder.mkdir(parents=True,exist_ok=True)
        target=folder/'candidate.kicad_pcb'
        req=dict(candidate=str(self.candidate),output=str(target),
                 edges=[e for i,e in enumerate(self.edges) if i not in set(removed)],
                 path=path,exemplar=exemplar,remove_vias=list(remove_vias))
        request=folder/'request.json'; request.write_text(json.dumps(req))
        proc=command([sys.executable,str(Path(__file__).with_name('pcb_route_geometry.py')),'--probe',str(request)],folder,45)
        if proc.returncode:
            raise RuntimeError('Layout probe failed: '+proc.stderr[-1000:])
        for suffix in ('.kicad_pro','.kicad_dru'):
            shutil.copyfile(self.candidate.with_suffix(suffix),target.with_suffix(suffix))
        drc=folder/'drc.txt'; drc.unlink(missing_ok=True)
        proc=command(['kicad-cli','pcb','drc','--format','report','--all-track-errors',
            '--severity-all','--exit-code-violations','--output',str(drc),str(target)],folder,45)
        if proc.returncode not in (0,5) or not drc.is_file():
            raise RuntimeError('Layout witness DRC failed to execute')
        from pcb_native import parse_drc
        if any(v['blocking'] for v in parse_drc(drc.read_text())):
            self.failed_probes.add(signature)
            return None
        # A shorter route is a valid comparison only if it retains the
        # task's mandatory electrical-layout constraints after copper refill.
        from copper_export import export_filled_copper_geometry
        import engineering_rules
        export_filled_copper_geometry(k.LoadBoard(str(target)),target,folder/'copper.json')
        class Evidence:
            def path(self,relative):
                assert relative=='native/copper.json'
                return folder/'copper.json'
            def write(self,relative,value):
                q=folder/relative;q.parent.mkdir(parents=True,exist_ok=True)
                q.write_text(json.dumps(value,indent=2));return str(q)
        class Context:
            evidence=Evidence()
            def __init__(self):self.cache={}
            def once(self,key,fn):
                if key not in self.cache:self.cache[key]=fn()
                return self.cache[key]
        context=Context();checks={}
        methods={'pin_path','local_copper_loop','sensitive_exposure','return_reference','power_branch','board_organization'}
        for requirement in self.pcb['engineering']['rules']:
            if requirement['severity']!='hard' or requirement['method']not in methods:continue
            result=engineering_rules.HANDLERS[requirement['method']](requirement,context)
            checks[requirement['id']]={'status':result['status'],'violations':result.get('violations',[])}
        (folder/'required-layout-checks.json').write_text(json.dumps(checks,indent=2))
        if any(row['status']!='PASS'for row in checks.values()):
            return None
        if rule in {'unnecessary_bends','removable_staircase','avoidable_detour','redundant_signal_via','dangling_signal_stub'}:
            from layout_witness_constraints import validate_replacement
            if not validate_replacement(self.board,target,self.pcb,folder,exemplar['net'] if exemplar else None):return None
            # The constraint check refills copper zones. Certify the final filled
            # witness, since moving a different net can change plane clearances.
            drc.unlink(missing_ok=True)
            proc=command(['kicad-cli','pcb','drc','--format','report','--all-track-errors',
                '--severity-all','--exit-code-violations','--output',str(drc),str(target)],folder,45)
            if proc.returncode not in (0,5) or not drc.is_file():
                raise RuntimeError('Refilled layout witness DRC failed to execute')
            if any(v['blocking'] for v in parse_drc(drc.read_text())):
                return None
        name=f'layout-witness-{len(self.witnesses)+1}'
        shutil.copyfile(target,self.work/(name+'.kicad_pcb'))
        shutil.copyfile(drc,self.work/(name+'-drc.txt'))
        record=dict(rule=rule,net=exemplar['net'] if exemplar else None,
                    original_path_mm=original,replacement_path_mm=path,removed_vias=list(remove_vias),
                    replacement_drc='PASS',witness_file=name+'.kicad_pcb')
        self.witnesses.append(record)
        return record


def covered_edges(edges):
    """Edges whose copper (width/2 stadium) is covered by other same-net tracks."""
    copper=[LineString([e['a'],e['b']]).buffer(e['width']/2,quad_segs=16) for e in edges]
    groups={}
    for i,e in enumerate(edges):
        groups.setdefault((e['net'],e['layer']),[]).append(i)
    found=[]
    for ids in groups.values():
        for i in ids:
            others=[copper[j] for j in ids if j!=i and copper[j].intersects(copper[i])]
            if not others: continue
            # 1e-4 mm absorbs polygonal cap approximation; uncovered copper of a
            # genuine connection is orders of magnitude larger.
            if copper[i].difference(unary_union(others).buffer(1e-4,quad_segs=16)).area<=1e-6:
                found.append(i)
    return sorted(found,key=lambda i:(edges[i]['width'],-length(edges[i]['a'],edges[i]['b'])))


def reference_checks(board, policy):
    labels=policy['references'];issues=[]
    for footprint in board.GetFootprints():
        text=footprint.Reference();reasons=[]
        expected=k.B_SilkS if footprint.IsFlipped() else k.F_SilkS
        if not text.IsVisible() or text.GetLayer()!=expected:
            reasons.append('Reference must be visible on component-side silkscreen')
        if text.IsMirrored()!=footprint.IsFlipped():
            reasons.append('Reference mirroring must match the mounting side')
        if text.GetText()!=footprint.GetReference():
            reasons.append('Reference text must match the component reference')
        if angle_error(text.GetTextAngle().AsDegrees(),0,90)>labels['angle_tolerance_deg']:
            reasons.append('Reference must use a horizontal or vertical baseline')
        envelope=unary_union([pad_shape(p,p.GetLayer()) for p in footprint.Pads()]).convex_hull
        if envelope.is_empty:raise ValueError('Missing footprint pad envelope')
        distance=Point(xy(text.GetPosition())).distance(envelope)
        if distance>labels['max_distance_mm']+EPS:
            reasons.append('Reference exceeds the published footprint distance')
        if reasons:issues.append(dict(rule='reference_readability',reference=footprint.GetReference(),reasons=reasons,distance_mm=distance))
    return dict(status='FAIL' if issues else 'PASS',violations=issues)


def routing_checks(board,pcb,candidate,work):
    policy=pcb['layout_quality']['routing']
    edges,chains,pads,vias,arcs=normalize(board)
    flat=[e for c in chains for e in c]; geometry=[]; redundant=[]
    protected=set(policy['plane_nets'])|set(policy['protected_nets'])
    for track in board.GetTracks():
        if isinstance(track, (k.PCB_VIA, k.PCB_ARC)):
            continue
        a, b = xy(track.GetStart()), xy(track.GetEnd())
        if length(a, b) > EPS and not octilinear(a, b, policy['angle_tolerance_deg']):
            geometry.append(dict(rule='non_octilinear_track', net=track.GetNetname(),
                layer=board.GetLayerName(track.GetLayer()), object_id=track.m_Uuid.AsString(),
                start_mm=a, end_mm=b, angle_tolerance_deg=policy['angle_tolerance_deg']))
    for zone in board.Zones():
        if not zone.GetIsRuleArea() and zone.GetNetname() not in policy['plane_nets']:
            geometry.append(dict(rule='signal_zone_not_allowed',net=zone.GetNetname()))
    probe=Probe(board,edges,candidate,pcb,work)
    via_groups={}
    for v in vias:
        key=(v.GetNetname(),xy(v.GetPosition()),v.GetWidth(k.F_Cu),v.GetDrillValue(),v.TopLayer(),v.BottomLayer())
        via_groups.setdefault(key,[]).append(v.m_Uuid.AsString())
    duplicates=[uid for group in via_groups.values() for uid in sorted(group)[1:]]
    if duplicates:
        witness=probe.test(remove_vias=duplicates,rule='duplicate_vias')
        if witness:redundant.append(witness)
    # Length alone misses monotone staircases: they can have the same octile
    # length as a clean route while containing many unnecessary bends. Examine
    # entire chains and every contiguous subchain, largest first. The finite
    # canonical endpoint postures lie inside the original window's XY bounds.
    bend_found=False
    for chain in sorted(chains,key=lambda c:-len(c)):
        for count in range(len(chain),2,-1):
            for start in range(len(chain)-count+1):
                window=chain[start:start+count]
                points=[window[0]['a']]+[e['b'] for e in window]
                old=sum(length(a,b) for a,b in zip(points,points[1:]))
                for path in canonical_paths(points[0],points[-1]):
                    reduction=len(points)-len(path)
                    new=sum(length(a,b) for a,b in zip(path,path[1:]))
                    if (len(path)-1>policy['bend_replacement_max_segments'] or
                        reduction<policy['bend_min_reduction'] or new>old+EPS):continue
                    if not probe.clear_path(path,window[0],points,check_corridor=False):continue
                    witness=probe.test({i for e in window for i in e['ids']},path,window[0],
                        rule='unnecessary_bends',original=points)
                    if witness:
                        witness.update(original_length_mm=old,replacement_length_mm=new,
                            original_bends=len(points)-2,replacement_bends=len(path)-2)
                        redundant.append(witness);bend_found=True;break
                if bend_found:break
            if bend_found:break
        if bend_found:break
    # A branch-to-terminal chain is never shortened across a branch. Fixed
    # endpoints and DRC preserve incidental copper contacts as well.
    found_stair=False; found_detour=False
    for chain in chains:
        for start in range(len(chain)):
            for count in range(2,min(policy['window_max_segments'],len(chain)-start)+1):
                window=chain[start:start+count]
                points=[window[0]['a']]+[e['b'] for e in window]
                if max(max(p[i] for p in points)-min(p[i] for p in points) for i in (0,1))>policy['window_max_span_mm']+EPS:
                    continue
                old=sum(length(a,b) for a,b in zip(points,points[1:]))
                staircase=(not found_stair and count==policy['staircase_segments'] and
                    all(length(e['a'],e['b'])<policy['short_segment_width_factor']*e['width']-EPS for e in window))
                removed={i for e in window for i in e['ids']}
                for path in replacements(points,policy['replacement_max_segments']):
                    new=sum(length(a,b) for a,b in zip(path,path[1:]))
                    detour=(chain[0]['net'] not in protected and not found_detour and len(path)<=len(points) and old-new+EPS>=
                        max(policy['detour_min_saving_mm'],old*policy['detour_min_saving_ratio']))
                    stair=staircase and len(path)<len(points)
                    if not(stair or detour) or not probe.clear_path(path,window[0],points):
                        continue
                    witness=probe.test(removed,path,window[0],rule='removable_staircase' if stair else 'avoidable_detour',original=points)
                    if witness:
                        witness.update(original_length_mm=old,replacement_length_mm=new)
                        if stair: geometry.append(witness); found_stair=True
                        if detour: redundant.append(witness); found_detour=True
                        break
                if found_stair and found_detour: break
            if found_stair and found_detour: break
        if found_stair and found_detour: break
    # Candidate vias must lack tracks on two layers. All-plane and sensitive
    # nets are intentionally excluded; shielding/thermal vias are not waste.
    if not redundant:
        for via in sorted(vias,key=lambda v:(v.GetNetname(),xy(v.GetPosition()))):
            if via.GetNetname() in protected: continue
            pos=xy(via.GetPosition())
            layers={e['layer'] for e in edges if e['net']==via.GetNetname() and
                LineString([e['a'],e['b']]).distance(Point(pos)) <= via.GetWidth(e['layer'])/2e6+e['width']/2+EPS}
            if len(layers)>=2: continue
            witness=probe.test(remove_vias=[via.m_Uuid.AsString()],rule='redundant_signal_via')
            if witness:
                witness.update(net=via.GetNetname(),position_mm=pos); redundant.append(witness); break
    # A dangling chain is tested by removing its free-ended copper. Native DRC
    # dangling warnings are not blocking (pcb_native.LAYOUT_JUDGED_DRC), so this
    # is the single judge for ordinary signal nets. A free end is a track end
    # touching no other same-net track, via or same-net pad copper. The tail
    # from a free end back to the first same-net pad contact (pad centre
    # projected onto the chain) is removed; incidental connectivity and every
    # manufacturing rule are then proved by native DRC on the witness board.
    if not redundant:
        for chain in chains:
            if chain[0]['net'] in protected: continue
            points=[chain[0]['a']]+[e['b'] for e in chain]
            net=chain[0]['net']; layer=chain[0]['layer']
            line=LineString(points)
            same=[p for p in pads if p.GetNetname()==net and p.IsOnLayer(layer)]
            free=[]
            for endpoint in (points[0],points[-1]):
                touches=sum(LineString([e['a'],e['b']]).distance(Point(endpoint))<EPS for e in edges if e['net']==net and e['layer']==layer)
                on_via=any(v.GetNetname()==net and length(endpoint,xy(v.GetPosition()))<=v.GetWidth(layer)/2e6+EPS for v in vias)
                in_pad=any(pad_shape(p,layer).buffer(EPS).covers(Point(endpoint)) for p in same)
                free.append(touches==1 and not on_via and not in_pad)
            if not any(free): continue
            stops=[]
            for p in same:
                shape_=pad_shape(p,layer)
                if line.distance(shape_)>chain[0]['width']/2+EPS: continue
                t=line.project(Point(xy(p.GetPosition())))
                if shape_.buffer(EPS).covers(line.interpolate(t)): stops.append(t)
            if len(points)>1 and line.distance(unary_union([pad_shape(p,layer) for p in same]) if same else Point(1e9,1e9))<=chain[0]['width']/2+EPS and not stops:
                continue  # Pad contact without a provable trim point: not judged.
            lo=min(stops) if stops and free[0] else (line.length if free[0] else 0.0)
            hi=max(stops) if stops and free[1] else (0.0 if free[1] else line.length)
            if not stops: lo,hi=0.0,0.0
            keep=[]
            if hi-lo>EPS:
                cut=[lo]+[line.project(Point(q)) for q in points if lo+EPS<line.project(Point(q))<hi-EPS]+[hi]
                keep=[tuple(round(c,6) for c in line.interpolate(d).coords[0]) for d in sorted(cut)]
            witness=probe.test({i for e in chain for i in e['ids']},path=keep,exemplar=chain[0],rule='dangling_signal_stub',original=points)
            if witness:
                witness.update(retained_path_mm=keep); redundant.append(witness); break
    stats=dict(normalized_segments=len(flat),bends=sum(max(0,len(c)-1) for c in chains),vias=len(vias),
        track_length_mm=round(sum(length(e['a'],e['b']) for e in edges),4),drc_probes=probe.count)
    return {'routing_geometry':dict(status='FAIL' if geometry else 'PASS',violations=geometry),
            'routing_redundancy':dict(status='FAIL' if redundant else 'PASS',violations=redundant)},stats




def physical_copper_equivalence(original,witness,work):
    from copper_export import export_filled_copper_geometry
    def signature(board,path):
        data=export_filled_copper_geometry(board,board.GetFileName(),path)
        groups={}
        for obj in data['objects']:
            groups.setdefault((obj['net'],obj['layer']),[]).append(shape(obj['geometry']))
        # KiCad stores coordinates in integer nanometres. Polygon overlay uses
        # floating intersections, so snap to that native grid before union;
        # an arbitrary area epsilon could hide a genuinely missing copper neck.
        return {key:unary_union([set_precision(value,1e-6) for value in values]) for key,values in groups.items()}, {o['via_id'] for o in data['objects'] if o['kind']=='via'}
    left,lv=signature(original,Path(work)/'equivalence-original.json')
    right,rv=signature(witness,Path(work)/'equivalence-witness.json')
    return left.keys()==right.keys() and lv==rv and all(left[key].equals(right[key]) for key in left)


def inspect(request):
    board=k.LoadBoard(request['candidate'])
    if not board:
        raise ValueError('Cannot load candidate for layout analysis')
    pcb=request['pcb']; policy=pcb['layout_quality']
    criteria={}; stats={}
    def persist():
        from evidence import atomic_json
        atomic_json(request['output'],dict(status='OK',policy_version=policy['version'],
            criteria=criteria,measurements=stats))
    criteria['placement_consistency']=placement_checks(board,policy,pcb.get('fixed_components',[]))
    criteria['reference_readability']=reference_checks(board,policy)
    persist()
    # These independent criteria must not be lost to a routing worker timeout.
    from pcb_plane_cleanup import plane_cleanup
    try:
        criteria['reference_plane_cleanup']=plane_cleanup(board,pcb,request['candidate'],request['work'])
    except Exception as exc:
        criteria['reference_plane_cleanup']=dict(status='EVALUATOR_ERROR',reason=str(exc),error_type=type(exc).__name__)
    persist()
    try:
        routes,stats=routing_checks(board,pcb,request['candidate'],request['work'])
        criteria.update(routes)
    except Exception as exc:
        for key in ('routing_geometry','routing_redundancy'):
            criteria[key]=dict(status='EVALUATOR_ERROR',reason=str(exc),error_type=type(exc).__name__)
    persist()
    return dict(status='OK',policy_version=policy['version'],criteria=criteria,measurements=stats)


if __name__=='__main__':
    request=json.loads(Path(sys.argv[1]).read_text())
    try:
        result=inspect(request)
    except Exception as exc:
        result=dict(status='ERROR',error=str(exc))
    Path(request['output']).write_text(json.dumps(result,indent=2,allow_nan=False))
    raise SystemExit(2 if result['status']=='ERROR' else 0)
