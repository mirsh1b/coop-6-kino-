"""Exact unchanged original court and authored light. No graphics sign-off."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from e08_night_court import inject,surface
from e08_courtyard_backing import ROOT,ASSET,build,info,verify

class District(unittest.TestCase):
 def test_rebuild_keeps_all_original_bins_lamps_and_open_sky(self):
  with TemporaryDirectory(prefix='p52-e08-review-') as name:
   root=Path(name);stock=root/'stock.glb';candidate=root/'extended.glb';far=root/'district.glb'
   surface().emit(stock);inject(stock,False)
   notes=build(stock,candidate,far)
   from e08_gate_mount import fit
   final=root/"mounted.glb";mounted=fit(candidate,final)
   assert final.read_bytes()==(ROOT/ASSET).read_bytes()
   assert 200<mounted["triangles"]<600 and mounted["extraDraws"]==2
   assert verify(stock.read_bytes(),candidate.read_bytes())==notes
   assert 3000<notes['newPrimitiveTriangles']<5500
   g,_=info(far.read_bytes());assert not g.get('extensions') and len(g['nodes'])>=12
   assert len(g['images'])==3
   # Its walls are distant Blender-side building volumes. There is no
   # horizontal roof over the actual stage, and original landmarks stay.
   bg,_=info(candidate.read_bytes());n=set(x['name'] for x in bg['nodes']);
   assert {'night_gate_static_emitter','night_canopy_static_emitter','night_shell','night_gate','night_ground'}<=n

if __name__=='__main__':unittest.main()
