
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from urllib.request import urlopen
import tempfile
ROOT=Path(__file__).parent

def check_session(page,url,pattern,screenshot=False):
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)));(page.set_content((ROOT/'index.html').read_text(encoding='utf-8') if url=='inline' else urlopen(url).read().decode('utf-8')));page.locator('#fio').fill('Тестовый пользователь');page.locator('#setupForm button').click()
    if screenshot: page.screenshot(path=str(ROOT/'interface_demo.png'),full_page=True)
    for i,correct in enumerate(pattern,1):
        assert page.locator('#runTitle').inner_text()==f'Прогон {i} из 3'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('#startModel').click(); answers=page.evaluate("result.final.map(n=>({id:n.id,value:n.repr,r:String(n.r),weights:n.weights.join(' '),overflow:String(+n.overflow)}))")
        for a in answers:
            for k in ['value','r','weights']:
                page.locator(f'[name="{a["id"]}:{k}"]').fill(a[k] if correct or k!='r' else str(int(a[k])+1))
            page.locator(f'[name="{a["id"]}:overflow"]').select_option(a['overflow'])
        with page.expect_download() as dl:page.locator('#submitAnswers').click()
        d=dl.value;assert d.suggested_filename==f'project2_run_{i}.txt';txt=Path(d.path()).read_text(encoding='utf-8-sig');assert f'e = {int(correct)}' in txt and 'Тестовый пользователь' in txt and 'МАССИВЫ' in txt
        assert page.locator('#verdict').inner_text().endswith(str(int(correct)))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if screenshot and i==1:
            page.locator('#feedback').locator('details').evaluate('(e)=>e.open=true');page.screenshot(path=str(ROOT/'verification_demo.png'),full_page=True)
        page.locator('#next').click()
    expected=int(any(pattern));assert page.locator('#finalVerdict').inner_text().startswith(f'E = {expected}')
    page.locator('#comment').fill('Проверка итогового комментария')
    with page.expect_download() as dl:page.locator('#saveExit').click()
    txt=Path(dl.value.path()).read_text(encoding='utf-8-sig');assert f'E = {expected}' in txt and 'Проверка итогового комментария' in txt
    if screenshot:(ROOT/'example_final.txt').write_text(txt,encoding='utf-8-sig')
    assert page.locator('#done').is_visible();page.locator('#restart').click();assert page.locator('#setup').is_visible();assert not errors,errors

if __name__=='__main__':
    with sync_playwright() as p:
        browser=p.chromium.launch(args=['--no-sandbox']); context=browser.new_context(accept_downloads=True,viewport={'width':1280,'height':900},offline=True);page=context.new_page();check_session(page,'inline',[False,True,False],True);context.close()
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();context=browser.new_context(accept_downloads=True,viewport={'width':390,'height':844},is_mobile=True,has_touch=True);page=context.new_page();check_session(page,f'http://127.0.0.1:{server.server_port}/index.html',[False,False,False]);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');context.close();server.shutdown();browser.close()
    message='Chromium/Linux: HTML из файла через set_content с отключённой сетью, 1280×900, e=[0,1,0], E=1 — успешно.\nChromium/Linux: HTML получен по HTTP (urllib), мобильный viewport 390×844, e=[0,0,0], E=0 — успешно.\n6 TXT прогонов и 2 итоговых TXT проверены; комментарии и повторный запуск проверены.\nПрямая навигация file:// и HTTP в тестовой среде блокируется политикой Chromium; проверялся тот же HTML через set_content. Физические Android/Windows, Firefox/Vivaldi и внешний USB-носитель не тестировались.\n'
    (ROOT/'browser_verification.txt').write_text(message,encoding='utf-8');print(message)
