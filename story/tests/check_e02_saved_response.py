"""Private, localhost-only continuation check for the paired E02 response change.
Supply two clean runtime exports and their full commit IDs. Example:
python story/tests/check_e02_saved_response.py --old-root OLD_TREE --old-build OLD_SHA \
    --new-root NEW_TREE --new-build NEW_SHA --repo SOURCE_WITH_BOTH_COMMITS
"""
import argparse
import json
from pathlib import Path
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'server/tests'))
from prepare_checkpoint import Peer, prepare, verify


def check_projection(build_root, private_slot, expected_line, revision):
    """Unchanged shipping CLI, restored old identities, ordinary role projections."""
    with tempfile.TemporaryDirectory(prefix='p52-reopen-') as tmp:
        saves = Path(tmp) / 'saves'
        shutil.copytree(private_slot / 'saves', saves)
        proc = subprocess.Popen([sys.executable, '-B', '-u', str(build_root / 'server/main.py'),
                                 '--bind', '127.0.0.1', '--port', '0', '--no-browser',
                                 '--data-dir', str(saves)], stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True)
        try:
            q = queue.Queue()
            threading.Thread(target=lambda: q.put(proc.stdout.readline()), daemon=True).start()
            match = re.search(r'http://127\.0\.0\.1:(\d+)/', q.get(timeout=15))
            if not match:
                raise RuntimeError('shipping host did not announce a loopback port')
            for seat in ('denis', 'vera'):
                cookies = json.loads((private_slot / (seat + '.json')).read_bytes())['cookies']
                peer = Peer(int(match.group(1)), '; '.join(x['name'] + '=' + x['value'] for x in cookies))
                try:
                    state = peer.call('/api/state?fresh=1')
                    if (state['scene']['id'], state['self']['role'], state['phase'], state['elapsedMs'],
                            state['sceneRev']) != ('E02.S03', seat, 'loading', 0, revision):
                        raise AssertionError('seat or saved boundary changed on reopen')
                    selected = [x for x in state['scene']['cues'] if x.get('lineId') and x.get('atMs') == 11600]
                    if [x['lineId'] for x in selected] != [expected_line] or selected[0].get('missingAudio'):
                        raise AssertionError('restored response was missing, wrong or duplicated')
                    path = selected[0]['url']
                    parts = urlsplit(path)
                    if parts.scheme or parts.netloc or not path.startswith('/'):
                        raise AssertionError('expected role-local media resource')
                    peer.http.request('GET', path, headers={'Cookie': peer.cookie})
                    res = peer.http.getresponse()
                    if res.status != 200 or res.read()[:4] != b'OggS':
                        raise AssertionError('restored role could not fetch the selected encoded track')
                finally:
                    peer.http.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            proc.stdout.close()


def run(old_root, old_build, new_root, new_build, repo):
    old_root, new_root = Path(old_root).resolve(), Path(new_root).resolve()
    verify(new_root, Path(repo).resolve(), new_build)
    checked = []
    with tempfile.TemporaryDirectory(prefix='p52-old-roles-') as tmp:
        for label, src, old_line, new_line in (
            ('changed', 'targeted/e05/pair-12.json', 'E02.L023', 'E02.L049'),
            ('control', 'routes/a.json', 'E02.L022', 'E02.L022')
        ):
            slot = Path(tmp) / label
            # The helper verifies the OLD build, earns the route by legal choices,
            # and checks that the original retail host reopens at a scene entrance.
            meta = prepare(old_root, repo, old_build, 'E02.S03', ROOT/'story/tests'/src, slot)
            for version, build_root, line in [('old', old_root, old_line), ('new', new_root, new_line)]:
                check_projection(build_root, slot, line, meta['sceneRev'])
                checked.append({'route': label, 'build': version, 'roles': 2, 'elapsedMs': [0, 0],
                                'restoredChoices': meta['earnedChoices'], 'expectedAudioResources': 2})
    return {'oldBuild': old_build, 'newBuild': new_build, 'checks': checked,
            'rendered': False, 'listened': False, 'acceptedScenes': 0}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('old-root', 'old-build', 'new-root', 'new-build'):
        p.add_argument('--' + name, required=True)
    p.add_argument('--repo', type=Path, default=ROOT)
    print(json.dumps(run(**vars(p.parse_args())), indent=2))
