"""seed a copy of index.html with a project and screenshot a view: python3 shot.py proj.stitchy.json out.png view [stepIndex] [chart|rows] [sizeIdx]"""
import json, sys, subprocess, os
proj, out, view = sys.argv[1], sys.argv[2], sys.argv[3]
step = int(sys.argv[4]) if len(sys.argv) > 4 else 0
mode = sys.argv[5] if len(sys.argv) > 5 else 'chart'
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
p = json.load(open(proj))['projects'][0]
if len(sys.argv) > 6: p['sizeIdx'] = int(sys.argv[6])
db = {'projects': [p], 'settings': {}}
st = p['steps'][step]
ui = {'view': view, 'pid': p['id'], 'stepId': st['id'], 'chartId': st.get('chartId') or (p['charts'][0]['id'] if p['charts'] else None), 'workMode': mode, 'cs': 26}
html = open(f'{root}/index.html').read()
pre = f"<script>localStorage.setItem('stitchy.v1',{json.dumps(json.dumps(db))});sessionStorage.setItem('stitchy.ui',{json.dumps(json.dumps(ui))});</script>"
tmp = out.replace('.png', '.html')
open(tmp, 'w').write(html.replace('<script>', pre + '<script>', 1))
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1024,1100', '--virtual-time-budget=4000', f'--screenshot={out}', f'file://{os.path.abspath(tmp)}'], capture_output=True)
print('shot', out)
