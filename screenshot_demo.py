"""Tangkapan layar demo untuk Gbr. 4 (butuh: pip install playwright && playwright install chromium)."""
import asyncio, os
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 560, 'height': 900}, device_scale_factor=2.5)
        await pg.goto('file://' + os.path.join(HERE, 'demo_tim_genshin.html'))
        await pg.click('#reset')   # pengaturan paper, keempat algoritma aktif
        await pg.click('#run')
        await pg.wait_for_function("document.querySelector('#run').disabled===false && window.__last && window.__last.length===4", timeout=120000)
        await pg.wait_for_timeout(1500)   # tunggu animasi rasi selesai
        await pg.add_style_tag(content='header,.rail,.poolbox,.note{display:none!important}.layout{display:block!important}.page{padding:8px!important}.compare{margin-top:14px!important}')
        await pg.screenshot(path=os.path.join(HERE, 'fig_demo.png'), full_page=True)
        await b.close()
asyncio.run(main())
