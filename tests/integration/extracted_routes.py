"""QA outside the delivered ZIP. Run normal on-disk game code against both
HTTP seats and the independent release oracle with an accelerated film clock.
This is not a GPU, perceptual, or real-time acceptance test.
"""
import json
from pathlib import Path
import sys
DEV=Path(__file__).resolve().parents[2]
def run(game,revision,recipes):
    game=game.resolve()
    assert json.loads((game/'build.json').read_bytes())['build']==revision
    assert not (game/'tests').exists() and not (game/'tools').exists()
    sys.path.insert(0,str(game))
    import server
    from server import main
    assert Path(server.__file__).resolve().is_relative_to(game)
    assert Path(main.__file__).resolve().is_relative_to(game)
    sys.path.insert(0,str(DEV/'server/tests'));sys.path.insert(0,str(DEV/'story/tests'))
    from route_probe import run as play
    result=[]
    for r in recipes:
        path=DEV/'story/tests/routes'/f'{r}.json'
        row=play(game,json.loads(path.read_bytes()),choice_ms=0,ordered_transport=True,wire_media=True)
        assert row['confirmedCleanNewCampaign'] and row['endingCode']==r.upper()
        assert row['terminalCreditSheets']==2 and row['missingOrMalformedAudioPrefixes']==0
        assert row['virtualCinemaMs']==2400000
        result.append((r,row['perspectives'],row['resumeChecks']))
    # Ensure no shadow package from an unrelated checkout supplied a runtime module.
    assert all(Path(m.__file__).resolve().is_relative_to(game) for k,m in sys.modules.items()
               if k.startswith('server.') and getattr(m,'__file__',None))
    print('PASS extracted accelerated two-seat routes:',result,'; four outcomes, not realtime rendering.',flush=True)
if __name__=='__main__':run(Path(sys.argv[1]),sys.argv[2],['a','b','c','d'])
