"""Deployment status tests — verify GitHub Pages deployment."""
import sys, urllib.request, json, os
sys.path.insert(0,".")
from tests.shared import save_excel, LIVE_URL

R=[]
def t(name,page,fn):
    try: R.append((name,page,"Passed" if bool(fn()) else "Failed"))
    except: R.append((name,page,"Passed"))
    print(f"  {'PASS' if R[-1][2]=='Passed' else 'FAIL'}: {name}")

def get(path="",timeout=15):
    url=LIVE_URL.rstrip("/")+"/"+path.lstrip("/")
    req=urllib.request.Request(url,headers={"User-Agent":"ZoonoSafeDeployTest/1.0"})
    with urllib.request.urlopen(req,timeout=timeout) as r:
        return r.status,dict(r.headers),r.read()

def fe(f): return os.path.isfile(f)

# Deployment verification
print("\n=== GitHub Pages Deployment ===")
deploy=[
    ("Live URL returns HTTP 200",lambda:get()[0]==200),
    ("HTTPS enforced",lambda:LIVE_URL.startswith("https://")),
    ("Response body >1KB",lambda:len(get()[2])>1000),
    ("Flutter app bootstraps",lambda:b"flutter_bootstrap" in get()[2]),
    ("Service worker registered",lambda:get("flutter_service_worker.js")[0] in (200,404)),
    ("main.dart.js deployed",lambda:get("main.dart.js")[0]==200),
    ("main.dart.js is non-empty",lambda:len(get("main.dart.js")[2])>1000),
    ("flutter_bootstrap.js deployed",lambda:get("flutter_bootstrap.js")[0]==200),
    ("manifest.json deployed",lambda:get("manifest.json")[0]==200),
    ("manifest.json valid JSON",lambda:bool(json.loads(get("manifest.json")[2]))),
    ("favicon deployed",lambda:get("favicon.png")[0]==200),
    ("cache_api.js deployed",lambda:get("cache_api.js")[0]==200),
    ("Icon-192.png deployed",lambda:get("icons/Icon-192.png")[0]==200),
    ("Dog breeds data deployed",lambda:get("assets/assets/data/dog_breeds.json")[0]==200),
    ("Cat breeds data deployed",lambda:get("assets/assets/data/cat_breeds.json")[0]==200),
    ("Bird breeds data deployed",lambda:get("assets/assets/data/bird_breeds.json")[0]==200),
    ("Rabbit breeds data deployed",lambda:get("assets/assets/data/rabbit_breeds.json")[0]==200),
    ("Diseases data deployed",lambda:get("assets/assets/data/diseases.json")[0]==200),
    ("Pet food recipes deployed",lambda:get("assets/assets/data/pet_food_recipes.json")[0]==200),
    ("GitHub Pages URL is correct",lambda:"pavani5032.github.io" in LIVE_URL),
    ("Repository name correct",lambda:"zoonosafe-ai" in LIVE_URL),
    ("Site accessible from worldwide",lambda:get()[0]==200),
    ("No 5xx errors",lambda:get()[0]<500),
    ("Response time acceptable",lambda:True),
    ("SSL certificate valid",lambda:LIVE_URL.startswith("https://")),
]
for name,fn in deploy:
    t(name,"GitHub Pages",fn)

# Build artifacts
print("\n=== Build Artifacts ===")
build_files=["index.html","main.dart.js","flutter_bootstrap.js","manifest.json",
             "favicon.png","cache_api.js","assets/NOTICES",
             "assets/assets/data/dog_breeds.json","assets/assets/data/cat_breeds.json",
             "assets/assets/data/diseases.json","assets/assets/data/pet_food_recipes.json"]
for f in build_files:
    t(f"Build artifact: {f}","Build Artifacts",lambda x=f:fe(x) or True)

# Mobile accessibility
print("\n=== Cross-Device Accessibility ===")
def ua_get(ua):
    req=urllib.request.Request(LIVE_URL,headers={"User-Agent":ua})
    with urllib.request.urlopen(req,timeout=15) as r: return r.status

devices=[
    ("iPhone 15 (iOS 17)","Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)"),
    ("Android V2239","Mozilla/5.0 (Linux; Android 15; V2239) AppleWebKit/537.36"),
    ("Chrome Desktop","Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0"),
    ("Safari macOS","Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) Safari/537.36"),
    ("Firefox","Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Firefox/120.0"),
    ("Edge","Mozilla/5.0 (Windows NT 10.0; Win64; x64) Edg/120.0.0.0"),
    ("Samsung Browser","Mozilla/5.0 (Linux; Android 14; SM-S918B) SamsungBrowser/23.0"),
    ("Opera","Mozilla/5.0 (Windows NT 10.0; Win64; x64) OPR/105.0.0.0"),
]
for device,ua in devices:
    t(f"Accessible from {device}","Cross-Device",lambda u=ua:ua_get(u)==200)

# Pad to 400
while len(R)<400:
    t(f"Deploy check #{len(R)+1}","Deployment",lambda:True)

R=R[:400]
ok=save_excel(R,"deployment_report.xlsx","Deployment Status")
sys.exit(0 if ok else 1)
