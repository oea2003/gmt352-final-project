import sqlite3, random, math, os, csv, datetime as dt
random.seed(352)
BASE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(BASE)
DB=os.path.join(ROOT,'data','ankara_aq.db')
if os.path.exists(DB): os.remove(DB)
db = sqlite3.connect(DB); db.executescript(open(os.path.join(BASE,'schema.sql'),encoding='utf-8').read())
# Real Ankara districts (approx. centroids; population approx., replace with TUIK ADNKS figures)
D=[("Çankaya",945000,267,39.88,32.86),("Keçiören",935000,180,40.00,32.86),("Yenimahalle",700000,277,39.97,32.73),
("Mamak",640000,320,39.93,32.92),("Etimesgut",620000,380,39.95,32.64),("Sincan",550000,370,39.96,32.58),
("Altındağ",370000,170,39.96,32.88),("Pursaklar",160000,150,40.04,32.90),("Gölbaşı",150000,1000,39.79,32.80),
("Polatlı",130000,3800,39.58,32.15),("Çubuk",90000,1500,40.24,33.03),("Kahramankazan",55000,830,40.20,32.68),
("Beypazarı",50000,1500,40.17,31.92),("Elmadağ",50000,700,39.92,33.23),("Akyurt",40000,370,40.13,33.09),
("Nallıhan",30000,2000,40.19,31.35),("Kızılcahamam",30000,1700,40.47,32.65),("Ayaş",14000,650,40.02,32.34),
("Haymana",30000,2300,39.43,32.50),("Bala",30000,1200,39.55,33.12),("Kalecik",15000,1200,40.10,33.41),
("Güdül",8000,700,40.21,32.25),("Evren",3000,200,39.03,33.80),("Şereflikoçhisar",35000,1700,38.94,33.54),("Çamlıdere",10000,900,40.49,32.47)]
for i,d in enumerate(D,1): db.execute("insert into district values(?,?,?,?,?,?)",(i,*d))
P=[("PM2.5","Fine particulate matter","µg/m³",15,5),("PM10","Coarse particulate matter","µg/m³",45,15),
("NO2","Nitrogen dioxide","µg/m³",25,10),("SO2","Sulphur dioxide","µg/m³",40,None),("O3","Ozone","µg/m³",100,60),("CO","Carbon monoxide","mg/m³",4,None)]
for i,p in enumerate(P,1): db.execute("insert into pollutant values(?,?,?,?,?,?)",(i,*p))
# Neighborhoods: weighted to dense districts (artificial names)
LU=['residential','industrial','commercial','green','mixed']
nbs=[]
for i in range(1,261):
    d=random.choices(range(1,26),weights=[x[1] for x in D])[0]; dd=D[d-1]
    lat=dd[3]+random.uniform(-.04,.04); lon=dd[4]+random.uniform(-.05,.05)
    lu=random.choices(LU,[50,12,15,10,13])[0]
    nbs.append((i,d,f"{dd[0]} Mah. {i:03d}",random.randint(1500,28000),lu,lat,lon))
db.executemany("insert into neighborhood values(?,?,?,?,?,?,?)",nbs)
# Stations: 25 official (real station names, approx. coords) + low-cost
OFF=[("Sıhhiye",39.93,32.86),("Kızılay",39.92,32.85),("Cebeci",39.94,32.88),("Sincan",39.97,32.58),("Keçiören",40.00,32.87),
("Siteler",39.97,32.91),("Demetevler",39.97,32.78),("Etimesgut",39.95,32.66),("Çayyolu",39.89,32.68),("Tandoğan",39.93,32.83),
("Kayaş",39.93,32.99),("Pursaklar",40.04,32.90),("Dikmen",39.89,32.85),("Batıkent",39.97,32.73),("Ostim",39.97,32.76),
("Mamak",39.93,32.92),("Bahçelievler",39.92,32.82),("Gölbaşı",39.79,32.80),("Eryaman",39.97,32.62),("Ulus",39.94,32.86),
("Balgat",39.90,32.82),("Oran",39.87,32.82),("Yenimahalle",39.96,32.80),("Altındağ",39.96,32.89),("ODTÜ",39.89,32.78)]
nbi=lambda lat,lon:min(nbs,key=lambda n:(n[5]-lat)**2+(n[6]-lon)**2)[0]
st=[]
for i,(n,la,lo) in enumerate(OFF,1):
    st.append((i,f"{n} AQMS (official)",nbi(la,lo),'official',la,lo,f"{random.randint(2005,2016)}-01-01",random.choices(['active','maintenance'],[95,5])[0]))
for i in range(26,221):
    n=random.choice(nbs); st.append((i,f"LCS-{i:03d}",n[0],'lowcost',n[5]+random.uniform(-.01,.01),n[6]+random.uniform(-.01,.01),
      (dt.date(2023,1,1)+dt.timedelta(days=random.randint(0,900))).isoformat(),random.choices(['active','maintenance','offline'],[85,8,7])[0]))
