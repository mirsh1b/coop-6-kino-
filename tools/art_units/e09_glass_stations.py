"""E09.S04: continue the alternate stations without exchanging physical identities.

The location and ready cameras are shared; a playback grant is for a single
shot's occupied station. The cut doesn't change rules, saves, roles or audio.
"""
from copy import deepcopy
from math import pi, sin
from pathlib import Path

from e02_street_reels import load, write
from e04_balance import bake
from e09_reverse_entry_camera import clear_entry_lens
from merge_unit import write as merge

ROOT = Path(__file__).resolve().parents[2]
PREFIX = 'E09.S04.P'
INSIDE_VERA = {'eq': ['flag.inside', 'vera']}
HEALTHY = {r: {'eq': [f'state.{r}', 'healthy']} for r in ('denis', 'vera')}
REVERSE = ((2, 3, 11), (1, 4, 12), (16, 17, None), (15, 18, None))


def name(number):
    return f'{PREFIX}{number:02}'


def path(number, reverse_middle=False):
    suffix = '_iv' if reverse_middle else ''
    return f'assets/visual/clips/e09_glass_p{number:02}{suffix}.json'


def source(root, scene_catalog, number):
    entry = deepcopy(scene_catalog[name(number)])
    # Irrespective of a retouched ordinary lens, IV is authored from its
    # known original staging, not from the newly mounted ordinary camera.
    clip = path(number) if number == 1 else next(iter(entry['performances'].values()))['clip']
    return entry, load(root / clip)


def station(entry, clip_path, variant, outside_role):
    """The physical external mount is private to its currently posted seat."""
    entry.pop('insideVeraCut', None)
    entry['performances'] = {variant: {'clip': clip_path}}
    for actor in entry['cast']:
        if actor['role'] in HEALTHY:
            actor['when'] = HEALTHY[actor['role']]
    if entry.get('portraits'):
        assert outside_role in HEALTHY
        for portrait in entry['portraits']:
            portrait['visibility'] = outside_role
    return entry


def reverse_actors(clip):
    """Bodies and their motions exchange marks; mesh/voice keys never exchange."""
    actors = clip['actors']
    actors['denis'], actors['vera'] = actors['vera'], actors['denis']
    for p in clip['props'].values():
        for anchor in (p.get('held', {}), p.get('worn', {}), *p.get('holdChain', [])):
            if anchor.get('actor') in HEALTHY:
                anchor['actor'] = 'denis' if anchor['actor'] == 'vera' else 'vera'
    return clip


def entry_from_previous(clip, prior):
    """Land on the preceding alternate lens/pose instead of jumping to stock."""
    for who, actor in clip['actors'].items():
        old = prior['actors'].get(who)
        if not old:
            continue
        for channel in ('root', 'neck', 'spine', 'drop'):
            if channel in actor and channel in old:
                actor[channel][0][1:] = old[channel][-1][1:]
        for side, feet in actor.get('feet', {}).items():
            if side in old.get('feet', {}):
                feet[0][1:] = old['feet'][side][-1][1:]
        for side, hand in actor.get('hands', {}).items():
            old_hand = old.get('hands', {}).get(side, {})
            for k in ('keys', 'grip'):
                if k in old_hand and k in hand:
                    hand[k][0][1:] = old_hand[k][-1][1:]
    clip['camera'][0][1:] = prior['camera'][-1][1:]
    # The preceding outer camera's static frame sat on the actual tabletop.
    # Keep it there rather than importing a different preceding choice's mount.
    if 'p09_timestamp_card' in clip['props']:
        a = prior['props']['p09_timestamp_card']['transform'][-1][1:]
        clip['props']['p09_timestamp_card']['transform'] = [[0, *a], [20, *a]]


def align_public_floor(outside, inside):
    # Both authorized cameras see the same feet and public operator. The
    # exterior may see the glass and silhouette, not the inner hand or book.
    for field in ('root', 'feet', 'drop'):
        outside['actors']['vera'][field] = deepcopy(inside['actors']['vera'][field])
    return outside


def reverse_bookends(root, catalog):
    out = {}
    for source_num, n, preceding in REVERSE:
        row, clip = source(root, catalog, source_num)
        reverse_actors(clip)
        if preceding:
            prev = catalog[f'E09.S03.P{preceding:02}']
            entry_from_previous(clip, load(root / prev['clip']))
        if n == 4:
            # The newly stationed operator follows the receiver to its real
            # bench, then steps back before handing off to the common middle.
            actor = clip['actors']['vera']
            previous = actor.pop('feet')
            live = [k for k in actor['root'] if k[0] >= 7.81]
            actor['root'] = [actor['root'][0], [1.1,3.72,-2.99,105],
                [2.4,3.88,-3.13,148],[3.6,4.047,-3.30,153],[4.5,4.047,-3.30,146],
                [5.4,3.83,-3.07,135],[6.4,3.64,-2.86,122],*live]
            actor['drop'] = [[0,actor['drop'][0][1]],[1.3,-.03],[2.5,-.076],
                [3.65,-.148],[4.3,-.145],[5.3,-.038],[6.6,-.012],
                *[k for k in actor['drop'] if k[0]>7.2]]
            bake(actor,20,{k:tuple(v[0][1:]) for k,v in previous.items()})
            for k,track in actor['feet'].items():
                track[-1][1:] = previous[k][-1][1:]
            # Keep the transaction in frame without filming through the back
            # of either hero after the operator takes a half step forward.
            for key in clip['camera']:
                t=key[0]
                if 1.2<t<7.8:
                    w=sin(pi*(t-1.2)/6.6)**2
                    target=(3.47,-2.90,1.53,4.004,-3.61,.91,28)
                    key[1:]=[a+(b-a)*w for a,b in zip(key[1:],target)]
        clip['baked'] = True
        dur = clip['duration']
        viewing_role = 'denis' if n % 2 else 'vera'
        # Distinct shoulder performance in the middle of the take, with zero
        # offset precisely at the two baked joints. Do not pan to an optional body.
        for r, tilt in (('denis', -3.2), ('vera', 4.1)):
            for p in clip['actors'][r]['neck']:
                w = sin(pi*p[0]/dur)**2
                p[1] = round(p[1] + w * (1.7 if r == 'denis' else -1.9), 6)
                p[2] = round(p[2] + w * tilt, 6)
        for k in clip['camera']:
            t = k[0]
            w = sin(pi*t/dur)**2
            k[1] += w*(.035 if viewing_role == 'denis' else -.032)
            k[3] += w*(-.026 if viewing_role == 'denis' else .032)
            k[7] += w*(.75 if viewing_role == 'denis' else .50)
        if n == 4:
            clip["camera"] = clear_entry_lens(clip["camera"])
        target = path(n)
        out[name(n)] = station(row, target, 'IV', 'denis' if n % 2 else None)
        write(root / target, clip)
    exterior, interior = root / path(3), root / path(4)
    write(exterior, align_public_floor(load(exterior), load(interior)))
    return out


def emit(root=ROOT):
    root = Path(root)
    catalog = load(root / 'art/units/E09.json')['shots']
    out = reverse_bookends(root, catalog)
    merge(root, 'E09', {'schema': 1, 'shots': out}, out, replace=True)


if __name__ == '__main__':
    emit()
