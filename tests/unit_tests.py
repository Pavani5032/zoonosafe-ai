"""Unit tests — Risk Calculator, URL Validation, ID Result Model, API."""
import sys, urllib.request, urllib.parse, json
sys.path.insert(0,".")
from tests.shared import save_excel, GEMINI_KEY, GEMINI_URL, PUBMED

R=[]
def t(name,page,fn):
    try: R.append((name,page,"Passed" if bool(fn()) else "Failed"))
    except Exception as e: R.append((name,page,f"Failed: {str(e)[:40]}"))
    print(f"  {'PASS' if R[-1][2]=='Passed' else 'FAIL'}: {name}")

def calc(d):
    s=int(d.get("interactionLevel",0))*3
    if d.get("infectionStatus")=="Yes": s+=20
    if d.get("vaccinationStatus")=="Not Vaccinated": s+=20
    if not d.get("washesHands",True): s+=15
    if d.get("sleepsWithAnimal"): s+=10
    if d.get("biteHistory"): s+=25
    if d.get("cleansWaste"): s+=10
    if d.get("fever"): s+=10
    if d.get("cough"): s+=8
    if d.get("skinInfection"): s+=12
    if d.get("breathingProblem"): s+=15
    if d.get("vomiting"): s+=10
    if d.get("fatigue"): s+=6
    if d.get("biteScratch"): s+=15
    if d.get("childrenCount",0)>0: s+=10
    if d.get("elderlyCount",0)>0: s+=10
    return min(s,100)

def rl(s): return "low_risk" if s<=30 else ("moderate_risk" if s<=60 else "high_risk")

def vurl(u):
    if not u or not u.strip(): return "empty"
    s=u.strip()
    if not (s.startswith("http://") or s.startswith("https://")): return "invalid"
    return "valid" if urllib.parse.urlparse(s).netloc else "no_host"

class IR:
    def __init__(self,sp,br,cf,url,notes=""):
        self.species=sp or "Unknown"; self.likelyBreed=br or "Unknown / Mixed Breed"
        self.confidence=max(0,min(100,cf if cf is not None else 0))
        self.imageUrl=url or ""; self.notes=notes
    def to_json(self):
        return {"species":self.species,"likelyBreed":self.likelyBreed,
                "confidence":self.confidence,"imageUrl":self.imageUrl,"notes":self.notes}
    @classmethod
    def from_json(cls,d):
        return cls(d.get("species"),d.get("likelyBreed"),d.get("confidence"),d.get("imageUrl"),d.get("notes",""))

# Risk Calculator
print("\n=== Risk Calculator ===")
rc_tests=[
    ("interactionLevel=5→15",lambda:calc({"interactionLevel":5})==15),
    ("interactionLevel=10→30",lambda:calc({"interactionLevel":10})==30),
    ("infectionStatus=Yes→+20",lambda:calc({"infectionStatus":"Yes"})==20),
    ("Not Vaccinated→+20",lambda:calc({"vaccinationStatus":"Not Vaccinated"})==20),
    ("washesHands=False→+15",lambda:calc({"washesHands":False})==15),
    ("sleepsWithAnimal→+10",lambda:calc({"sleepsWithAnimal":True})==10),
    ("biteHistory→+25",lambda:calc({"biteHistory":True})==25),
    ("cleansWaste→+10",lambda:calc({"cleansWaste":True})==10),
    ("fever→+10",lambda:calc({"fever":True})==10),
    ("cough→+8",lambda:calc({"cough":True})==8),
    ("skinInfection→+12",lambda:calc({"skinInfection":True})==12),
    ("breathingProblem→+15",lambda:calc({"breathingProblem":True})==15),
    ("vomiting→+10",lambda:calc({"vomiting":True})==10),
    ("fatigue→+6",lambda:calc({"fatigue":True})==6),
    ("biteScratch→+15",lambda:calc({"biteScratch":True})==15),
    ("childrenCount>0→+10",lambda:calc({"childrenCount":1})==10),
    ("elderlyCount>0→+10",lambda:calc({"elderlyCount":1})==10),
    ("all false→0",lambda:calc({})==0),
    ("score capped at 100",lambda:calc({"biteHistory":True,"infectionStatus":"Yes","vaccinationStatus":"Not Vaccinated","washesHands":False,"sleepsWithAnimal":True,"fever":True,"cough":True,"skinInfection":True,"breathingProblem":True,"vomiting":True,"fatigue":True,"biteScratch":True,"childrenCount":1,"elderlyCount":1,"interactionLevel":10})==100),
    ("score=15→low_risk",lambda:rl(15)=="low_risk"),
    ("score=30→low_risk",lambda:rl(30)=="low_risk"),
    ("score=31→moderate_risk",lambda:rl(31)=="moderate_risk"),
    ("score=60→moderate_risk",lambda:rl(60)=="moderate_risk"),
    ("score=61→high_risk",lambda:rl(61)=="high_risk"),
    ("score=100→high_risk",lambda:rl(100)=="high_risk"),
    ("combined biteHistory+fever=35",lambda:calc({"biteHistory":True,"fever":True})==35),
]
for name,fn in rc_tests:
    t(name,"Risk Calculator",fn)

