"""Export KiCad-refilled physical copper without merging named-net ports.

Worker-only module: pcbnew is required. Geometry outputs explicitly use mm.
"""
import hashlib
import json
from pathlib import Path
import pcbnew as k
from shapely.geometry import Polygon, mapping
from shapely.ops import unary_union
from shapely.validation import make_valid


def xy(point):
    return [k.ToMM(point.x),k.ToMM(point.y)]


def polygon_set(poly):
    def ring(chain):
        return [xy(chain.CPoint(i)) for i in range(chain.PointCount())]
    result=[]
    for i in range(poly.OutlineCount()):
        outer=ring(poly.Outline(i))
        if len(outer)>=3:
            polygon=Polygon(outer,[ring(poly.Hole(i,h)) for h in range(poly.HoleCount(i))])
            if not polygon.is_valid:
                # KiCad filled zones can use weakly-simple rings with touching
                # slit boundaries. Split those rings, but never silently repair
                # an area-changing polygon or buffer away a narrow channel.
                valid=make_valid(polygon)
                pieces=list(valid.geoms) if hasattr(valid,'geoms') else [valid]
                polygonal=[]
                for piece in pieces:
                    if piece.geom_type in {'Polygon','MultiPolygon'}: polygonal.append(piece)
                    elif piece.area!=0: raise ValueError('Non-polygonal filled copper')
                normalized=unary_union(polygonal)
                if abs(normalized.area-polygon.area)>max(1e-9,abs(polygon.area)*1e-12):
                    raise ValueError('Copper normalization would change area')
                polygon=normalized
            result.append(polygon)
    geometry=unary_union(result)
    if not geometry.is_valid:
        raise ValueError('KiCad exported invalid copper polygon')
    return geometry


def item_shape(item,layer):
    poly=k.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(poly,layer,0,1000,k.ERROR_OUTSIDE)
    return polygon_set(poly)


def export_filled_copper_geometry(board, candidate, output):
    layers=list(board.GetEnabledLayers().CuStack())
    layer_names={layer:board.GetLayerName(layer) for layer in layers}
    objects=[]; ports=[]; holes=[]
    def add(item,kind,net,layer,geometry,**metadata):
        if geometry.is_empty: return
        # A zone can have disjoint filled outlines. They are separate copper
        # bodies and must not become electrically joined by sharing a zone UUID.
        pieces=list(geometry.geoms) if kind=='zone' and geometry.geom_type=='MultiPolygon' else [geometry]
        for index,piece in enumerate(pieces):
            suffix=':island'+str(index) if len(pieces)>1 else ''
            objects.append(dict(id=item.m_Uuid.AsString()+':'+layer_names[layer]+suffix,kind=kind,net=net,
                                layer=layer_names[layer],geometry=mapping(piece),**metadata))
    for fp in sorted(board.GetFootprints(),key=lambda f:f.GetReference()):
        for pad in fp.Pads():
            pid=pad.m_Uuid.AsString()
            if pad.HasDrilledHole():
                hole=k.SHAPE_POLY_SET()
                if not pad.TransformHoleToPolygon(hole,0,1000,k.ERROR_OUTSIDE):
                    raise ValueError('Unable to export physical pad drill')
                holes.append(dict(id=pid,kind='pad',net=pad.GetNetname(),
                    plated=pad.GetAttribute()==k.PAD_ATTRIB_PTH,drill_mm=xy(pad.GetDrillSize()),
                    position_mm=xy(pad.GetPosition()),layers=list(layer_names.values()),
                    geometry=mapping(polygon_set(hole))))
            port=dict(id=pid,reference=fp.GetReference(),pad=pad.GetNumber(),net=pad.GetNetname(),
                      position_mm=xy(pad.GetPosition()),layers=[],plated=pad.GetAttribute()==k.PAD_ATTRIB_PTH,
                      drill_mm=xy(pad.GetDrillSize()))
            for layer in layers:
                if pad.IsOnLayer(layer):
                    geometry=item_shape(pad,layer)
                    if not geometry.is_empty:
                        port['layers'].append(layer_names[layer])
                        add(pad,'pad',pad.GetNetname(),layer,geometry,port_id=pid,reference=fp.GetReference(),pad=pad.GetNumber())
            # Unnumbered switch mounting lugs remain physical copper and
            # drilled-hole objects, but are not circuit terminals. Named NC
            # pins still retain their independent electrical ports.
            if port['layers'] and port['pad'] and port['net']:
                ports.append(port)
    for item in board.GetTracks():
        if isinstance(item,k.PCB_VIA):
            from shapely.geometry import Point
            holes.append(dict(id=item.m_Uuid.AsString(),kind='via',net=item.GetNetname(),plated=True,
                drill_mm=[k.ToMM(item.GetDrillValue())]*2,position_mm=xy(item.GetPosition()),
                layers=[layer_names[layer] for layer in layers if item.IsOnLayer(layer)],
                geometry=mapping(Point(xy(item.GetPosition())).buffer(k.ToMM(item.GetDrillValue())/2,quad_segs=32))))
            for layer in layers:
                if item.IsOnLayer(layer):
                    add(item,'via',item.GetNetname(),layer,item_shape(item,layer),
                        via_id=item.m_Uuid.AsString(),position_mm=xy(item.GetPosition()),
                        diameter_mm=k.ToMM(item.GetWidth(layer)),drill_mm=k.ToMM(item.GetDrillValue()))
        else:
            layer=item.GetLayer()
            if layer not in layers: continue
            meta=dict(start_mm=xy(item.GetStart()),end_mm=xy(item.GetEnd()),width_mm=k.ToMM(item.GetWidth()),
                      length_mm=k.ToMM(item.GetLength()))
            if isinstance(item,k.PCB_ARC): meta['mid_mm']=xy(item.GetMid())
            add(item,'arc' if isinstance(item,k.PCB_ARC) else 'track',item.GetNetname(),layer,item_shape(item,layer),**meta)
    for zone in board.Zones():
        if zone.GetIsRuleArea(): continue
        for layer in layers:
            if zone.IsOnLayer(layer):
                add(zone,'zone',zone.GetNetname(),layer,polygon_set(zone.GetFilledPolysList(layer)))
    outline=k.SHAPE_POLY_SET()
    boundary=polygon_set(outline) if board.GetBoardPolygonOutlines(outline) else None
    keepouts=[dict(id=z.m_Uuid.AsString(),layers=[layer_names[l] for l in layers if z.IsOnLayer(l)],
        prohibit_tracks=z.GetDoNotAllowTracks(),prohibit_vias=z.GetDoNotAllowVias(),
        geometry=mapping(polygon_set(z.Outline()))) for z in board.Zones() if z.GetIsRuleArea()]
    data=dict(schema='physical-copper-v1',units='mm',kicad_version=k.GetBuildVersion(),
              filled_board_sha256=hashlib.sha256(Path(candidate).read_bytes()).hexdigest(),
              layers=[layer_names[layer] for layer in layers],objects=objects,ports=ports,
              drilled_holes=holes,
              board_boundary=mapping(boundary) if boundary is not None else None,routing_keepouts=keepouts,
              scope='trusted KiCad refill; physical ports retained even for identical named nets',
              polygon_conversion='1 um KiCad approximation; weakly-simple rings split only with area conservation')
    Path(output).write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf-8')
    return data
