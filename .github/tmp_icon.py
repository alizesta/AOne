import pathlib
from PIL import Image,ImageDraw
face=Image.open("ui/public/avatars/aone-light.jpg").convert("RGBA").crop((150,44,604,498)).resize((1024,1024),Image.LANCZOS)
mask=Image.new("L",(1024,1024),0); ImageDraw.Draw(mask).ellipse((8,8,1015,1015),fill=255)
face.putalpha(mask)
ImageDraw.Draw(face).ellipse((8,8,1015,1015),outline=(214,178,94,255),width=44)
icon=face.resize((256,256),Image.LANCZOS)
icon.save("assets/aone_icon.png",optimize=True)
sizes=[(n,n) for n in (16,24,32,48,64,128,256)]
for p in ("assets/aone_icon.ico","ui/src-tauri/icons/icon.ico"): icon.save(p,sizes=sizes)
c=pathlib.Path("ui/src/liquid.css")
c.write_text(c.read_text()+"""/* The performance recorder stays reachable with Ctrl+Alt+Shift+P; its button is hidden. */
.aone-app .aone-performance-trigger{display:none!important}
.aone-app .aone-perf-strip{height:0!important;margin:0!important;overflow:visible!important}
""")
