#!/usr/bin/env python3
"""Opt-in disposable, dummy-harness project lifecycle checks; never provider calls."""
import importlib.util,json,os,pathlib,selectors,shutil,socket,sqlite3,struct,subprocess,sys,time,uuid,pwd,tempfile,signal
import yaml
ROOT=pathlib.Path(__file__).resolve().parents[1]
ACCOUNT_HOME=ROOT.parent
TEAM=ACCOUNT_HOME/'bin/team'
UNIT_DIR=pathlib.Path(pwd.getpwuid(os.getuid()).pw_dir)/'.config/systemd/user'
NAMES=['offline-a-'+uuid.uuid4().hex[:8],'offline-b-'+uuid.uuid4().hex[:8]]
# A: default team of create-project. B: custom roster with a hidden worker.
# V1: version 1 config (eight fixed roles), checked without starting containers.
V1_NAME='offline-v1-'+uuid.uuid4().hex[:8]
DEFAULT_ROLES=['teamleader','builder','reviewer','summarizer','observer']
# B marks architect as team leader; scribe keeps the key "profile" of configs before 2.10.0.
CUSTOM={'architect':{'agent_profile':'claude-work','teamleader':True},'coder':'codex-work','security':{'agent_profile':'gemini-work'},
        'scribe':{'profile':'claude-work','visible':False},'summarizer':'claude-work','observer':'claude-work'}
V1_ROLES=['orchestrator','builder','investigator','challenger','summarizer','observer','private-connector','corporate-connector']
CONTAINERS={NAMES[0]:len(DEFAULT_ROLES),NAMES[1]:len(CUSTOM)}
ENV=os.environ.copy();ENV['XDG_RUNTIME_DIR']='/run/user/'+str(os.getuid());ENV['DBUS_SESSION_BUS_ADDRESS']='unix:path='+ENV['XDG_RUNTIME_DIR']+'/bus'
# No CLI update at `team start`: the test checks the lifecycle, not the registries.
ENV['ASSISTANT_TEAM_NO_UPDATE']='1'
def run(args,**kw):return subprocess.run([str(a) for a in args],env=ENV,check=True,**kw)
def rpc(name,obj):
 with socket.socket(socket.AF_UNIX) as s:
  s.settimeout(5);s.connect(str(ACCOUNT_HOME/'projects'/name/'broker.sock'));payload=json.dumps(obj).encode();s.sendall(struct.pack('!I',len(payload))+payload)
  def read(n):
   b=b''
   while len(b)<n:
    part=s.recv(n-len(b))
    if not part:raise EOFError()
    b+=part
   return b
  return json.loads(read(struct.unpack('!I',read(4))[0]))
def wait_state(name,running):
 deadline=time.monotonic()+30
 while time.monotonic()<deadline:
  result=subprocess.run(['podman','ps','--all','--format','{{.Names}} {{.State}}'],env=ENV,capture_output=True,text=True,check=True)
  found=[line for line in result.stdout.splitlines() if line.startswith('acp-'+name+'-')]
  if len(found)==CONTAINERS[name] and all((' running' in line)==running for line in found):return
  time.sleep(.2)
 raise AssertionError(str(CONTAINERS[name])+' containers of '+name+' did not reach expected state')
def config_path(name):return ACCOUNT_HOME/'projects'/name/('project.'+name+'.config')
def write_custom_roster(name):
 """Replace the default team before the first start (roles change only while stopped)."""
 config_path(name).write_text(json.dumps({'version':2,'project':name,'roles':CUSTOM}))
 sections=''.join('[Role: '+role.title()+']\nOffline '+role+' check.\n\n' for role in CUSTOM)
 (ACCOUNT_HOME/'projects'/name/'assistant-prompt.md').write_text('[Project]\nOffline custom roster check.\n\n'+sections)
