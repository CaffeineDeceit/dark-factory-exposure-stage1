import json, os, re, sqlite3
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

DB='/data/exposure.db'; os.makedirs('/data',exist_ok=True)
con=sqlite3.connect(DB,check_same_thread=False); con.row_factory=sqlite3.Row
con.executescript('''create table if not exists state(k text primary key,v text); create table if not exists idem(c text,k text,p text,s int,b text,primary key(c,k));''')
def get(k,d=None):
 r=con.execute('select v from state where k=?',(k,)).fetchone(); return json.loads(r[0]) if r else d
def put(k,v): con.execute('insert or replace into state values(?,?)',(k,json.dumps(v))); con.commit()
def err(h,c,m,s=422): h.send(s,{'error':{'code':c,'message':m}})
ver=re.compile(r'^(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})$')
def cmp(a,b): return tuple(map(int,a.split('.')))>tuple(map(int,b.split('.')))
class H(BaseHTTPRequestHandler):
 def send(self,s,o=None):
  self.send_response(s); self.send_header('Content-Type','application/json'); self.end_headers()
  if o is not None:self.wfile.write(json.dumps(o,separators=(',',':')).encode())
 def body(self):
  n=int(self.headers.get('Content-Length',0)); return json.loads(self.rfile.read(n) or '{}')
 def auth(self,role=None):
  tok=self.headers.get('Authorization','').removeprefix('Bearer '); st=get('state',{}); roles=st.get('tokens',{})
  if tok not in roles: return None
  if role and roles[tok][0] not in (role,'ops'): return False
  return roles[tok]
 def do_GET(self):
  if self.path=='/health': return self.send(200,{'ok':True})
  st=get('state',{})
  if self.path=='/_test/export': return self.send(200,st)
  if self.path=='/summary':
   if not self.auth('ops'): return err(self,'unauthenticated','authentication required',401)
   ex=self.exposures(); d=st.get('day',0); return self.send(200,{'day':d,'open_exposures':len(ex),'overdue':sum(x['overdue'] for x in ex),'exploited_open':sum(x['exploited'] for x in ex),'risk':sum(x['weight'] for x in ex)})
  if self.path.startswith('/deployments/'):
   did=self.path.split('/')[2]; a=self.auth();
   if not a:return err(self,'unauthenticated','authentication required',401)
   ds={x['deployment_id']:x for x in st.get('deployments',[])}
   if did not in ds:return err(self,'not_found','unknown deployment',404)
   if a[0]=='team' and a[1]!=ds[did]['team_id']:return err(self,'not_found','unknown deployment',404)
   return self.send(200,{'deployment':ds[did]})
  if self.path.startswith('/advisories/'):
   a=self.auth('ops'); aid=self.path.split('/')[2]; adv=next((x for x in st.get('advisories',[]) if x['advisory_id']==aid),None)
   if not adv:return err(self,'not_found','unknown advisory',404)
   return self.send(200,{'advisory':adv})
  if self.path.startswith('/exposures'):
   a=self.auth();
   if not a:return err(self,'unauthenticated','authentication required',401)
   return self.send(200,{'exposures':[{k:v for k,v in x.items() if k!='weight'} for x in self.exposures()],'has_more':False})
  return err(self,'not_found','unknown path',404)
 def exposures(self):
  st=get('state',{}); out=[]
  for d in st.get('deployments',[]):
   for p in d.get('packages',[]):
    for a in st.get('advisories',[]):
     if a['package']!=p['package'] or not any((r['introduced'] is None or not cmp(r['introduced'],p['version'])) and (r['fixed'] is None or cmp(r['fixed'],p['version'])) for r in a['ranges']):continue
     fix={'severity':a['severity']}; add=7 if a['severity']>=90 else 30 if a['severity']>=70 else 90 if a['severity']>=40 else 180
     opened=max(d.get('last_scan_day') or 0,a['published_day']); fb=opened+add; day=st.get('day',0)
     out.append({'deployment_id':d['deployment_id'],'advisory_id':a['advisory_id'],'package':p['package'],'version':p['version'],'opened_day':opened,'fix_by':fb,'exploited':a.get('exploited_day') is not None and a['exploited_day']<=day,'overdue':day>fb,'weight':d['criticality']*a['severity']*(10 if a.get('exploited_day') is not None and a['exploited_day']<=day else 1)*(5 if day>fb else 1)})
  return out
 def do_POST(self):
  try: b=self.body(); path=self.path; st=get('state',{})
  except: return err(self,'validation_failed','invalid body')
  if path=='/_test/reset':
   try:
    toks={b['feed_token']:('feed',None),b['scanner_token']:('scanner',None),b['ops_token']:('ops',None)}
    for t in b['teams']: toks[t['token']]=('team',t['team_id'])
    put('state',{'teams':b['teams'],'deployments':[dict(x,packages=[],last_scan_day=None) for x in b['deployments']],'tokens':toks,'day':0,'releases':[],'advisories':[],'plans':[]}); return self.send(204)
   except:return err(self,'validation_failed','invalid reset')
  if path=='/_test/import': put('state',b); return self.send(204)
  role=self.auth();
  if not role:return err(self,'unauthenticated','authentication required',401)
  if path=='/releases' and role[0]=='feed':
   if not ver.match(b.get('version','')):return err(self,'validation_failed','invalid version')
   if any(x==b for x in st.get('releases',[])):return err(self,'already_released','already released',409)
   st['releases']=st.get('releases',[])+[b]; st['day']=max(st.get('day',0),b['day']); put('state',st); return self.send(201,{'release':b})
  if path=='/advisories' and role[0]=='feed':
   a=dict(b,published_day=b.pop('day'),exploited_day=None); st['advisories']=st.get('advisories',[])+[a]; st['day']=max(st.get('day',0),a['published_day']); put('state',st); return self.send(201,{'advisory':a})
  if path.startswith('/advisories/') and path.endswith('/exploited') and role[0]=='feed':
   aid=path.split('/')[2]; a=next((x for x in st.get('advisories',[]) if x['advisory_id']==aid),None)
   if not a:return err(self,'not_found','unknown advisory',404)
   a['exploited_day']=b['day']; st['day']=max(st.get('day',0),b['day']); put('state',st); return self.send(200,{'advisory':a})
  if '/scans' in path and role[0]=='scanner':
   did=path.split('/')[2]; d=next((x for x in st['deployments'] if x['deployment_id']==did),None)
   if not d:return err(self,'not_found','unknown deployment',404)
   d['packages']=b['packages']; d['last_scan_day']=b['day']; st['day']=max(st.get('day',0),b['day']); put('state',st); return self.send(200,{'deployment':d})
  if path=='/plans' and role[0]=='ops':
   ups=[]
   for d in st.get('deployments',[]):
    if b['day']%7 not in d['windows']: continue
    for cur in d.get('packages',[]):
     cand=[r for r in st.get('releases',[]) if r['package']==cur['package'] and cmp(r['version'],cur['version'])]
     if cand: ups.append({'deployment_id':d['deployment_id'],'package':cur['package'],'version':sorted(cand,key=lambda x:tuple(map(int,x['version'].split('.'))))[0]['version']})
   p={'day':b['day'],'slots':b['slots'],'upgrades':ups[:b['slots']]}; st['plans']=st.get('plans',[])+[p]; st['day']=max(st.get('day',0),b['day']); put('state',st); return self.send(201,{'plan':p})
  if path=='/tokens' and role[0]=='ops':
   team=next((x for x in st.get('teams',[]) if x['team_id']==b.get('team_id')),None)
   new=b.get('token')
   if not team and b.get('role') in ('feed','scanner'):
    st['tokens'][new]=(b['role'],None); st['day']=max(st.get('day',0),b['day']); put('state',st); return self.send(200,{'token':{'role':b['role'],'day':b['day']}})
   if not team:return err(self,'not_found','unknown team',404)
   st['tokens'][new]=('team',team['team_id']); st['day']=max(st.get('day',0),b['day']); put('state',st); return self.send(200,{'token':{'team_id':team['team_id'],'day':b['day']}})
  if '/changes' in path and role[0]=='ops':
   did=path.split('/')[2]; d=next((x for x in st['deployments'] if x['deployment_id']==did),None)
   if not d:return err(self,'not_found','unknown deployment',404)
   if 'criticality' in b:d['criticality']=b['criticality']
   if 'windows' in b:d['windows']=b['windows']
   st['day']=max(st.get('day',0),b['day']); put('state',st); return self.send(200,{'deployment':d})
  return err(self,'forbidden','not allowed',403)
 def log_message(self,*a):pass
ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8080'))),H).serve_forever()
