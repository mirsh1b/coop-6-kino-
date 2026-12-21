"""E07.S04 only: a field camera may not stage a remote partner's hands."""
from .rules import StoryError

def field_desk(base, shot, world):
    if not base or 'remoteDeskPartner' not in base:
        return base
    codes = {f'E07.S04.P{n:02}': ('denis' if n % 2 else 'vera', n) for n in range(1, 9)}
    owner, n = codes.get(shot.get('id'), (None, None))
    if (owner is None or shot.get('cameraId') != owner
            or shot.get('visibility') != owner or base['remoteDeskPartner'] != f'assets/visual/clips/e07_receipt_solo{n:02}.json'
            or base.get('clip') != f'assets/visual/clips/e07_receipt_p{n:02}.json'):
        raise StoryError('invalid receipt field camera')
    partner = 'vera' if owner == 'denis' else 'denis'
    if world.get('status', {}).get(partner) not in ('wounded', 'dead'):
        return base
    # This package contains one camera and only the field worker's rig. The
    # partner can still speak remotely. No full actor or alternate clip grant.
    return {**base, 'cast': [r for r in base['cast'] if r['role'] != partner],
            'clip': base['remoteDeskPartner']}
