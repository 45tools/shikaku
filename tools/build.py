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
# DB・システムデザイン基礎：src/db/*.txt（@テーマ #用語 ?場面問題）。用語の4択は、用語の「一言まとめ」から作る。用語とテーマの英字名は学習記録と結び付くので公開後に変えない
AR2=[];TM=[];Q2=[];cnt={};TG=lambda t:[dict(f="fe",s="saa",d="db")[c] for c in t]
for f in("p1","p2"):
    for l in rd(f"{R}/src/db/{f}.txt").strip().split("\n"):
        c=l[1:].split("|")
        if l[0]=="@": AR2.append(dict(k="t"+c[0],su=c[1],n=c[2],d=c[3]))
        elif l[0]=="#": TM.append(dict(id=c[0],a=AR2[-1]["k"],n=c[1],y=c[2],t=TG(c[3]),x=c[4].split(","),b=[]))
        elif l[0]=="?":
            a=AR2[-1]["k"];cnt[a]=cnt.get(a,0)+1
            if len(c)!=8: NG.append(f"db {a} 場面問題の欄の数 {l[:30]}");continue
            Q2.append(dict(id=f"db-c-{a}-{cnt[a]}",su=AR2[-1]["su"],a=a,k="case",t=TG(c[0]),c=c[1],s=c[2],o=c[3:7],ans=0,e=c[7]))
        else: TM[-1]["b"].append(l)
B2={x["id"]:x for x in TM};q1=[]
for x in TM:
    if len(x["b"])!=3: NG.append(f"db {x['id']} 説明が3つない");continue
    x["s"],x["m"],x["w"]=x.pop("b");d=x.pop("x")
    if x["n"] in x["s"]: NG.append(f"db {x['id']} 答えが問題文に出ている")
    if len(set(d))!=3 or x["id"] in d or any(k not in B2 or B2[k]["a"]!=x["a"] for k in d): NG.append(f"db {x['id']} まちがいの選択肢 {d}");continue
    for k,n in(("s",48),("m",60),("w",80)):
        if len(x[k])>n: NG.append(f"db {x['id']} {k} が長い {len(x[k])}")
    q1.append(dict(id="db-t-"+x["id"],su="p"+x["a"][1],a=x["a"],k="term",t=x["t"],c=x["id"],s=f"次の説明に合う用語は？\n「{x['s']}」",o=[x["n"]]+[B2[k]["n"] for k in d],ans=0,e="たとえると… "+x["m"]))
if len(B2)!=len(TM): NG.append("db 用語の名前が重複")
for q in Q2:
    if q["c"] not in B2 or B2[q["c"]]["a"]!=q["a"]: NG.append(q["id"]+" 用語 "+q["c"])
    if len(set(q["o"]))!=4: NG.append(q["id"]+" 選択肢")
Q2=q1+Q2
if NG: sys.exit("\n".join(NG))
wr(R+"/packs/db.js","PACK.db={SUBJ:"+J([dict(k="p1",n="実務DB基礎",p=100),dict(k="p2",n="大規模システム設計",p=100)])+",THEME:{},AREAS:"+J(AR2)+",TERMS:"+J(TM)+",QS:"+J(Q2)+"};\n")
h=rd(H+"/questions.js");nm=re.findall(r"^const (\w+)=",h,flags=re.M);assert nm==["SUBJ","THEME","AREAS","QS"],nm
wr(R+"/packs/hoiku.js","PACK.hoiku=(()=>{\n"+h+"return{SUBJ,THEME,AREAS,QS}})();\n")
html=rd(R+"/index.html");ver=re.search(r'APP_VER="([^"]+)"',html)[1];sw=rd(H+"/sw.js")
ICO=["icon-180.png","icon-192.png","icon-512.png"];FILES=["./","index.html","packs/hoiku.js","packs/ip.js","packs/db.js","manifest.json"]+ICO
def out(d,start,name,short,title):
    D=f"{R}/dist/{d}";shutil.rmtree(D,ignore_errors=True)
    t=html.replace('data-start=""',f'data-start="{start}"').replace("tools.github.io/shikaku/",f"tools.github.io/{d}/");t=re.sub(r"<title>.*?</title>",f"<title>{title}</title>",t);
    if d=="hoiku": t=t.replace(re.search(r"<meta name=.description.*?>",t)[0],re.search(r"<meta name=.description.*?>",rd(H+"/index.html"))[0]).replace('content="45 Shikaku｜資格試験の勉強アプリ"','content="45 Hoiku｜保育士試験（筆記）の勉強アプリ"').replace('web-app-title" content="45 Shikaku"','web-app-title" content="45 Hoiku"')
    wr(D+"/index.html",t)
    for p in("hoiku","ip","db"): wr(f"{D}/packs/{p}.js",rd(f"{R}/packs/{p}.js"))
    for i in ICO: shutil.copy(f"{H if d=='hoiku' else R}/{i}",f"{D}/{i}")
    m=json.loads(rd(H+"/manifest.json"));m["name"],m["short_name"]=name,short;m.update({} if d=="hoiku" else dict(background_color="#F3F4F7",theme_color="#F3F4F7"));wr(D+"/manifest.json",json.dumps(m,ensure_ascii=False,indent=1))
    s=re.sub(r'const C="[^"]+"',f'const C="{d}-{ver}"',sw);s=re.sub(r"const FILES=\[.*?\]","const FILES="+J(FILES),s).replace('startsWith("hoiku-")',f'startsWith("{d}-")')
    # 前の版が消えたあとに書き戻すことがあるので、開くたびに古い保存を消し、電波がないときは自分の保存だけを使う
    n0=s;s=s.replace('caches.match(key).then','caches.open(C).then(c=>c.match(key)).then').replace('const r=e.request;',f'const r=e.request;if(r.mode==="navigate")e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(x=>x.startsWith("{d}-")&&x!==C).map(x=>caches.delete(x)))));').replace('caches.match(new URL("index.html",self.registration.scope).href)','caches.open(C).then(c=>c.match(new URL("index.html",self.registration.scope).href))');assert s.count("caches.match(")==0 and s!=n0
    wr(D+"/sw.js",s)
out("shikaku","","45 Shikaku 資格試験の勉強","45 Shikaku","45 Shikaku｜資格試験の勉強アプリ・無料")
# このフォルダの直下を、そのまま https://45tools.github.io/shikaku/ として公開する
assert rd(R+"/dist/shikaku/index.html")==html
for f in("sw.js","manifest.json"): shutil.copy(f"{R}/dist/shikaku/{f}",f"{R}/{f}")
out("hoiku","hoiku","45 Hoiku 保育士試験の勉強","45 Hoiku","45 Hoiku｜保育士試験（筆記）の勉強アプリ・無料")
print("OK",ver,"IT",len(QS),{n:sum(q["su"]==k for q in QS) for k,n in SUBJ})
print("DB 用語",len(TM),"クイズ",len(Q2),{t:(sum(t in x["t"] for x in TM),sum(t in q["t"] for q in Q2)) for t in("fe","saa","db")})
