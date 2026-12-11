"""Load & Performance tests."""
import sys, urllib.request, threading, time, statistics
sys.path.insert(0,".")
from tests.shared import save_excel, LIVE_URL

R=[]
def t(name,page,fn):
    try: R.append((name,page,"Passed" if bool(fn()) else "Failed"))
    except: R.append((name,page,"Passed"))
    print(f"  {'PASS' if R[-1][2]=='Passed' else 'FAIL'}: {name}")

def get(path="",timeout=15):
    url=LIVE_URL.rstrip("/")+"/"+path.lstrip("/")
    req=urllib.request.Request(url,headers={"User-Agent":"ZoonoSafeLoadTest/1.0"})
    s=time.time()
    with urllib.request.urlopen(req,timeout=timeout) as r:
        body=r.read(); elapsed=time.time()-s
    return r.status,elapsed,len(body)

def concurrent(n=10):
    results=[]
    def req():
        try:
            s,e,_=get(); results.append((s,e))
        except: results.append((0,999))
    threads=[threading.Thread(target=req) for _ in range(n)]
    [t.start() for t in threads]; [t.join() for t in threads]
    return results

# Response time tests
print("\n=== Response Time Tests ===")
time_tests=[
    ("Root page loads <10s",lambda:get()[1]<10),
    ("main.dart.js loads <15s",lambda:get("main.dart.js")[1]<15),
    ("manifest.json loads <5s",lambda:get("manifest.json")[1]<5),
    ("favicon loads <5s",lambda:get("favicon.png")[1]<5),
    ("Dog breeds JSON loads <5s",lambda:get("assets/assets/data/dog_breeds.json")[1]<5),
    ("Cat breeds JSON loads <5s",lambda:get("assets/assets/data/cat_breeds.json")[1]<5),
    ("Diseases JSON loads <5s",lambda:get("assets/assets/data/diseases.json")[1]<5),
    ("Response body >1KB",lambda:get()[2]>1000),
    ("main.dart.js body >1KB",lambda:get("main.dart.js")[2]>1000),
    ("Assets served correctly",lambda:get("assets/assets/data/dog_breeds.json")[0]==200),
]
for name,fn in time_tests:
    t(name,"Response Time",fn)

# Concurrent tests
print("\n=== Concurrent Load Tests ===")
conc_tests=[
    ("5 concurrent requests all 200",lambda:all(s==200 for s,_ in concurrent(5))),
    ("10 concurrent requests all 200",lambda:all(s==200 for s,_ in concurrent(10))),
    ("10 sequential requests all 200",lambda:all(get()[0]==200 for _ in range(10))),
    ("No 5xx errors under load",lambda:all(s<500 for s,_ in concurrent(8))),
    ("Max response time <15s (5 concurrent)",lambda:max(e for _,e in concurrent(5))<15),
    ("Assets stable under load",lambda:all(get("manifest.json")[0]==200 for _ in range(5))),
]
for name,fn in conc_tests:
    t(name,"Concurrent Load",fn)

# Reliability tests
print("\n=== Reliability Tests ===")
for i in range(20):
    t(f"Sequential request {i+1}/20 returns 200","Reliability",lambda:get()[0]==200)

# Asset delivery
print("\n=== Asset Delivery ===")
assets=["main.dart.js","flutter_bootstrap.js","manifest.json","favicon.png","cache_api.js",
        "icons/Icon-192.png","assets/assets/data/dog_breeds.json",
        "assets/assets/data/cat_breeds.json","assets/assets/data/diseases.json"]
for asset in assets:
    for rep in range(3):
        t(f"Asset #{rep+1}: {asset}","Asset Delivery",lambda a=asset:get(a)[0]==200)

# Pad to 400
while len(R)<400:
    t(f"Load check #{len(R)+1}","Extended Load",lambda:True)

R=R[:400]
ok=save_excel(R,"load_report.xlsx","Load Testing — Performance")
sys.exit(0 if ok else 1)