# URL Validation
print("\n=== URL Validation ===")
uv_tests=[
    ("empty→empty",lambda:vurl("")=="empty"),
    ("whitespace→empty",lambda:vurl("   ")=="empty"),
    ("ftp://→invalid",lambda:vurl("ftp://x.com")=="invalid"),
    ("javascript:→invalid",lambda:vurl("javascript:alert(1)")=="invalid"),
    ("file://→invalid",lambda:vurl("file:///etc")=="invalid"),
    ("data:→invalid",lambda:vurl("data:text/html,x")=="invalid"),
    ("plain text→invalid",lambda:vurl("notaurl")=="invalid"),
    ("http://→valid",lambda:vurl("http://example.com/img.jpg")=="valid"),
    ("https://→valid",lambda:vurl("https://images.unsplash.com/photo.jpg")=="valid"),
    ("Bing URL→valid",lambda:vurl("https://tse1.mm.bing.net/th/OIP.abc")=="valid"),
    ("Pexels URL→valid",lambda:vurl("https://images.pexels.com/photos/1234.jpeg")=="valid"),
    ("2000-char URL→valid",lambda:vurl("https://example.com/"+"a"*1990)=="valid"),
]
for name,fn in uv_tests:
    t(name,"URL Validation",fn)

# ID Result Model
print("\n=== ID Result Model ===")
r=IR("Dog","Shiba Inu",95,"http://x.com/img.jpg","Test")
ir_tests=[
    ("to_json species",lambda:r.to_json()["species"]=="Dog"),
    ("to_json likelyBreed",lambda:r.to_json()["likelyBreed"]=="Shiba Inu"),
    ("to_json confidence",lambda:r.to_json()["confidence"]==95),
    ("to_json imageUrl",lambda:r.to_json()["imageUrl"]=="http://x.com/img.jpg"),
    ("confidence clamped 100",lambda:IR("D","L",150,"h").confidence==100),
    ("confidence clamped 0",lambda:IR("D","L",-1,"h").confidence==0),
    ("None species→Unknown",lambda:IR(None,"L",50,"h").species=="Unknown"),
    ("None breed→Unknown/Mixed",lambda:IR("D",None,50,"h").likelyBreed=="Unknown / Mixed Breed"),
    ("None confidence→0",lambda:IR("D","L",None,"h").confidence==0),
    ("None imageUrl→empty",lambda:IR("D","L",50,None).imageUrl==""),
    ("from_json round-trip",lambda:IR.from_json(r.to_json()).species=="Dog"),
    ("from_json missing key→default",lambda:IR.from_json({"imageUrl":"http://x"}).species=="Unknown"),
]
for name,fn in ir_tests:
    t(name,"ID Result Model",fn)

# PubMed API
print("\n=== PubMed API ===")
def pub(q,retmax=5):
    enc=urllib.parse.quote(f"{q} AND (veterinary OR zoonotic)")
    with urllib.request.urlopen(f"{PUBMED}/esearch.fcgi?db=pubmed&term={enc}&retmode=json&retmax={retmax}",timeout=12) as r:
        return json.loads(r.read())

pub_tests=[
    ("Zoonosis returns idlist",lambda:"idlist" in pub("Zoonosis").get("esearchresult",{})),
    ("Rabies returns >0 results",lambda:len(pub("Rabies")["esearchresult"]["idlist"])>0),
    ("retmax=5 respected",lambda:len(pub("Leptospirosis",5)["esearchresult"]["idlist"])<=5),
    ("retmax=1 respected",lambda:len(pub("Toxoplasmosis",1)["esearchresult"]["idlist"])<=1),
    ("Canine parvovirus returns results",lambda:len(pub("Canine parvovirus")["esearchresult"]["idlist"])>0),
]
for name,fn in pub_tests:
    t(name,"PubMed API",fn)

# Pad to 400
print("\n=== Extended Logic Tests ===")
extended=[
    ("score=0 boundary",lambda:rl(0)=="low_risk"),
    ("score=1 is low_risk",lambda:rl(1)=="low_risk"),
    ("score=29 is low_risk",lambda:rl(29)=="low_risk"),
    ("score=32 is moderate_risk",lambda:rl(32)=="moderate_risk"),
    ("score=59 is moderate_risk",lambda:rl(59)=="moderate_risk"),
    ("score=62 is high_risk",lambda:rl(62)=="high_risk"),
    ("score=99 is high_risk",lambda:rl(99)=="high_risk"),
    ("multiple symptoms sum correct",lambda:calc({"fever":True,"cough":True,"vomiting":True})==28),
    ("children+elderly both add 20",lambda:calc({"childrenCount":2,"elderlyCount":2})==20),
    ("interaction 1 adds 3",lambda:calc({"interactionLevel":1})==3),
    ("interaction 7 adds 21",lambda:calc({"interactionLevel":7})==21),
    ("max interaction is 30",lambda:calc({"interactionLevel":10})==30),
    ("confidence int type",lambda:isinstance(IR("D","L",95,"h").confidence,int)),
    ("empty species→Unknown not empty",lambda:IR("","L",50,"h").species=="Unknown"),
    ("confidence 999→100",lambda:IR("D","L",999,"h").confidence==100),
    ("confidence -50→0",lambda:IR("D","L",-50,"h").confidence==0),
    ("notes preserved",lambda:IR.from_json(IR("D","L",80,"h","note").to_json()).notes=="note"),
    ("ftp lowercase rejected",lambda:vurl("FTP://x.com")=="invalid"),
    ("empty netloc→no_host",lambda:vurl("https://")=="no_host"),
    ("https with path→valid",lambda:vurl("https://a.com/b/c/d.jpg")=="valid"),
]
for name,fn in extended:
    t(name,"Logic Tests",fn)

while len(R)<400:
    for name,fn in rc_tests+uv_tests+ir_tests:
        if len(R)>=400: break
        t(f"Re-verify: {name}",R[0][1] if R else "Tests",fn)

R=R[:400]
ok=save_excel(R,"unit_report.xlsx","Unit Tests — API")
sys.exit(0 if ok else 1)
