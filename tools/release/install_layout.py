"""Minimum useful contents of the Windows x64 game. No ZIP creation or playback."""
import re

GAME_FILES = frozenset({
    'START.bat', 'LAUNCH.bat', 'launcher/main.py', 'launcher/proxy.py', 'launcher/index.html',
    'server/main.py', 'server/campaign.py', 'server/game.py',
    'server/catalog_files.py', 'server/training_radio.py',
    'server/playback_clock.py',
    'server/seat_projection.py',
    'client/index.html', 'client/app.mjs', 'client/ui.css', 'client/icon.svg',
    'assets/visual/stage.mjs', 'assets/visual/vendor/three.mjs',
    'assets/visual/court_paper_grip.mjs', 'assets/visual/stage_space.mjs', 'assets/visual/stage_lighting.mjs', 'assets/visual/stage_paths.mjs', 'assets/visual/stage_props.mjs', 'assets/visual/stage_ticket.mjs', 'assets/visual/stage_retirement.mjs',
    'story/campaign.json', 'story/cast.json', 'story/ranks.json',
    'audio/catalog.json', 'audio/foley.json', 'art/catalog.json',
})
NOTICES = {
    'art/SOURCES.md': 'licenses/visual.txt',
    'audio/SOURCES.md': 'licenses/audio.txt',
    'art/DejaVu-LICENSE.txt': 'licenses/DejaVu-LICENSE.txt',
    **{'art/sources/'+name: 'licenses/sources/'+name for name in
       ('office-surfaces.json','civil-transit.json','scene-modules.json')},
}

def game_layout(files, campaign):
    """Check the files the entry point relies on even if a catalog is optional in dev."""
    missing = GAME_FILES - files
    if missing:
        raise ValueError('missing game entry or catalog: '+', '.join(sorted(missing)))
    eps = campaign.get('episodes') if isinstance(campaign,dict) else None
    if (not isinstance(eps,list) or not eps or
            any(not isinstance(e,str) or not re.fullmatch(r'episodes/E[0-9]{2}\.json',e) for e in eps)
            or len(eps) != len(set(eps))):
        raise ValueError('invalid packaged episode list')
    if not all('story/'+e in files for e in eps):
        raise ValueError('missing declared episode')

def installed_layout(files, campaign, read):
    """Check the unpacked layout described by the manifest, not just its hash list."""
    game_layout(files, campaign)
    if not ({'КАК_ЗАПУСТИТЬ.txt','runtime/python.exe','runtime/LICENSE.txt',
             'assets/visual/vendor/three.LICENSE.txt'} | set(NOTICES.values())) <= files:
        raise ValueError('missing Windows launch files or attribution')
    if any(n.lower().startswith('assets/visual/lod/') for n in files):
        raise ValueError('low-detail diagnostic assets in High-only installation')
    configs = [name for name in files if re.fullmatch(r'runtime/python3[0-9]+\._pth',name)]
    if len(configs) != 1:
        raise ValueError('expected one embedded Python path configuration')
    cfg = configs[0]
    stem = cfg.rsplit('/',1)[1][:-5]
    if not {'runtime/'+stem+'.zip','runtime/'+stem+'.dll'} <= files:
        raise ValueError('embedded Python library missing')
    try:
        lines = read(cfg).decode('ascii').splitlines()
    except UnicodeError as e:
        raise ValueError('invalid embedded Python path configuration') from e
    if lines != [stem+'.zip','.','..']:
        raise ValueError('embedded Python cannot resolve the packaged server')
