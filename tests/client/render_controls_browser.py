"""Both native controls while the real host awaits a slow first frame.

Two user sessions, exercise the actual cold-start overlay by delaying one local
fixture stage response. No script clicks, manual game writes or fake load ACKs.
"""
import os
import time
from playwright.sync_api import sync_playwright
from player_browser import host


def run():
    with host() as (origin, game), sync_playwright() as pw:
        launch = {'headless': True, 'args': ['--disable-dev-shm-usage', '--disable-gpu']}
        if os.getenv('P52_BROWSER'):
            launch['executable_path'] = os.environ['P52_BROWSER']
        browsers, pages, held, errors = [], [], [], []
        try:
            for i in range(2):
                b = pw.chromium.launch(**launch)
                browsers.append(b)
                p = b.new_page(viewport={'width': 960, 'height': 540})
                pages.append(p)
                p.on('pageerror', lambda e: errors.append(str(e)))
                if i == 0:
                    p.route('**/assets/visual/stage.mjs*', lambda r: held.append(r))
                p.goto(origin)
                p.locator('#link-status[data-online=true]').wait_for()
                assert p.locator('#lobby-render-mode').input_value() == 'native'
                p.locator('#nick').fill('Seat '+str(i))
                p.locator('label.seat').nth(i).click()
                p.locator('#join').click()
            slow, other = pages
            slow.locator('#hold-prefs').click(timeout=15000)
            slow.locator('#render-mode').select_option('smooth')
            assert slow.locator('#lobby-render-mode').input_value() == 'smooth'
            assert other.locator('#lobby-render-mode').input_value() == 'native'
            slow.keyboard.press('Escape')
            slow.locator('#prefs').wait_for(state='hidden')
            # Give an import that wasn't issued at dialog open time a chance to
            # reach the paused route without releasing a different request.
            deadline = time.monotonic() + 5
            while not held and time.monotonic() < deadline:
                slow.wait_for_timeout(40)
            assert held, 'The fixture stage did not reach the parked route'
            for r in held:
                r.continue_()
            for p in pages:
                p.locator('#stage[data-qa-time]').wait_for(timeout=15000)
                moving=p.locator('#stage[data-qa-time]:not([data-qa-time="0"])')
                moving.wait_for(state='visible', timeout=15000)
                assert int(moving.get_attribute('data-qa-time')) > 0
            assert not errors, errors
            print('PASS: cold loading card → graphic settings, one local choice, both clients started.')
        finally:
            for b in browsers:
                b.close()


if __name__ == '__main__':
    run()