def check_version1(name):
 """Error messages name the config file; the default config is YAML with a marked team leader;
 a version 1 file is read without a team leader, unchanged."""
 run([TEAM,'create-project',name],stdout=subprocess.DEVNULL)
 path=ACCOUNT_HOME/'projects'/name
 default=config_path(name).read_text()
 assert default.startswith('version: 2\n') and 'teamleader: true' in default and 'agent_profile:' in default,default
 config_path(name).write_text('version: 2\nproject: '+name+'\nroles:\n  lead: claude-work\n  lead: codex-work\n')
 broken=subprocess.run([TEAM,'status',name],env=ENV,capture_output=True,text=True)
 assert broken.returncode!=0 and str(config_path(name)) in broken.stderr and 'duplicate key lead' in broken.stderr,broken.stderr
 config_path(name).write_text(json.dumps({'version':1,'project':name,'roles':{role:'claude-work' for role in V1_ROLES}}))
 (path/'assistant-prompt.md').write_text('Offline version 1 check.\n\n'+''.join('# Role: '+role+'\nOffline '+role+'.\n\n' for role in V1_ROLES))
 original=config_path(name).read_bytes()
 run([TEAM,'apply-prompts',name],stdout=subprocess.DEVNULL)
 lead=(path/'profiles/orchestrator/workspace/CLAUDE.md').read_text();assert 'There is no team leader' in lead and '(team leader)' not in lead and 'private-connector' not in lead
 assert not (path/'profiles/private-connector').exists(),'version 1 connector roles must be skipped'
 state=subprocess.run([TEAM,'status',name],env=ENV,capture_output=True,text=True,check=True).stdout.splitlines()
 assert state[1].startswith('orchestrator:') and state[-1]=='Old role files (not in config): reviewer, teamleader',state
 assert config_path(name).read_bytes()==original
