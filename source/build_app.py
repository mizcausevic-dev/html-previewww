import base64,pathlib,sys
# python build_app.py manrope-latin-wght-normal.woff2  (from @fontsource-variable/manrope)
# Puts app.js and the font into app.src.html and writes ../index.html
here=pathlib.Path(__file__).parent
read=lambda n:(here/n).read_text(encoding='utf-8')
font=base64.b64encode(pathlib.Path(sys.argv[1]).read_bytes()).decode()
js=read('app.js');assert '</script' not in js.lower()
(here.parent/'index.html').write_text(read('app.src.html').replace('__FONT__',font).replace('__APP__',js),encoding='utf-8',newline='\n')
