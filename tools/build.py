"""packs/*.js と、公開用の dist/shikaku・dist/hoiku を書き出す（公開はしない）
  python3 tools/build.py [IPAの解答例テキスト] [読み取りテキスト]
・保育士：../hoiku/questions.js をそのまま取り込む（問題IDは学習記録と結び付くので変えない）
・ITパスポート：src/ip/*.txt。正解は src/ip/key.json（IPAの解答例）から入れ、文は読み取りテキストと見比べる"""
import re,json,sys,os,difflib,unicodedata,shutil,subprocess
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));H=os.path.join(os.path.dirname(R),"hoiku")
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(",",":"));NG=[]
rd=lambda p:open(p,encoding="utf-8").read()
def wr(p,s): os.makedirs(os.path.dirname(p),exist_ok=True);open(p,"w",encoding="utf-8").write(s)
if len(sys.argv)>1:
    k={int(a):b for a,b in re.findall(r"問\s*(\d+)\s+([アイウエ])",rd(sys.argv[1]))};assert len(k)==100;wr(R+"/src/ip/key.json",J({"r8":k,"sample":{1:"ア",2:"イ",3:"ウ",4:"イ"}}))
KEY=json.loads(rd(R+"/src/ip/key.json"))
SUBJ=[("biz","ビジネス"),("tec","テクノロジ"),("sec","セキュリティ・倫理")]
AREAS=[("biz1","経営戦略・DX"),("biz2","ビジネスモデル・広告"),("biz3","サービスとプロジェクト"),("biz4","マインド・デザイン"),("biz5","データとAIの活用"),("biz6","組織・会計・監査"),("tec1","デジタルサービス"),("tec2","機器とIoT"),("tec3","ネットワーク"),("tec4","データベース"),("tec5","AI技術"),("sec1","脅威と攻撃"),("sec2","情報セキュリティ管理"),("sec3","セキュリティ対策"),("sec4","情報倫理・AI倫理"),("sec5","法律")]
SRC={"r8":"出典：令和8年度 ITパスポート試験 公開問題 問{}","sample":"出典：ITパスポート試験 サンプル問題（2027年4月からの新試験）問{}"}
QS=[];ocr=None
nz=lambda s:re.sub(r"[\s，、。,.・ーー\-－]","",unicodedata.normalize("NFKC",s))
if len(sys.argv)>2: ocr=nz(re.sub(r"@@.*|^-.*-$","",rd(sys.argv[2]),flags=re.M))
for f in("r8","sample"):
    for b in re.split(r"^#",rd(f"{R}/src/ip/{f}.txt"),flags=re.M)[1:]:
        L=b.strip().split("\n");m=re.match(r"(\d+)(\*?) (\w+)$",L[0]);n,alt,a=int(m[1]),m[2],m[3];id=f"ip-{f}-{n:03d}"
        s="\n".join(x for x in L[1:] if x[:2] not in("- ","= "));o=[x[2:] for x in L if x[:2]=="- "];e=[x[2:] for x in L if x[:2]=="= "]
        if len(o)!=4 or len(set(o))!=4 or len(e)!=1: NG.append(id+" 選択肢か解説の数")
        if a not in dict(AREAS): NG.append(id+" 分野 "+a)
        if len(e[0])>135: NG.append(f"{id} 解説が長い {len(e[0])}")
        if ocr and f=="r8":
            for t in s.split("\n")+o:
                t=nz(t)
                if len(t)<14: continue
                p=max((ocr.find(t[i:i+6])-i for i in range(0,len(t)-6,3) if t[i:i+6] in ocr),default=-1,key=lambda p:difflib.SequenceMatcher(None,t,ocr[max(p,0):max(p,0)+len(t)]).ratio())
                r=difflib.SequenceMatcher(None,t,ocr[max(p,0):max(p,0)+len(t)]).ratio()
                if r<.93: print(f"見比べ {id} {r:.2f}\n  書いた文 {t}\n  読み取り {ocr[max(p,0):max(p,0)+len(t)]}")
        QS.append(dict(id=id,su=a[:3],a=a,k="kako",s=s,o=o,ans="アイウエ".index(KEY[f][str(n)]),e=e[0],src=SRC[f].format(n)+("（表や図の形を文に直して掲載）" if alt else "")))
