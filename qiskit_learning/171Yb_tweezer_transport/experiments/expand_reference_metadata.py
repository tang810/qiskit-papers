"""Fetch cited DOI metadata from Crossref for the literature expansion audit."""
import concurrent.futures, json, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DOIS={
'saffman':'10.1103/RevModPhys.82.2313',
'browaeys':'10.1038/s41567-019-0733-z',
'kaufman_review':'10.1038/s41567-021-01357-2',
'endres':'10.1126/science.aah3752',
'barredo16':'10.1126/science.aah3778',
'barredo18':'10.1038/s41586-018-0450-2',
'bluvstein22':'10.1038/s41586-022-04592-6',
'bluvstein24':'10.1038/s41586-023-06927-3',
'manetsch':'10.1038/s41586-025-09641-4',
'bluvstein26':'10.1038/s41586-025-09848-5',
'kaufman_cooling':'10.1103/PhysRevX.2.041014',
'thompson_cooling':'10.1103/PhysRevLett.110.133001',
'norcia':'10.1103/PhysRevX.8.041054',
'saskin':'10.1103/PhysRevLett.122.143002',
'torrontegui11':'10.1103/PhysRevA.83.013415',
'torrontegui_review':'10.1016/B978-0-12-408090-4.00002-5',
'couvert':'10.1209/0295-5075/83/13001',
'bowler':'10.1103/PhysRevLett.109.080502',
'walther':'10.1103/PhysRevLett.109.080501',
'deffner':'10.1088/1751-8121/aa86c6',
'hegerfeldt':'10.1103/PhysRevLett.111.260501',
'khaneja':'10.1016/j.jmr.2004.11.004',
'doria':'10.1103/PhysRevLett.106.190501',
'caneva':'10.1103/PhysRevA.84.022326',
'rach':'10.1103/PhysRevA.92.062343',
'koch22':'10.1140/epjqt/s40507-022-00138-x',
'brif':'10.1088/1367-2630/12/7/075008',
'strang':'10.1137/0705041',
'feit':'10.1016/0021-9991(82)90091-2',
'efron':'10.1214/ss/1177013815',
'whitty22':'10.1103/PhysRevA.105.013311',
'zhang22':'10.1103/PhysRevApplied.18.054055',
}
def fetch(item):
    key,doi=item
    request=urllib.request.Request('https://api.crossref.org/works/'+doi,headers={'User-Agent':'Research bibliography metadata audit'})
    try:
        with urllib.request.urlopen(request,timeout=45) as response:
            m=json.load(response)['message']
    except Exception as exc:
        return key,{'error':str(exc),'DOI':doi}
    return key,m
if __name__=='__main__':
    cached=ROOT/'docs/reference_expansion_metadata.json'
    records=json.loads(cached.read_text(encoding='utf-8')) if cached.exists() else {}
    pending={k:v for k,v in DOIS.items() if k not in records or 'error' in records[k] or records[k]['DOI'].lower()!=v.lower()}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        records.update(dict(pool.map(fetch,pending.items())))
    records={k:records[k] for k in DOIS}
    (ROOT/'docs/reference_expansion_metadata.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
    for k,m in records.items(): print(k, m.get('title',m.get('error')),m.get('DOI'))
