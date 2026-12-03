"""Find needless ground-plane tracks using a refilled copper-equivalent witness."""
import json,shutil,sys,subprocess
from pathlib import Path
import pcbnew as k
from shapely.ops import unary_union
from copper_export import item_shape,polygon_set

_keepalive=[]
def _plane_cleanup(board,pcb,candidate,work):
    from pcb_layout import physical_copper_equivalence
    work=Path(work);work.mkdir(parents=True,exist_ok=True)
    # Only reference planes are considered. Supply routing is judged through
    # the declared feed/return and width constraints.
    pair=pcb['ports'].get('COM');refnets={p.GetNetname() for f in board.GetFootprints() for p in f.Pads()
        if pair and f.GetReference()==pair[0] and p.GetNumber()==str(pair[1])}
    planes={}
    for z in board.Zones():
        if z.GetIsRuleArea() or z.GetNetname() not in refnets:continue
        for layer in board.GetEnabledLayers().CuStack():
            if z.IsOnLayer(layer):planes.setdefault((z.GetNetname(),layer),[]).append(polygon_set(z.GetFilledPolysList(layer)))
    planes={key:unary_union(values) for key,values in planes.items()}
    removable=[]
    for t in board.GetTracks():
        if isinstance(t,k.PCB_VIA):continue
        key=(t.GetNetname(),t.GetLayer())
        if key in planes and planes[key].covers(item_shape(t,t.GetLayer())):removable.append(t.m_Uuid.AsString())
    if not removable:return dict(status='PASS',violations=[],covered_track_count=0)
    witness=k.LoadBoard(str(candidate));removed=[t for t in witness.GetTracks() if t.m_Uuid.AsString() in set(removable)]
    _keepalive.extend([board,witness,removed])
    for t in removed:witness.Remove(t)
    witness.BuildConnectivity()
    for zone in witness.Zones():zone.UnFill()
    if witness.Zones() and not k.ZONE_FILLER(witness).Fill(witness.Zones()):raise RuntimeError('Plane cleanup refill failed')
    target=work/'plane-cleanup.kicad_pcb';k.SaveBoard(str(target),witness)
    if not physical_copper_equivalence(board,witness,work):
        return dict(status='PASS',violations=[],covered_track_count=len(removable),reason='Removal changes physical copper; routes retained')
    # Manufacturing must pass after refill, including thermal-spoke effects.
    from spice import command
    from pcb_native import parse_drc
    for suffix in ['.kicad_pro','.kicad_dru']:shutil.copyfile(Path(candidate).with_suffix(suffix),target.with_suffix(suffix))
    drc=work/'plane-cleanup-drc.txt'
    proc=command(['kicad-cli','pcb','drc','--format','report','--all-track-errors','--severity-all','--exit-code-violations','--output',str(drc),str(target)],work,45)
    if proc.returncode not in (0,5) or not drc.exists():raise RuntimeError('Plane cleanup DRC unavailable')
    if any(v['blocking'] for v in parse_drc(drc.read_text())):return dict(status='PASS',violations=[],covered_track_count=len(removable),reason='Removal does not preserve manufacturing constraints')
    return dict(status='FAIL',violations=[dict(rule='redundant_reference_plane_tracks',removed_objects=removable,witness_file='plane-cleanup.kicad_pcb',physical_copper_equivalent=True)],covered_track_count=len(removable))

def plane_cleanup(board,pcb,candidate,work):
    work=Path(work);work.mkdir(parents=True,exist_ok=True)
    request=work/'plane-request.json';result=work/'plane-result.json'
    request.write_text(json.dumps(dict(candidate=str(candidate),pcb=pcb,work=str(work),output=str(result))))
    result.unlink(missing_ok=True)
    from spice import command
    proc=command([sys.executable,str(Path(__file__).resolve()),str(request)],work,180)
    if proc.returncode or not result.exists():raise RuntimeError('Plane cleanup worker failed: '+proc.stderr[-1000:])
    row=json.loads(result.read_text())
    if row.get('status')=='ERROR':raise RuntimeError(row['error'])
    return row

if __name__=='__main__':
    req=json.loads(Path(sys.argv[1]).read_text())
    try:row=_plane_cleanup(k.LoadBoard(req['candidate']),req['pcb'],req['candidate'],req['work'])
    except Exception as exc:row=dict(status='ERROR',error=str(exc))
    Path(req['output']).write_text(json.dumps(row,indent=2))