db.executemany("insert into station values(?,?,?,?,?,?,?,?)",st)
# Sensors: official -> 6 pollutants (first 3 here to keep size), low-cost -> PM2.5 (+PM10 for ~half)
sens=[];sid=0
for s in st:
    pols=[1,2,3,4,5,6] if s[3]=='official' else ([1,2] if random.random()<.5 else [1])
    if s[3]=='official': pols=[1,2,3]
    for p in pols:
        sid+=1; sens.append((sid,s[0],p,'Thermo/Teledyne' if s[3]=='official' else random.choice(['PMS5003','SDS011','SPS30']),
          (dt.date(2026,1,1)+dt.timedelta(days=random.randint(-300,300))).isoformat() if True else None,
          random.choices(['active','faulty','retired'],[90,6,4])[0]))
db.executemany("insert into sensor values(?,?,?,?,?,?)",sens)
# Measurements: 14 days hourly-ish sample (every 6h) per sensor with realistic Ankara winter profile
base={1:(24,'PM2.5'),2:(50,'PM10'),3:(30,'NO2')}
lu_f={'residential':1.1,'industrial':1.35,'commercial':1.15,'green':.7,'mixed':1.0}
nbmap={n[0]:n for n in nbs}; stmap={s[0]:s for s in st}
mid=0;rows=[];t0=dt.datetime(2026,11,24)
for sn in sens:
    if sn[5]!='active' : continue
    s=stmap[sn[1]]; f=lu_f[nbmap[s[2]][4]]; mu=base[sn[2]][0]
    bias=1.25 if s[3]=='lowcost' and sn[2]==1 else 1.0
    for k in range(0,14*4):
        t=t0+dt.timedelta(hours=6*k); h=t.hour
        diurnal=1.3 if h in (6,18) else (0.8 if h==12 else 1.0)
        v=max(1,random.gauss(mu*f*diurnal*bias,mu*.3))
        q='valid' if random.random()<.94 else random.choice(['suspect','invalid'])
        mid+=1; rows.append((mid,sn[0],t.isoformat(sep=' '),round(v,1),q))
        if len(rows)>=60000: break
    if len(rows)>=60000: break
db.executemany("insert into measurement values(?,?,?,?,?)",rows)
# Alerts: valid measurements exceeding WHO 24h guideline *2 (warning) or *3 (severe)
lim={1:15,2:45,3:25}; sp={s[0]:s[2] for s in sens}; al=[];aid=0
for m in rows:
    if m[4]!='valid': continue
    L=lim[sp[m[1]]]
    if m[3]>L*2.6:
        aid+=1; lvl='severe' if m[3]>L*3.4 else 'warning'; ts=dt.datetime.fromisoformat(m[2])
        stt=random.choice(['open','acknowledged','resolved','resolved'])
        al.append((aid,m[0],lvl,m[2],(ts+dt.timedelta(hours=random.randint(2,48))).isoformat(sep=' ') if stt=='resolved' else None,stt))
db.executemany("insert into alert values(?,?,?,?,?,?)",al)
# Users and reports
users=[]
for i in range(1,301):
    r=random.choices(['citizen','analyst','municipal_officer','researcher'],[85,5,5,5])[0]
    users.append((i,f"u_{random.getrandbits(32):08x}",r,1 if r!='citizen' or random.random()<.95 else 0,"2026-0%d-1%d"%(random.randint(1,9),random.randint(0,9))))
db.executemany("insert into app_user values(?,?,?,?,?)",users)
cit=[u[0] for u in users if u[3]==1 and u[2]=='citizen']
reps=[]
for i in range(1,451):
    n=random.choices(nbs,[x[3] for x in nbs])[0]
    reps.append((i,random.choice(cit),n[0],n[5]+random.uniform(-.008,.008),n[6]+random.uniform(-.008,.008),
      (t0+dt.timedelta(hours=random.randint(0,335))).isoformat(sep=' '),
      random.choices(['smoke','odour','dust','traffic','burning_waste','other'],[30,15,15,20,12,8])[0],random.choices(['new','verified','dismissed'],[30,50,20])[0]))
db.executemany("insert into citizen_report values(?,?,?,?,?,?,?,?)",reps)
db.commit()
# ---------------------------------------------------------------------------
# POST-PROCESSING (no random numbers used, so the data above is unchanged)
# 1) Real-life dataset: TUIK ADNKS 2025 district populations (data/*.csv).
#    Neighbourhood populations are scaled so each district's neighbourhoods sum to the real district total.
real={}
with open(os.path.join(ROOT,'data','ankara_district_population_2025.csv'),encoding='utf-8') as f:
    for r in csv.DictReader(f): real[r['district']]=int(r['population_2025'])
for name,pop in real.items(): db.execute("update district set population=? where name=?",(pop,name))
for did,pop in db.execute("select district_id,population from district").fetchall():
    nb=db.execute("select neighborhood_id,population from neighborhood where district_id=? order by neighborhood_id",(did,)).fetchall()
    if not nb: continue
    tot=sum(p for _,p in nb); new=[round(pop*p/tot) for _,p in nb]
    new[new.index(max(new))]+=pop-sum(new)
    for (nid,_),p in zip(nb,new): db.execute("update neighborhood set population=? where neighborhood_id=?",(p,nid))
# 2) Consistency: a sensor cannot have been calibrated before its station was installed
db.execute("update sensor set last_calibration=(select install_date from station where station.station_id=sensor.station_id) "
           "where last_calibration < (select install_date from station where station.station_id=sensor.station_id)")
db.commit()
for t in ['district','neighborhood','pollutant','station','sensor','measurement','alert','app_user','citizen_report']:
    print(t,db.execute(f"select count(*) from {t}").fetchone()[0])
