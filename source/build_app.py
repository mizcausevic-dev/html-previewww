import base64,pathlib,sys
# python build_app.py manrope-latin-wght-normal.woff2  (from @fontsource-variable/manrope)
here=pathlib.Path(__file__).parent
font=base64.b64encode(pathlib.Path(sys.argv[1]).read_bytes()).decode()
(here.parent/'index.html').write_text((here/'app.src.html').read_text().replace('__FONT__',font),encoding='utf-8')
