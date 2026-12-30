"""DB・システムデザイン基礎コースの検査（公開はしない）：python3 tools/check_db.py  （playwright が要る。SHOT=画像の保存先）"""
import http.server,threading,os,sys,functools
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SHOT=os.environ.get("SHOT");bad=[]
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(S,directory=R+"/dist"));U=f"http://127.0.0.1:{srv.server_port}/shikaku/";threading.Thread(target=srv.serve_forever,daemon=True).start()
def ok(n,c): print("OK" if c else "NG",n,flush=True);c or bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,locale="ja-JP");g=c.new_page();g.set_default_timeout(5000);err=[];g.on("pageerror",lambda e:err.append(str(e)));g.on("dialog",lambda d:d.accept())
    shot=lambda n:SHOT and g.screenshot(path=f"{SHOT}/db{n}.png")
    g.goto(U+"?full=1");g.evaluate("localStorage.h45_rec='{\"x\":1}';localStorage.ip45_rec='{\"y\":1}'");shot(0);g.click('[data-e="db"]');ok("コースを選べる",g.evaluate("X.k==='db'&&TERMS.length===108&&QS.length===156"));shot(1)
    g.click("#go");shot(2);n=g.evaluate("tsOf('t11').length")
    for i in range(n): g.click("#again" if i==1 else "#got")
    ok("カードの最後でまとめ","5 / 6" in g.inner_text(".score").replace("\n"," "));g.click("#qz")
    ok("テーマのクイズが9問",g.evaluate("Z.qs.length")==9)
    for i in range(9):
        q=g.evaluate("Z.q.k");k=g.evaluate("Z.ch.findIndex(x=>x.ok)")
        if i==0:k=(k+1)%4
        if q=="case" and SHOT and not os.path.exists(SHOT+"/db3.png"): shot(3)
        g.click(f'[data-c="{k}"]')
        if i==0: ok("解説の裏に用語カード",(g.click("#pg"),g.locator(".tc").count())[1]==1);shot(4);g.click("#pg")
        g.click("#next")
    ok("8問正解","8 / 9" in g.inner_text(".score").replace("\n"," "));g.click("#bk");shot(5);ok("進み具合 13/15=86%",g.evaluate("apct('t11')")==86)
    g.evaluate("home()");ok("現在地が2番に進む",g.evaluate("cur().k")=="t12" and "2" in g.inner_text("#map b"));shot(6)
    g.click('[data-n="subj"]');shot(7);ok("1番がクリア",g.locator(".st.dn").count()==1);g.click('[data-r="p2"]');ok("Phase 2 は7テーマ",g.locator(".st").count()==7);shot(8);g.click('[data-r="step"]');shot(9);g.click('[data-c="saa"]');ok("資格で絞れる",g.evaluate("set.tag==='saa'&&act().every(q=>q.t.includes('saa'))&&act().length===71"));shot(10)
    g.click("#ten");ok("絞ったクイズは全部そのタグ",g.evaluate("Z.qs.every(q=>q.t.includes('saa'))"));g.click("#quit")
    g.click('[data-n="life"]');g.click('[data-g=""]');g.fill("#sr","ロック");ok("用語をさがせる",g.locator("#gl button").count()>=4);shot(11);g.fill("#sr","");g.click('[data-f="2"]');ok("復習したい用語だけ",g.locator("#gl button").count()==1)
    st=g.evaluate("[localStorage.db45_rec,localStorage.db45_set]");g.reload();g.evaluate("pick('db');home()");ok("開き直しても記録が残る",g.evaluate("[localStorage.db45_rec,localStorage.db45_set]")==st and g.evaluate("X.k==='db'&&Object.keys(set.cards).length===6"))
    with g.expect_download() as d: g.evaluate("cfg(2)");g.click("#out")
    f=d.value.path();g.click("#del");ok("記録を消せる",g.evaluate("Object.keys(set.cards).length+Object.keys(rec).length")==0);g.evaluate("cfg(2)");g.set_input_files("#fl",f);g.wait_for_timeout(300);ok("書き出しから戻せる",g.evaluate("Object.keys(set.cards).length===6&&okn(QS)===8"))
    ok("ほかの試験の記録に触らない",g.evaluate("localStorage.h45_rec==='{\"x\":1}'&&localStorage.ip45_rec==='{\"y\":1}'"));g.click('[data-n="log"]') if g.locator('[data-n="log"]').count() else g.evaluate("log()");shot(12)
    g.evaluate("TERMS.forEach(x=>set.cards[x.id]=1);QS.forEach(q=>mark(q.id,true));home()");ok("全部終えると100%",g.evaluate("!cur()&&dp(TERMS,QS)===100"));g.evaluate("rec={};set.cards={};set.tag='';save()")
    for w,h in((320,568),(375,667),(390,844),(1024,768)):
        g.set_viewport_size({"width":w,"height":h});r=g.evaluate("""()=>{const o={wide:[],cut:[],scr:[],min:99};const t=n=>{if(document.documentElement.scrollWidth>innerWidth)o.wide.push(n);const N=app.querySelector('.nav'),B=(N?N.getBoundingClientRect().top:innerHeight)+1;for(const e of app.querySelectorAll('.body button,.body .st b,.body .now,.body .card')){if(e.closest('.gl,.tl2'))continue;const q=e.getBoundingClientRect();if(q.bottom>B||e.scrollHeight>e.clientHeight+2&&getComputedStyle(e).display!=='inline'||e.scrollWidth>e.clientWidth+1)o.cut.push(n+':'+e.innerText.slice(0,14))}
          const f=app.querySelector('.fit');if(f){o.min=Math.min(o.min,parseFloat(f.style.fontSize));if(f.classList.contains('scr'))o.scr.push(n)}};
          choose();t('選ぶ');pick('db');for(const T of ['','fe','saa','db']){set.tag=T;home();t('ホーム'+T);for(const r of ['p1','p2','step']){road(r);t('道のり'+r+T)}gloss();t('用語'+T);log();t('記録'+T);for(const a of AREAS)if(has(a)){theme(a.k);t('テーマ'+a.k+T);deckEnd(a.k);t('まとめ'+a.k)}}
          set.tag='';for(let i=0;i<TERMS.length;i++){cards(TERMS,i,home,'デッドロックなどのロック');t('札'+TERMS[i].id)}
          for(const q of QS){Z={qs:[q],title:'検査',back:home,test:false,i:0,res:[]};ask();t('問'+q.id);Z.my=1;Z.done=true;Z.res=[false];expl(0);t('解'+q.id);expl(1);t('裏'+q.id)}Z=null;return o}""")
        print(f"  {w}×{h} いちばん小さい文字 {r['min']}px 中でスクロール {len(r['scr'])}",r["scr"][:6]);ok(f"{w}×{h} 横はみ出し・切れなし {r['wide'][:3]} {len(r['cut'])} {r['cut'][:6]}",not r["wide"] and not r["cut"])
    # ITと保育士の画面
    g.set_viewport_size({"width":390,"height":844});g.evaluate("pick('ip');home()");shot(13);g.evaluate("QS.forEach((q,i)=>{if(i%3)mark(q.id,true)});home()");shot(14);g.evaluate("start(QS.filter(q=>q.id==='ip-r8-020'),'見本')");shot(15);g.evaluate("quit();subj()");shot(16);g.evaluate("pick('hoiku');home()");shot(17);ok("保育士は元の色",g.evaluate("getComputedStyle(document.body).backgroundColor")=="rgb(243, 247, 244)")
    g.emulate_media(color_scheme="dark");g.evaluate("pick('db');home()");shot(18);g.evaluate("pick('ip');home()");shot(19);g.emulate_media(color_scheme="light")
    for w,h in((320,568),(375,667)):
        g.set_viewport_size({"width":w,"height":h});g.evaluate("pick('ip');home()");shot(f"ip{w}");g.evaluate("pick('db');home()");shot(f"db{w}")
    # 公開日と先行表示
    def at(t,n,path=""):
        c2=b.new_context(viewport={"width":390,"height":844});h=c2.new_page();h.on("pageerror",lambda e:err.append(str(e)));h.on("dialog",lambda d:d.accept());h.clock.set_fixed_time(t);h.goto(U+path);r=h.locator("[data-e]:enabled").count();ok(f"{t} に選べる試験 {r}",r==n);return h
    h=at("2026-12-28T12:00:00+09:00",0);ok("公開前は案内だけ","1月6日 20:00 に公開します" in h.inner_text("#app"));SHOT and h.screenshot(path=SHOT+"/dbn1.png")
    at("2027-01-06T19:59:00+09:00",0);at("2027-01-06T20:00:01+09:00",1);at("2027-02-03T19:59:00+09:00",1);h2=at("2027-02-03T20:00:01+09:00",2);SHOT and h2.screenshot(path=SHOT+"/dbn2.png");at("2027-02-10T19:59:00+09:00",2);at("2027-02-10T20:00:01+09:00",3)
    def tap():
        with h.expect_navigation():
            for _ in range(5): h.click("#ver")
    tap();ok("5回タップで全部使える",h.locator("[data-e]:enabled").count()==3);h.click('[data-e="db"]');h.evaluate("set.cards.table=1;save()");h.reload();ok("開き直すと一覧から",h.locator(".ap").count()==5);h.click('[data-e="db"]');ok("DBの記録が残る",h.evaluate("X.k==='db'&&set.cards.table===1"));SHOT and h.screenshot(path=SHOT+"/dbn3.png")
    h.evaluate("cfg(2)");tap();ok("もう5回でもどる",h.locator("[data-e]").count()==0);tap();h.click('[data-e="db"]') if h.locator("[data-e]").count() else None;ok("記録は残る",h.evaluate("set.cards.table")==1)
    L=g.evaluate("QS.filter(q=>q.k==='case').map(q=>q.o.map(x=>x.length))");print("  正解がいちばん長い場面問題",sum(x[0]>max(x[1:]) for x in L),"/",len(L))
    ok(f"エラーなし {err[:2]}",not err);b.close()
print("すべてOK" if not bad else f"NG {len(bad)}件",flush=True);os._exit(bool(bad))
