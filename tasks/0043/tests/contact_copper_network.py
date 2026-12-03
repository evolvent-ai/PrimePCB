"""Resistive track/arc contact graph for sparse copper nets without filled zones."""
import math
from collections import defaultdict
from shapely.geometry import Point,LineString,shape
from shapely.ops import nearest_points

def replace_contact_networks(elements,geometry,physical,ports,external_ports,metrics,pnode,nnode):
    configured=(physical.get('parasitic_model') or {}).get('contact_network_nets',[])
    layers=physical['dc_sheet_model']['layers']
    profile=physical['parasitic_model'].get('nominal_conditions',{})
    sigma=profile.get('conductivity_s_per_m',physical['dc_sheet_model'].get('conductivity_s_per_m',5.8e7))
    plating=profile.get('via_plating_thickness_mm',physical['dc_sheet_model'].get('plating_thickness_mm',.018))
    external={tuple(map(str,v)) for v in (external_ports or {}).values()}
    replacement=[];remove=set()
    for net in configured:
        objects=[o for o in geometry['objects'] if o['net']==net]
        if any(o['kind']=='zone' for o in objects):
            raise ValueError('Contact graph requires explicit track/arc copper: '+net)
        tracks=[o for o in objects if o['kind'] in {'track','arc'}];netports=[p for p in ports if p['net']==net]
        if not tracks or not netports:raise ValueError('Empty contact graph '+net)
        from sensitive_geometry import route_centerline
        lines=[route_centerline(o,0.0001)[0] for o in tracks]
        cuts=[{0.,line.length} for line in lines];joints=[];padcontacts=defaultdict(list)
        shapes=[shape(o['geometry']) for o in tracks]
        def attach(i,point):
            distance=lines[i].project(point);cuts[i].add(distance)
            q=lines[i].interpolate(distance);return tuple(q.coords[0])
        for i,line in enumerate(lines):
            for j in range(i):
                if tracks[i]['layer']!=tracks[j]['layer'] or not shapes[i].intersects(shapes[j]):continue
                cross=line.intersection(lines[j])
                points=[cross] if cross.geom_type=='Point' else list(cross.geoms) if cross.geom_type=='MultiPoint' else []
                if points:
                    for point in points:joints.append((i,attach(i,point),j,attach(j,point)))
                else:
                    a,b=nearest_points(line,lines[j]);joints.append((i,attach(i,a),j,attach(j,b)))
        pads={o['port_id']:o for o in objects if o['kind']=='pad'}
        for port in netports:
            padobjects=[o for o in objects if o['kind']=='pad' and o['port_id']==port['id']]
            for pad in padobjects:
                polygon=shape(pad['geometry']);center=Point(port['position_mm'])
                for i,obj in enumerate(tracks):
                    if obj['layer']==pad['layer'] and shapes[i].intersects(polygon):
                        padcontacts[port['id']].append((i,attach(i,center),polygon.area))
        vias=defaultdict(list)
        for o in objects:
            if o['kind']=='via':vias[o['via_id']].append(o)
        viacontacts=[];via_touched_by_layer={};via_shapes={}
        for vid,objs in vias.items():
            touched=[];by_layer=defaultdict(list)
            for via in objs:
                polygon=shape(via['geometry']);center=polygon.centroid
                via_shapes[(vid,via['layer'])]=polygon
                for i,obj in enumerate(tracks):
                    if obj['layer']==via['layer'] and shapes[i].intersects(polygon):
                        contact=(i,attach(i,center));touched.append(contact);by_layer[via['layer']].append(contact)
            if not touched:raise ValueError('Unconnected via contact '+vid)
            viacontacts.append((vid,objs,touched));via_touched_by_layer[vid]=by_layer
        padvias=defaultdict(list)
        for port in netports:
            padobjects=[o for o in objects if o['kind']=='pad' and o['port_id']==port['id']]
            for pad in padobjects:
                polygon=shape(pad['geometry'])
                for vid,objs in vias.items():
                    if (vid,pad['layer']) in via_shapes and via_shapes[(vid,pad['layer'])].intersects(polygon):
                        padvias[port['id']].append((vid,pad['layer']))
        prefix=nnode(net);nodes={}
        def node(i,xy):
            key=(tracks[i]['layer'],round(xy[0],6),round(xy[1],6))
            if key not in nodes:nodes[key]=prefix+'_contact_'+str(len(nodes))
            return nodes[key]
        rows=[]
        def resistor(a,b,value,sources,role):
            if a==b:return
            rows.append(dict(name='R_CONTACT_'+str(len(replacement)+len(rows)).zfill(5),kind='R',nodes=[a,b],
                value=max(float(value),1e-9),source_object_ids=list(sources),formula='split-track-contact-resistance-v1',
                approximation_error_fraction=.35,frequency_max_hz=physical['parasitic_model']['frequency_max_hz'],distribution=role))
        for i,obj in enumerate(tracks):
            cond=layers[obj['layer']];thick=cond.get('thickness_mm',.035);conductivity=cond.get('conductivity_s_per_m',sigma)
            marks=sorted(cuts[i])
            for a,b in zip(marks,marks[1:]):
                x=tuple(lines[i].interpolate(a).coords[0]);y=tuple(lines[i].interpolate(b).coords[0])
                resistor(node(i,x),node(i,y),(b-a)/(conductivity*obj['width_mm']*thick*1e-3),[obj['id']],'actual_track_segment')
        for i,a,j,b in joints:
            cond=layers[tracks[i]['layer']];width=min(tracks[i]['width_mm'],tracks[j]['width_mm'])
            resistor(node(i,a),node(j,b),math.dist(a,b)/(sigma*width*cond.get('thickness_mm',.035)*1e-3),[tracks[i]['id'],tracks[j]['id']],'actual_copper_contact')
        inductors=[e for e in elements if e['kind']=='L' and e['name'].startswith('L_NET_') and prefix in e['nodes']]
        boundary=next((p for p in sorted(netports,key=lambda p:(p['reference'],p['pad'],p['id'])) if (p['reference'],str(p['pad'])) in external),None)
        portnodes={p['id']:pnode(p['id']) for p in netports}
        if inductors:
            if len(inductors)!=1 or boundary is None:raise ValueError('Ambiguous boundary in contact graph')
            inductor=inductors[0];portnodes[boundary['id']]=prefix+'_boundary_contact'
            inductor['nodes']=[pnode(boundary['id']),portnodes[boundary['id']]]
        for port in netports:
            contacts=padcontacts[port['id']]
            if contacts:
                for i,xy,area in contacts:
                    thick=layers[tracks[i]['layer']].get('thickness_mm',.035)
                    width=max(math.sqrt(area),tracks[i]['width_mm'])
                    value=math.dist(port['position_mm'],xy)/(sigma*width*thick*1e-3)
                    resistor(portnodes[port['id']],node(i,xy),value,[pads[port['id']]['id'],tracks[i]['id']],'pad_spreading_to_actual_track_contact')
            elif not padvias[port['id']]:raise ValueError('Port missing track contact '+port['id'])
        for vid,objs,touched in viacontacts:
            via=objs[0];drill=via.get('drill_mm',.3)
            if isinstance(drill,list):drill=max(drill)
            section=math.pi*((drill/2+plating)**2-(drill/2)**2)*1e-6
            by_layer=via_touched_by_layer[vid]
            ordered=sorted((layer for candidate,layer in via_shapes if candidate==vid),key=lambda layer:layers[layer]['z_mm'])
            barrel_nodes={layer:prefix+'_via_'+str(vid).replace('-','_')+'_'+layer.replace('.','_') for layer in ordered}
            for a,b in zip(ordered,ordered[1:]):
                dz=abs(layers[b]['z_mm']-layers[a]['z_mm'])*1e-3
                resistor(barrel_nodes[a],barrel_nodes[b],dz/(sigma*section),[o['id'] for o in objs],'actual_via_barrel_segment')
            for layer,contacts in by_layer.items():
                for i,xy in contacts:
                    center=via_shapes[(vid,layer)].centroid
                    cond=layers[layer];thick=cond.get('thickness_mm',.035)
                    lateral=math.dist(tuple(center.coords[0]),xy)/(sigma*tracks[i]['width_mm']*thick*1e-3)
                    resistor(barrel_nodes[layer],node(i,xy),lateral,[o['id'] for o in objs]+[tracks[i]['id']],'actual_via_track_contact')
            for port in netports:
                for candidate,layer in padvias[port['id']]:
                    if candidate!=vid:continue
                    resistor(portnodes[port['id']],barrel_nodes[layer],1e-9,
                        [pads[port['id']]['id']]+[o['id'] for o in objs],'actual_pad_via_contact')
        resistor(prefix,next(iter(portnodes.values())),1e-9,[o['id'] for o in objects],'capacitive_hub_contact')
        ids={o['id'] for o in objects}
        for index,e in enumerate(elements):
            if e['kind']=='R' and e.get('source_object_ids') and set(e['source_object_ids'])<=ids:remove.add(index)
        adjacent=defaultdict(set)
        for e in rows+inductors:
            a,b=e['nodes'];adjacent[a].add(b);adjacent[b].add(a)
        seen=set();stack=[prefix]
        while stack:
            a=stack.pop()
            if a in seen:continue
            seen.add(a);stack.extend(adjacent[a]-seen)
        if any(pnode(p['id']) not in seen for p in netports):raise ValueError('Disconnected track contact graph '+net)
        metrics[net]['resistance_distribution']='actual_split_tracks_and_contacts'
        metrics[net]['contact_resistors']=len(rows);replacement.extend(rows)
    return [e for i,e in enumerate(elements) if i not in remove]+replacement
