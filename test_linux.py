from pathlib import Path
from playwright.sync_api import sync_playwright
import platform, tempfile, shutil
P=Path(__file__).resolve().parent
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    context=browser.new_context(offline=True,accept_downloads=True,viewport={'width':1000,'height':800})
    page=context.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    # Copy standalone HTML to another directory; no supporting files present.
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'portable.html';shutil.copyfile(P/'index.html',f)
        try:
            page.goto(f.as_uri());mode='file:// успешно'
        except Exception as e:
            if 'ERR_BLOCKED_BY_ADMINISTRATOR' not in str(e):raise
            mode='file:// заблокирован политикой среды (ERR_BLOCKED_BY_ADMINISTRATOR); выполнено содержимое того же автономного HTML через set_content'
            page.close();page=context.new_page();page.on('pageerror',lambda e: errors.append(str(e)))
            page.set_content(f.read_text(encoding='utf-8'))
        page.locator('#fio').fill('Контроль Linux');page.get_by_role('button',name='Начать работу').click()
        for i in range(1,4):
            assert page.locator('#runTitle').inner_text()==f'Прогон {i} из 3'
            correct=page.evaluate('result.final.map(n=>[n.id,n.repr])')
            for id,value in correct:page.locator(f'input[name="{id}"]').fill(value if i==2 else '999999999')
            with page.expect_download() as di:page.locator('#submitAnswers').click()
            t=Path(di.value.path()).read_text(encoding='utf-8-sig');assert f'Прогон: {i}' in t;assert f'e = {int(i==2)}' in t
            if i==2: (P/'example_run.txt').write_text(t,encoding='utf-8')
            page.locator('#next').click()
        assert 'E = 1' in page.locator('#finalVerdict').inner_text();page.locator('#comment').fill('Проверено offline на Linux')
        with page.expect_download() as di:page.locator('#saveExit').click()
        text=Path(di.value.path()).read_text(encoding='utf-8-sig');assert 'E = 1' in text and 'Проверено offline на Linux' in text
        (P/'example_final.txt').write_text(text,encoding='utf-8');assert not errors,errors
    log=f'Linux: {platform.platform()}\nChromium: {browser.version}\n{mode}; один HTML во временном каталоге; offline=True.\nТри прогона: e = 0,1,0; E = 1.\nЗагрузка 3 TXT прогонов и итогового TXT: успешно.\nОшибок JavaScript: 0.\n'
    print(log);(P/'linux_verification.txt').write_text(log,encoding='utf-8');browser.close()
