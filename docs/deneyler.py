"""Rapordaki sayısal deneyler. Depo kökünden çalıştırılır: python deneyler.py <depo> <çıktı klasörü>"""
import json, sys, time, itertools, random, statistics as st
from copy import deepcopy
from pathlib import Path
repo, out = Path(sys.argv[1]), Path(sys.argv[2]); sys.path.insert(0, str(repo))
from core.models import Device, House
from core.calculator import *
from core.scenarios import *
from core.suggestions import *
from core.advice import *
from core.carbon import co2_kg
LIB = {d["name"]: d for d in json.loads((repo/"data/devices.json").read_text())["devices"]}
PRICES = {n: d["price_tl"] for n, d in LIB.items() if "price_tl" in d}
ROOMS = {"Klima (inverter olmayan)":"Salon","Buzdolabı (eski)":"Mutfak","Çamaşır makinesi":"Banyo","Elektrikli fırın":"Mutfak","Televizyon":"Salon","Akkor ampul":"Salon","Modem":"Çalışma odası"}
def ev(items):
    return House([Device(n, LIB[n]["power_w"], h if h is not None else LIB[n]["hours_per_day"], r, g) for n,h,r,g in items])
base = ev([(n,None,r,7) for n,r in ROOMS.items()])
R = {}
R["cihaz"] = device_breakdown(base); R["oda"] = room_breakdown(base)
R["toplam"] = dict(kwh=house_monthly_kwh(base), tl=house_monthly_cost(base), gun=house_daily_kwh(base), yil=house_period_kwh(base,365), co2=co2_kg(house_monthly_kwh(base)), co2yil=co2_kg(house_period_kwh(base,365)))
AC="Klima (inverter olmayan)"; FR="Buzdolabı (eski)"; LB="Akkor ampul"
lib=lambda n: Device(n, LIB[n]["power_w"], LIB[n]["hours_per_day"])
sc = {"Klima 1 saat az":change_hours(base,AC,delta_hours=-1),"Klima 2 saat az":change_hours(base,AC,delta_hours=-2),
 "Televizyon 1 saat az":change_hours(base,"Televizyon",delta_hours=-1),"Ampul 1 saat az":change_hours(base,LB,delta_hours=-1),
 "İnverter klima":replace_device(base,AC,lib("Klima (inverter)")),"A+++ buzdolabı":replace_device(base,FR,lib("Buzdolabı (A+++)")),
 "LED":replace_device(base,LB,lib("LED ampul"))}
def cmpd(h): 
    c=compare(base,h); return dict(kwh=c.new_kwh,tl=c.new_cost,dkwh=-c.kwh_diff,dtl=-c.cost_diff,yuzde=c.percent_change,co2=-co2_kg(c.kwh_diff))
