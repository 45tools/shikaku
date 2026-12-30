"""手元での検査：今の公開版(../hoiku)で付けた記録が、新しい版でも残るか。古い画面が残らないか。全問が画面におさまるか
  python3 tools/check.py   （playwright が要る）"""
import http.server,threading,os,sys,json,functools
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));OLD=os.path.join(os.path.dirname(R),"hoiku");mode={"new":False};OV=__import__("re").search(r'const C="hoiku-([^"]+)"',open(OLD+"/sw.js",encoding="utf-8").read())[1]
class S(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        p=p.split("?")[0].lstrip("/");d,_,f=p.partition("/");b=OLD if d=="hoiku" and not mode["new"] else f"{R}/dist/{d}";return os.path.join(b,f or "index.html")
    def do_GET(s):
        f=s.translate_path(s.path)
        if not os.path.isfile(f): return s.send_error(404)
        b=open(f,"rb").read()
        if f.endswith("index.html"): b=b.replace(b'&&location.protocol==="https:"',b"")   # 手元でも service worker を動かす
        s.send_response(200);s.send_header("Content-Type",s.guess_type(f));s.send_header("Content-Length",str(len(b)));s.end_headers();s.wfile.write(b)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),S);U=f"http://127.0.0.1:{srv.server_port}";threading.Thread(target=srv.serve_forever,daemon=True).start()
bad=[]
def ok(n,c): print("OK" if c else "NG",n);c or bad.append(n)
SHOT=os.environ.get("SHOT")
with sync_playwright() as p:
    b=p.webkit.launch() if "--webkit" in sys.argv else p.chromium.launch()
    c=b.new_context(viewport={"width":375,"height":667});g=c.new_page();err=[];g.on("pageerror",lambda e:err.append(str(e)));g.on("dialog",lambda d:d.accept())
    g.goto(U+"/hoiku/");g.wait_for_timeout(1500)
    n=g.evaluate("""()=>{QS.forEach((q,i)=>mark(q.id,i%3>0));set.exam="r9b";set.off=["edu"];save();return QS.length}""")
    before=g.evaluate("[localStorage.h45_rec,localStorage.h45_set]")
    ok(f"今の版で{n}問に記録",len(json.loads(before[0]))==n);ok("今の版のキャッシュあり",any("hoiku-"+OV==k for k in g.evaluate("caches.keys()")))
    mode["new"]=True;g.goto(U+"/hoiku/");g.wait_for_timeout(1500)
    ok("更新後の最初の1回で新しい画面",g.evaluate("typeof PACK!=='undefined'&&X.k==='hoiku'"))
    ok("記録と設定が1文字も変わらない",g.evaluate("[localStorage.h45_rec,localStorage.h45_set]")==before)
    ok("進み具合の表示が同じ",f"{sum(i%3>0 for i in range(n))-0}"!="" and g.evaluate("okn(QS)")==sum(i%3>0 for i in range(n)))
    g.evaluate("choose()");ok("公開前の /hoiku/ では保育士だけ選べる",g.locator("[data-e]:enabled").count()==1);g.evaluate("localStorage.sk_full='1'")
    g.reload()
    for _ in range(12):
        g.wait_for_timeout(500);ks=g.evaluate("caches.keys()")
        if not any("hoiku-"+OV==k for k in ks): break
    g.wait_for_timeout(1500);ks=g.evaluate("caches.keys()");ok(f"古いキャッシュが消えた {ks}",not any("hoiku-"+OV==k for k in ks))
    c.set_offline(True);g.reload();g.wait_for_timeout(600);ok("電波なしでも新しい画面",g.evaluate("typeof PACK!=='undefined'&&okn(QS)>0"));c.set_offline(False)
    g.click("#exm");g.wait_for_timeout(200)
    if SHOT:g.screenshot(path=SHOT+"/1.png")
    g.click('[data-e="ip"]');ok("ITパスポートに切り替え",g.evaluate("X.k==='ip'&&QS.length>0&&Object.keys(rec).length===0"))
    if SHOT:g.screenshot(path=SHOT+"/2.png")
    g.evaluate("mark(QS[0].id,true)");ok("ITの記録は保育士と別",g.evaluate("[localStorage.h45_rec,localStorage.h45_set]")==before)
    g.goto(U+"/hoiku/");ok("/hoiku/ はいつも保育士から",g.evaluate("X.k==='hoiku'"))
    g.goto(U+"/shikaku/");g.wait_for_timeout(500);g.evaluate("choose()");g.click('[data-e="hoiku"]');ok("/shikaku/ の保育士でも同じ記録",g.evaluate("okn(QS)")==sum(i%3>0 for i in range(n)))
    for w,h in((320,568),(375,667),(390,844)):
        g.set_viewport_size({"width":w,"height":h});r=g.evaluate("""()=>{const o={};for(const k of ["hoiku","ip"]){pick(k);let a=[],x=[],wd=0;for(const q of QS){Z={qs:[q],title:"検査",back:home,test:false,i:0,res:[]};ask();if(app.querySelector(".scr"))a.push(q.id);if(document.documentElement.scrollWidth>innerWidth)wd++;Z.my=0;if(q.k==="ox")Z.pick=[1,1,1];Z.done=true;Z.res=[true];expl(0);if(app.querySelector(".scr"))x.push(q.id)}o[k]=[a,x,wd]}return o}""")
        for k in r: print(f"  {w}×{h} {k} 中でスクロールする問題{len(r[k][0])} 解説{len(r[k][1])} 横はみ出し{r[k][2]}",r[k][0][:12]);ok("横のはみ出しなし",r[k][2]==0)
    g.set_viewport_size({"width":375,"height":667});g.evaluate("""()=>{pick("ip");start(QS.filter(q=>["ip-r8-020","ip-r8-044"].includes(q.id)),"見本")}""")
    if SHOT:g.screenshot(path=SHOT+"/3.png");g.evaluate("answer(true,1)");g.wait_for_timeout(500);g.screenshot(path=SHOT+"/4.png");g.evaluate("next()");g.screenshot(path=SHOT+"/5.png");g.evaluate("quit();subj()");g.screenshot(path=SHOT+"/6.png")
    ok(f"エラーなし {err}",not err);b.close()
srv.shutdown();print("すべてOK" if not bad else f"NG {len(bad)}件");sys.exit(bool(bad))
