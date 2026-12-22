from pathlib import Path
p=Path(__file__).parent
s=(p/'template.html').read_text(encoding='utf-8')
for marker,file in [('/* CORE */','core.js'),('/* UI */','ui.js')]:s=s.replace(marker,(p/file).read_text(encoding='utf-8'))
(p/'index.html').write_text(s,encoding='utf-8')