R["senaryo"]={k:cmpd(v) for k,v in sc.items()}
both=replace_device(sc["Klima 2 saat az"],AC,lib("Klima (inverter)"))
R["birlesik"]=cmpd(both)
allh=replace_device(replace_device(both,FR,lib("Buzdolabı (A+++)")),LB,lib("LED ampul")); R["hepsi"]=cmpd(allh)
R["sure"]=[(h,house_monthly_cost(change_hours(base,AC,new_hours=h)),house_monthly_cost(replace_device(change_hours(base,AC,new_hours=h),AC,lib("Klima (inverter)")))) for h in [x/2 for x in range(0,17)]]
# geri ödeme
swaps=[("LED ampul","LED"),("Klima (inverter)","İnverter klima"),("Buzdolabı (A+++)","A+++ buzdolabı")]
R["geri"]={n:dict(fiyat=PRICES[n],aylik=R["senaryo"][k]["dtl"],ay=payback_months(PRICES[n],R["senaryo"][k]["dtl"])) for n,k in swaps}
R["geri_fiyat"]={n:[(p/2,payback_months(PRICES[n],R["senaryo"][k]["dkwh"]*p/2)/12) for p in range(3,21)] for n,k in swaps}
R["geri_saat"]=[(h,payback_months(35000,0.3*h*30*2.5)/12) for h in range(2,25,2)]
R["esik5"]={n:R["senaryo"][k]["dtl"]/30*365*5 for n,k in swaps}
R["esik10"]={n:R["senaryo"][k]["dtl"]/30*365*10 for n,k in swaps}
# tarife, bekleme
T={"day":2.5,"peak":3.75,"night":1.5}
R["tarife"]={z:(lambda a:(a.devices,a.kwh,a.monthly_saving) if a else None)(shift_advice(base,T,z)) for z in ("day","peak","night")}
fam=ev([(AC,None,"Salon",7),("Çamaşır makinesi",1,"Banyo",4),("Bulaşık makinesi",1,"Mutfak",7),("Çamaşır kurutma makinesi",1,"Banyo",3),(FR,None,"Mutfak",7),("Televizyon",None,"Salon",7)])
a=shift_advice(fam,T,"peak"); R["tarife_aile"]=(a.devices,a.kwh,a.monthly_saving,house_monthly_cost(fam))
a=standby_advice(base,LIB); R["bekleme"]=(a.devices,a.kwh,a.monthly_saving)
# bütçe: açgözlü plan ve kaba kuvvet
elig=[d for d in base.devices if d.hours_per_day>=2 and not any(w in d.name.lower() for w in ALWAYS_ON_WORDS)]
rep=[(d.name,ALTERNATIVES[d.name]) for d in base.devices if d.name in ALTERNATIVES]
combos=[]
for cs in itertools.product(*[range(int(d.hours_per_day*0.5)+1) for d in elig]):
    for mask in itertools.product([0,1],repeat=len(rep)):
        h=base
        for d,c in zip(elig,cs):
            if c: h=change_hours(h,d.name,delta_hours=-c)
        inv=0
        for (o,n),m in zip(rep,mask):
            if m: h=replace_device(h,o,lib(n)); inv+=PRICES[n]
        combos.append((house_monthly_cost(h),inv,sum(cs),sum(mask)+sum(1 for c in cs if c)))
R["butce_bilesim"]=len(combos); R["butce_min"]=min(c[0] for c in combos)
rows=[]
for t in range(700,340,-10):
    p=budget_plan(base,LIB,t,2.5,PRICES)
    ok=[c for c in combos if c[0]<=t+.005]
    rows.append(dict(hedef=t,son=p.final_cost,ulasti=p.reached,adim=len(p.steps),yatirim=p.investment,plan=[(s.title,s.saving,s.cost_after,s.price) for s in p.steps],
        saat=sum(base.get_device(d.name).hours_per_day-min(x.hours_per_day for x in [p.new_house.devices[i]]) for i,d in enumerate(base.devices)),
        en_az_yatirim=min((c[1] for c in ok),default=None), en_az_saat=min((c[2] for c in ok if c[1]==min(x[1] for x in ok)),default=None), en_az_adim=min((c[3] for c in ok),default=None)))
R["butce"]=rows
# tek tek duyarlılık (+-%20)
sens=[]
for d in base.devices:
    v=[]
    for f in (.8,1.2):
        h=deepcopy(base); h.update_device(d.name,power_w=d.power_w*f); v.append(house_monthly_cost(h))
    sens.append((d.name,*v))
R["duyarlilik"]=sens
# beyan hatasının tasarrufa etkisi
R["beyan"]=[]
for f in (.8,.9,1,1.1,1.2):
    h=deepcopy(base); h.update_device(AC,power_w=1200*f)
    s1=-compare(h,change_hours(h,AC,delta_hours=-2)).cost_diff; s2=-compare(h,replace_device(h,AC,lib("Klima (inverter)"))).cost_diff
    R["beyan"].append((f,house_monthly_cost(h),s1,s2,payback_months(35000,s2)/12))
# Monte Carlo
def mc(n,ep,eh,seed=42):
    rnd=random.Random(seed); tot=[];first=0;top3=0;sug=0;order=[r["name"] for r in R["cihaz"]]
    ref=suggest_scenarios(base,LIB)[0].title
    for _ in range(n):
        h=House([Device(d.name,d.power_w*rnd.uniform(1-ep,1+ep),min(24,d.hours_per_day*rnd.uniform(1-eh,1+eh)),d.room) for d in base.devices])
        b=device_breakdown(h); tot.append(sum(r["monthly_cost"] for r in b)); first+=b[0]["name"]==AC; top3+=b[1]["name"]==FR
        s=[x for x in all_suggestions(h,LIB) if x.device_name==AC]; sug+=all_suggestions(h,LIB)[0].device_name==AC
    tot.sort(); return dict(ort=st.mean(tot),ss=st.pstdev(tot),p5=tot[int(.05*n)],p95=tot[int(.95*n)],min=tot[0],max=tot[-1],ilk=first/n,ikinci=top3/n,oneri=sug/n,dizi=tot)
