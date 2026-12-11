from pathlib import Path
p=Path(__file__).parent
html=(p/'template.html').read_text(encoding='utf-8').replace('/* CORE */',(p/'core.js').read_text(encoding='utf-8')).replace('/* UI */',(p/'ui.js').read_text(encoding='utf-8'))
(p/'index.html').write_text(html,encoding='utf-8')
