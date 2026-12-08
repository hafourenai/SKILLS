import argparse, base64, os, sys, time, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright
ap=argparse.ArgumentParser(); ap.add_argument('--out',default='proj/frames'); ap.add_argument('--w',type=int,default=1280); ap.add_argument('--h',type=int,default=648)
ap.add_argument('--fps',type=int,default=24); ap.add_argument('--dur',type=float,default=22.488)
ap.add_argument('--start',type=int,default=1); ap.add_argument('--end',type=int,default=0); ap.add_argument('--times',type=float,nargs='*'); ap.add_argument('--tag',default='f')
a=ap.parse_args(); os.makedirs(a.out,exist_ok=True)
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=os.path.dirname(os.path.abspath(__file__)))
H.log_message=lambda *x:None
srv=socketserver.TCPServer(('127.0.0.1',0),H); port=srv.server_address[1]; threading.Thread(target=srv.serve_forever,daemon=True).start()
n=int(round(a.dur*a.fps)); end=a.end or n
jobs=[(f"{a.tag}_{int(t*100):05d}.png",t) for t in a.times] if a.times else [(f"f_{i:04d}.png",(i-1)/a.fps) for i in range(a.start,end+1)]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={'width':a.w,'height':a.h}); pg.on('console',lambda m: print('console:',m.text) if m.type in('error','warning') else None)
    pg.on('pageerror',lambda e: print('PAGEERROR',e))
    pg.goto(f'http://127.0.0.1:{port}/index.html?w={a.w}&h={a.h}'); pg.wait_for_function('window.ready===true',timeout=180000)
    t0=time.time(); done=0
    for name,t in jobs:
        path=os.path.join(a.out,name)
        if os.path.exists(path): continue
        d=pg.evaluate('t=>window.renderFrame(t)',t); open(path,'wb').write(base64.b64decode(d.split(',')[1])); done+=1
        if done%10==0 or a.times: print(f'{name} t={t:.2f} avg {(time.time()-t0)/done:.2f}s/frame',flush=True)
    b.close()
print('RENDER_DONE')