R["mc"]={f"{int(a*100)}-{int(b*100)}":mc(10000,a,b) for a,b in ((.1,.1),(.2,.3),(.3,.5))}
# farklı ev profilleri
P={"Örnek ev":base,
"Öğrenci evi":ev([("Dizüstü bilgisayar",8,"Oda",7),("Buzdolabı (A+++)",None,"Mutfak",7),("LED ampul",6,"Oda",7),("Modem",None,"Oda",7),("Kettle (su ısıtıcı)",None,"Mutfak",7),("Çamaşır makinesi",1,"Banyo",2),("Saç kurutma makinesi",None,"Banyo",4)]),
"Elektrikle ısınan ev":ev([("Elektrikli ısıtıcı",6,"Salon",7),(FR,None,"Mutfak",7),(LB,None,"Salon",7),("Televizyon",None,"Salon",7),("Çamaşır makinesi",1,"Banyo",3),("Modem",None,"Salon",7)]),
"Dört kişilik aile":ev([("Klima (inverter)",6,"Salon",7),("Buzdolabı (A+++)",None,"Mutfak",7),("Bulaşık makinesi",1,"Mutfak",7),("Çamaşır makinesi",1,"Banyo",5),("Çamaşır kurutma makinesi",1,"Banyo",4),("Elektrikli fırın",.75,"Mutfak",4),("Televizyon",6,"Salon",7),("LED ampul",6,"Salon",7),("Ütü",.5,"Oda",3),("Modem",None,"Salon",7)]),
"Evden çalışan":ev([("Masaüstü bilgisayar",9,"Çalışma",5),("Klima (inverter olmayan)",6,"Çalışma",5),("Buzdolabı (eski)",None,"Mutfak",7),("Floresan (tasarruflu) ampul",8,"Çalışma",7),("Kettle (su ısıtıcı)",.5,"Mutfak",7),("Çamaşır makinesi",1,"Banyo",2),("Modem",None,"Çalışma",7)])}
R["profil"]={k:dict(kwh=house_monthly_kwh(h),tl=house_monthly_cost(h),co2=co2_kg(house_monthly_kwh(h)),n=len(h.devices),ilk=[(r["name"],r["share_percent"]) for r in device_breakdown(h)[:2]],
 oneri=[(s.title,-s.comparison.cost_diff) for s in suggest_scenarios(h,LIB)],bekleme=(lambda a:(a.devices,a.monthly_saving) if a else None)(standby_advice(h,LIB)),gece=(lambda a:(a.devices,a.monthly_saving) if a else None)(shift_advice(h,T,"peak"))) for k,h in P.items()}
# süre ölçümü
perf=[]
for n in (7,25,50,100,200):
    h=House([Device(f"C{i}",100+i,3,"O") for i in range(n)])
    def t(f,k=15):
        v=[]
        for _ in range(k):
            s=time.perf_counter(); f(); v.append((time.perf_counter()-s)*1000)
        return st.median(v)
    perf.append((n,t(lambda:device_breakdown(h)),t(lambda:compare(h,change_hours(h,"C0",delta_hours=-1))),t(lambda:all_suggestions(h,LIB),5)))
R["sure_olcum"]=perf
def med(f,k=15):
    v=[]
    for _ in range(k):
        s=time.perf_counter(); f(); v.append((time.perf_counter()-s)*1000)
    return st.median(v)
R["butce_sure"]=med(lambda:budget_plan(base,LIB,400,2.5,PRICES))
(out/"sonuc.json").write_text(json.dumps(R,ensure_ascii=False))
D=deepcopy(R)
for v in D["mc"].values(): v.pop("dizi")
D.pop("sure"); D["butce"]=[r for r in D["butce"] if r["hedef"]%50==0 or r["hedef"]<=400]
for k,v in D.items(): print(k,"=",json.dumps(v,ensure_ascii=False,default=str)[:2600])
bad=[r for r in R["butce"] if r["ulasti"]!=(r["en_az_yatirim"] is not None) or (r["ulasti"] and r["yatirim"]!=r["en_az_yatirim"])]
print("FARK:",[(r["hedef"],r["ulasti"],r["yatirim"],r["en_az_yatirim"],r["saat"],r["en_az_saat"]) for r in R["butce"] ])