def main():
 baseline=subprocess.check_output(['podman','ps','--format','{{.Names}}'],env=ENV,text=True)
 made=[];dropins=[];watcher=None;sandbox=None
 try:
  made.append(V1_NAME);check_version1(V1_NAME)
  for name in NAMES:
   run([TEAM,'create-project',name],stdout=subprocess.DEVNULL);made.append(name)
   path=ACCOUNT_HOME/'projects'/name
   with sqlite3.connect(path/'db.sqlite') as db:
    assert db.execute('select count(*) from agents where removed_at IS NULL').fetchone()[0]==3
    assert db.execute('select count(*) from messages').fetchone()[0]==0
   assert (path/'assistant-prompt.md').is_file()
   # create-project writes YAML since 2.10.0.
   assert list(yaml.safe_load(config_path(name).read_text())['roles'])==DEFAULT_ROLES
   for role in DEFAULT_ROLES[:4]:
    workspace=path/'profiles'/role/'workspace';text=next(workspace.glob('*.md')).read_text();assert '# Project: '+name in text;assert '# Role: observer' not in text
   refused=subprocess.run([TEAM,'create-project',name],env=ENV,capture_output=True,text=True);assert refused.returncode!=0
   # Model-free substitution only on these freshly created test instances.
   fixture=path/'fixture-launch.py'
   fixture.write_text('''import importlib.util,pathlib,os,subprocess
root=pathlib.Path(__file__).resolve().parents[2]/"agent-connector"
spec=importlib.util.spec_from_file_location("fixture_core",root/"routing/connector-team.py")
c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
c.apply_prompts()
for role in c.ALL:
 c.start_container(role)
 subprocess.run(["podman","exec",c.container(role),"tmux","respawn-pane","-k","-t","native:agent","cat"],check=True)
 (c.PROFILES/role/"launched").touch()
''')
   for unit,override in [
    ('broker','[Service]\nExecStartPre=\nExecStartPre=/usr/bin/true\n'),
    ('containers','[Service]\nExecStart=\nExecStart=/usr/bin/python3 '+str(fixture)+'\n')]:
    d=UNIT_DIR/('assistant-connector-'+unit+'@'+name+'.service.d');d.mkdir(mode=0o700);(d/'offline-fixture.conf').write_text(override);dropins.append(d)
  write_custom_roster(NAMES[1])
  # Missing-auth check runs in an isolated home; no real credentials are copied.
  sandbox=pathlib.Path(tempfile.mkdtemp(prefix='ac-auth-',dir='/tmp'))
  (sandbox/'agent-connector/routing').mkdir(parents=True)
  shutil.copy2(ROOT/'routing/connector-team.py',sandbox/'agent-connector/routing/connector-team.py')
  shutil.copy2(ROOT/'routing/project-team.py',sandbox/'agent-connector/routing/project-team.py')
  shutil.copy2(ROOT/'routing/environment-config.py',sandbox/'agent-connector/routing/environment-config.py')
  (sandbox/'conf').mkdir(mode=0o700)
  for helper in ['install-paths.py','project-names.py']:
   shutil.copy2(ROOT/'routing'/helper,sandbox/'agent-connector/routing'/helper)
  (sandbox/'conf/environment.conf').write_text(json.dumps({'version':1,'profiles':{v+'-'+a:{'enabled':True} for v in ['claude','gemini','codex','mistral'] for a in ['work','priv']}}))
  p=sandbox/'projects/sample';(p/'profiles').mkdir(parents=True);(p/'initialized').touch()
  (p/'project.sample.config').write_text(json.dumps({'version':2,'project':'sample','roles':{'lead':'claude-work','builder':'codex-work'}}))
  result=subprocess.run(['python3',sandbox/'agent-connector/routing/project-team.py','start','sample'],env=ENV,capture_output=True,text=True)
  assert result.returncode!=0 and 'Authentication required before starting ANY' in result.stderr
  run(['systemctl','--user','daemon-reload'])
  for name in NAMES:
   run(['systemctl','--user','start','assistant-connector@'+name+'.target']);wait_state(name,True)
  a,b=NAMES
  # Shared artifacts are writable by workers (also hidden ones); private readers have no shared mount.
  for name,role in [(a,'teamleader'),(a,'builder'),(a,'reviewer'),(b,'architect'),(b,'scribe')]:
   run(['podman','exec','acp-'+name+'-'+role,'sh','-c','printf offline-shared > /workspace/shared/'+role])
  read=subprocess.check_output(['podman','exec','acp-'+a+'-reviewer','cat','/workspace/shared/builder'],env=ENV,text=True);assert read=='offline-shared'
  read=subprocess.check_output(['podman','exec','acp-'+b+'-coder','cat','/workspace/shared/scribe'],env=ENV,text=True);assert read=='offline-shared'
  # Custom roster: only visible roles are registered; the roster names them and the team leader, not the hidden worker.
  with sqlite3.connect(ACCOUNT_HOME/'projects'/b/'db.sqlite') as db:
   registered={row[0] for row in db.execute('select name from agents where removed_at IS NULL')}
  assert registered=={'architect','coder','security'},registered
  lead=(ACCOUNT_HOME/'projects'/b/'profiles/architect/workspace/CLAUDE.md').read_text()
  assert 'architect (team leader), coder, security.' in lead and 'scribe' not in lead
  assert 'Collaboration roles' not in (ACCOUNT_HOME/'projects'/b/'profiles/scribe/workspace/CLAUDE.md').read_text()
  for reader in ['observer','summarizer']:
   data=json.loads(subprocess.check_output(['podman','inspect','acp-'+a+'-'+reader],env=ENV,text=True))[0]
   assert not any(m['Destination']=='/workspace/shared' for m in data['Mounts'])
   assert any(m['Destination']=='/context' and not m['RW'] for m in data['Mounts'])
   assert not (ACCOUNT_HOME/'projects'/a/'profiles'/reader/'home/mcp.json').exists()
  assert (ACCOUNT_HOME/'projects'/a/'operator-reports/SUMMARY.md').is_file()
  assert not (ACCOUNT_HOME/'projects'/b/'workspace/builder').exists()
  private=ACCOUNT_HOME/'projects'/b/'profiles/scribe/home/private-fixture';private.write_text('offline-private')
  hidden=subprocess.run(['podman','exec','acp-'+b+'-coder','test','-e','/workspace/shared/private-fixture'],env=ENV);assert hidden.returncode!=0
  assert os.stat(ACCOUNT_HOME/'projects'/a/'db.sqlite').st_ino!=os.stat(ACCOUNT_HOME/'projects'/b/'db.sqlite').st_ino
  watcher=subprocess.Popen([str(TEAM),'watch',a,'-f'],env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,bufsize=1)
  sel=selectors.DefaultSelector();sel.register(watcher.stdout,selectors.EVENT_READ)
  assert sel.select(5);assert 'Live worker discussion' in watcher.stdout.readline()
  # Snapshot streaming start; request delivery uses admin only within our test broker.
  response=rpc(a,{'kind':'tell','from':'builder','to':'reviewer','text':'OFFLINE_PROJECT_EVENT','urgent':False});assert response['kind']!='error'
  # One message = header line, text (any number of lines), closing line
  # (format_watch_message). Read the whole block up to the closing line.
  # select() sees only the OS pipe; the first readline() buffers the whole
  # message in Python, so wait with select() for the first line only and read
  # the rest directly, bounded by an alarm so the test cannot hang.
  assert sel.select(5);block=[watcher.stdout.readline()]
  signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('watch block incomplete: '+repr(block))))
  signal.alarm(10)
  try:
   while 'end of' not in block[-1]:
    assert len(block)<50,block
    block.append(watcher.stdout.readline())
  finally:signal.alarm(0)
  assert 'builder -> reviewer' in block[0] and any('OFFLINE_PROJECT_EVENT' in line for line in block[1:-1]),block
  with sqlite3.connect(ACCOUNT_HOME/'projects'/b/'db.sqlite') as db:assert db.execute('select count(*) from messages').fetchone()[0]==0
  run([TEAM,'stop',a]);wait_state(a,False);wait_state(b,True)
  run(['systemctl','--user','restart','assistant-connector@'+b+'.target']);wait_state(b,True)
  with sqlite3.connect(ACCOUNT_HOME/'projects'/a/'db.sqlite') as db:assert db.execute('select count(*) from messages').fetchone()[0]==1
  remaining=subprocess.check_output(['podman','ps','--format','{{.Names}}'],env=ENV,text=True)
  assert set(baseline.splitlines())<=set(remaining.splitlines())
  print('Version 1 config and config error message, default team and custom roster with hidden worker, missing-auth refusal, dummy harnesses, shared read/write and private reader isolation, live stream, stop/restart isolation and persistent SQLite passed; no native provider or model invoked.')
 finally:
  if watcher:
   watcher.terminate()
   try:watcher.wait(timeout=5)
   except subprocess.TimeoutExpired:watcher.kill();watcher.wait()
  for name in made:
   subprocess.run(['systemctl','--user','stop','assistant-connector@'+name+'.target'],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   containers=subprocess.check_output(['podman','ps','--all','--format','{{.Names}}'],env=ENV,text=True).splitlines()
   owned=[c for c in containers if c.startswith('acp-'+name+'-')]
   if owned:subprocess.run(['podman','rm','--force',*owned],env=ENV,check=True,stdout=subprocess.DEVNULL)
  for d in dropins:shutil.rmtree(d)
  subprocess.run(['systemctl','--user','daemon-reload'],env=ENV,check=True)
  for name in made:
   shutil.rmtree(ACCOUNT_HOME/'projects'/name)
  if sandbox is not None:shutil.rmtree(sandbox)
if __name__=='__main__':main()
