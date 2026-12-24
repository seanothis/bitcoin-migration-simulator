"""Builds the single-file page: python3 build.py"""
import base64,os
here=os.path.dirname(os.path.abspath(__file__)); rd=lambda f:open(os.path.join(here,f),encoding='utf-8').read()
b=lambda f:base64.b64encode(open(os.path.join(here,'fonts',f),'rb').read()).decode()
fonts=f"@font-face{{font-family:Inter;font-weight:100 900;font-display:swap;src:url(data:font/woff2;base64,{b('inter.woff2')}) format('woff2')}}\n@font-face{{font-family:Spectral;font-weight:500;font-display:swap;src:url(data:font/woff2;base64,{b('spectral.woff2')}) format('woff2')}}"
esc=lambda t:t.replace('&','&amp;').replace('<','&lt;').strip()
notes=''.join(f'<pre class="note">{esc(rd(f))}</pre>' for f in('LICENSE','fonts/OFL-Inter.txt','fonts/OFL-Spectral.txt'))
h=rd('shell.html').replace('@@NOTICES@@',notes).replace('@@FONTS@@',fonts).replace('@@SCRIPTS@@','<script id="model">\n'+rd('model.js')+'</script>\n<script id="state">\n'+rd('state.js')+'</script>\n<script id="checks-code">\n'+rd('checks.js')+'</script>\n<script>\n'+rd('ui.js')+'</script>')
open(os.path.join(here,'index.html'),'w',encoding='utf-8').write(h); print(len(h),'characters')