if len({q["id"] for q in QS})!=len(QS): NG.append("番号が重複")
if NG: sys.exit("\n".join(NG))
wr(R+"/packs/ip.js","PACK.ip={SUBJ:"+J([dict(k=k,n=n,p=100) for k,n in SUBJ])+",THEME:{},AREAS:"+J([dict(k=k,n=n,su=k[:3]) for k,n in AREAS])+",QS:"+J(QS)+"};\n")
h=rd(H+"/questions.js");nm=re.findall(r"^const (\w+)=",h,flags=re.M);assert nm==["SUBJ","THEME","AREAS","QS"],nm
wr(R+"/packs/hoiku.js","PACK.hoiku=(()=>{\n"+h+"return{SUBJ,THEME,AREAS,QS}})();\n")
html=rd(R+"/index.html");ver=re.search(r'APP_VER="([^"]+)"',html)[1];sw=rd(H+"/sw.js")
ICO=["icon-180.png","icon-192.png","icon-512.png"];FILES=["./","index.html","packs/hoiku.js","packs/ip.js","manifest.json"]+ICO
def out(d,start,name,short,title):
    D=f"{R}/dist/{d}";shutil.rmtree(D,ignore_errors=True)
    t=html.replace('data-start=""',f'data-start="{start}"').replace("tools.github.io/shikaku/",f"tools.github.io/{d}/");t=re.sub(r"<title>.*?</title>",f"<title>{title}</title>",t);
    if d=="hoiku": t=t.replace(re.search(r"<meta name=.description.*?>",t)[0],re.search(r"<meta name=.description.*?>",rd(H+"/index.html"))[0]).replace('content="45 Shikaku｜資格試験の勉強アプリ"','content="45 Hoiku｜保育士試験（筆記）の勉強アプリ"').replace('web-app-title" content="45 Shikaku"','web-app-title" content="45 Hoiku"')
    wr(D+"/index.html",t)
    for p in("hoiku","ip"): wr(f"{D}/packs/{p}.js",rd(f"{R}/packs/{p}.js"))
    for i in ICO: shutil.copy(f"{H}/{i}",f"{D}/{i}")
    m=json.loads(rd(H+"/manifest.json"));m["name"],m["short_name"]=name,short;wr(D+"/manifest.json",json.dumps(m,ensure_ascii=False,indent=1))
    s=re.sub(r'const C="[^"]+"',f'const C="{d}-{ver}"',sw);s=re.sub(r"const FILES=\[.*?\]","const FILES="+J(FILES),s).replace('startsWith("hoiku-")',f'startsWith("{d}-")')
    # 前の版が消えたあとに書き戻すことがあるので、開くたびに古い保存を消し、電波がないときは自分の保存だけを使う
    n0=s;s=s.replace('caches.match(key).then','caches.open(C).then(c=>c.match(key)).then').replace('const r=e.request;',f'const r=e.request;if(r.mode==="navigate")e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(x=>x.startsWith("{d}-")&&x!==C).map(x=>caches.delete(x)))));').replace('caches.match(new URL("index.html",self.registration.scope).href)','caches.open(C).then(c=>c.match(new URL("index.html",self.registration.scope).href))');assert s.count("caches.match(")==0 and s!=n0
    wr(D+"/sw.js",s)
out("shikaku","","45 Shikaku 資格試験の勉強","45 Shikaku","45 Shikaku｜資格試験の勉強アプリ・無料")
out("hoiku","hoiku","45 Hoiku 保育士試験の勉強","45 Hoiku","45 Hoiku｜保育士試験（筆記）の勉強アプリ・無料")
print("OK",ver,"IT",len(QS),{n:sum(q["su"]==k for q in QS) for k,n in SUBJ})
