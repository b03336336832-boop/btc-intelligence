import csv,io,json,urllib.request,datetime,re,xml.etree.ElementTree as ET
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'BTCIntelligence/1.0'}),timeout=35) as r: return r.read()
def fred(s):
    rows=csv.reader(io.StringIO(get('https://fred.stlouisfed.org/graph/fredgraph.csv?id='+s).decode()))
    next(rows)
    return {r[0]:float(r[1]) for r in rows if len(r)>1 and r[1] not in ('','.')}
def bund(s):
    url='https://api.statistiken.bundesbank.de/rest/data/BBSSY/'+s+'?format=sdmx_csv&startPeriod='+(datetime.date.today()-datetime.timedelta(days=60)).isoformat()
    rows=csv.DictReader(io.StringIO(get(url).decode('utf-8-sig')))
    return {r['TIME_PERIOD']:float(r['OBS_VALUE']) for r in rows if r.get('OBS_VALUE') not in ('',None,'.')}
sources={'US 2Y':lambda:fred('DGS2'),'US 10Y':lambda:fred('DGS10'),'Germany 2Y':lambda:bund('D.REN.EUR.A610.000000WT0202.A'),'Germany 10Y':lambda:bund('D.REN.EUR.A630.000000WT1010.A'),'Broad dollar index':lambda:fred('DTWEXBGS'),'Nasdaq':lambda:fred('NASDAQCOM'),'EURUSD daily reference':lambda:fred('DEXUSEU')}
d={'updated':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rates':[],'news':[],'errors':{}}
series={}
for name,f in sources.items():
    try:
        a=f();series[name]=a;k=max(a);d['rates'].append(dict(label=name,value=a[k],date=k))
    except Exception as e:d['errors'][name]=str(e)
for term in ['2Y','10Y']:
    try:
        a,b=series['US '+term],series['Germany '+term];k=max(a.keys()&b.keys());d['rates'].append(dict(label='US–Germany '+term+' spread (bp)',value=round((a[k]-b[k])*100,2),date=k))
    except Exception as e:d['errors'][term+' spread']=str(e)
for name,url in [('ECB','https://www.ecb.europa.eu/rss/press.html'),('Fed','https://www.federalreserve.gov/feeds/press_all.xml')]:
    try:
        root=ET.fromstring(get(url))
        for x in root.findall('.//item')[:12]:
            d['news'].append(dict(title=name+': '+(x.findtext('title') or ''),url=x.findtext('link') or url,date=x.findtext('pubDate') or ''))
    except Exception as e:d['errors'][name]=str(e)
with open('macro.json','w') as f:json.dump(d,f,indent=2)
print(json.dumps(d['errors']))
