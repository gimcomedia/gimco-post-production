"""html-frame-kit · render_passes.py
رندر صفحة HTML فريم فريم في Chrome headless بباس معيّن.
  python render_passes.py page.html full|clean|text|matte OUTDIR START END [--fps 30] [--chrome PATH]
  python render_passes.py page.html full OUTDIR times 0.4 2.0 7.5     (فريمات فحص بأوقات)
الصفحة لازم تعرّف window.ready و window.seek(t) و window.DUR. باسات text/matte بتطلع PNG بألفا حقيقية
(html و body الاتنين شفافين — من غير ده الألفا بتطلع سودا).
"""
import asyncio, sys, os, argparse
from playwright.async_api import async_playwright

async def main(a):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=a.chrome, args=['--no-sandbox', '--allow-file-access-from-files',
                                     '--force-color-profile=srgb', '--font-render-hinting=none'])
        pg = await b.new_page(viewport={'width': a.w, 'height': a.h})
        pg.on('pageerror', lambda e: print('ERR', e, flush=True))
        await pg.goto('file://' + os.path.abspath(a.page)); await pg.evaluate('window.ready')
        await pg.evaluate(f'document.body.className="{a.mode}"')
        alpha = a.mode in ('text', 'matte')
        if alpha: await pg.evaluate('document.documentElement.style.background="transparent"')
        os.makedirs(a.out, exist_ok=True)
        if a.start == 'times':
            for s in a.rest:
                await pg.evaluate(f'seek({s})'); await pg.screenshot(path=f'{a.out}/t{s}.jpg', type='jpeg', quality=90)
        else:
            for i in range(int(a.start), int(a.rest[0])):
                await pg.evaluate(f'seek({i / a.fps})')
                if alpha: await pg.screenshot(path=f'{a.out}/{i:04d}.png', omit_background=True)
                else: await pg.screenshot(path=f'{a.out}/{i:04d}.jpg', type='jpeg', quality=97)
                if i % 100 == 0: print(i, flush=True)
        await b.close()
    print('RENDERDONE', flush=True)

ap = argparse.ArgumentParser()
ap.add_argument('page'); ap.add_argument('mode'); ap.add_argument('out'); ap.add_argument('start'); ap.add_argument('rest', nargs='+')
ap.add_argument('--fps', type=float, default=30); ap.add_argument('--w', type=int, default=1080); ap.add_argument('--h', type=int, default=1920)
ap.add_argument('--chrome', default='/usr/bin/google-chrome')
asyncio.run(main(ap.parse_args()))
