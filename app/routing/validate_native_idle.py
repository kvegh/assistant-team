#!/usr/bin/env python3
"""Real native CLIs stay alive while idle under the container limits; no prompt is sent.

One disposable project gets one role per vendor that has saved credentials
(`team setup --list`); vendors without credentials are skipped with a message.
The project is started through the normal `team` path, which launches every role
(real images, memory/CPU/PID limits, launch flags and seeded credentials),
then left idle for IDLE_SECONDS. Every native pane must still be running
(`team status`: "native: running"). This catches start-up regressions such as
the Codex OOM kill at 768m. No prompt is typed, so no model request is made by
the test; the CLIs still do their own start-up traffic (authentication refresh,
catalog or plugin metadata). The project, its containers and its copied
credentials are removed afterwards; other projects are not touched.
"""
import json,os,pathlib,re,shutil,subprocess,sys,time,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
ACCOUNT_HOME=ROOT.parent
TEAM=str(ACCOUNT_HOME/'bin/team')
NAME='idle-check-'+uuid.uuid4().hex[:8]
IDLE_SECONDS=150
VENDORS=['claude','codex','gemini','mistral']
ENV=os.environ.copy();ENV['XDG_RUNTIME_DIR']='/run/user/'+str(os.getuid());ENV['DBUS_SESSION_BUS_ADDRESS']='unix:path='+ENV['XDG_RUNTIME_DIR']+'/bus'
# Test the deployed images: no CLI update at `team start` (project-team.py update_clis).
ENV['ASSISTANT_TEAM_NO_UPDATE']='1'

def team(*args,**kw):return subprocess.run([TEAM,*args],env=ENV,check=True,text=True,**kw)

def credentialed_profiles():
    """First profile with saved credentials per vendor, from `team setup --list`."""
    chosen={}
    for line in team('setup','--list',capture_output=True).stdout.splitlines():
        fields=[field.strip() for field in line.split('|')]
        if len(fields)==6 and fields[1] in VENDORS and fields[3]=='enabled' and fields[4]=='installed' and fields[5].startswith('credentials saved'):
            chosen.setdefault(fields[1],fields[0])
    return chosen

def main():
    profiles=credentialed_profiles()
    for vendor in VENDORS:
        if vendor not in profiles:print('SKIP '+vendor+': no enabled profile with saved credentials')
    if not profiles:
        print('SKIP: no profile has saved credentials; native idle check not run');return 0
    roles={'idle-'+vendor:profile for vendor,profile in profiles.items()}
    path=ACCOUNT_HOME/'projects'/NAME
    try:
        team('create-project',NAME,stdout=subprocess.DEVNULL)
        (path/('project.'+NAME+'.config')).write_text(json.dumps({'version':2,'project':NAME,'roles':roles}))
        sections=''.join('[Role: '+role+']\nIdle start-up check; no work.\n\n' for role in roles)
        (path/'assistant-prompt.md').write_text('[Project]\nIdle start-up check; no work.\n\n'+sections)
        # start runs launch-all (systemd oneshot): every role's native CLI is launched.
        team('start',NAME,stdout=subprocess.DEVNULL)
        time.sleep(IDLE_SECONDS)
        status=team('status',NAME,capture_output=True).stdout
        failed=[]
        for role,profile in roles.items():
            line=next((l for l in status.splitlines() if re.match(re.escape(role)+r'( \([a-z]+\))?: ',l)),'')
            print(('PASS ' if '/ native: running /' in line else 'FAIL ')+role+' ('+profile+'): '+(line or 'no status line'))
            if '/ native: running /' not in line:failed.append(role)
        if failed:
            print('FAILED: native CLI not running after '+str(IDLE_SECONDS)+' s: '+', '.join(failed));return 1
        print('PASSED: '+', '.join(roles)+' still running after '+str(IDLE_SECONDS)+' s idle; no prompt sent.')
        return 0
    finally:
        # Normal removal first; force-remove only this test's containers and files if it fails.
        if subprocess.run([TEAM,'destroy',NAME],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:
            subprocess.run(['systemctl','--user','stop','assistant-connector@'+NAME+'.target'],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            names=subprocess.check_output(['podman','ps','--all','--format','{{.Names}}'],env=ENV,text=True).splitlines()
            owned=[c for c in names if c.startswith('acp-'+NAME+'-')]
            if owned:subprocess.run(['podman','rm','--force',*owned],env=ENV,stdout=subprocess.DEVNULL)
            shutil.rmtree(path,ignore_errors=True)
            print('WARNING: team destroy failed for '+NAME+'; its containers and files were force-removed')

if __name__=='__main__':sys.exit(main())
