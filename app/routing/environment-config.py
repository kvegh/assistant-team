"""One non-secret environment per Linux user; project assignment is authoritative."""
import collections
import importlib.util
import json
import os
import pathlib
import re
import subprocess

import yaml

PROFILES = {vendor+'-'+context: {'vendor': vendor, 'context': context,
    'auth': 'vertex' if vendor in ['claude','gemini'] and context == 'work' else 'account'}
    for vendor in ['claude','gemini','codex','mistral'] for context in ['work','priv']}
# Reserved hidden report roles (passive-readers.py); they require a Claude profile.
REPORT_ROLES = ['summarizer','observer']
MAX_ROLES = 12
# Role names form container names (acp-<project>-<role>) and socket paths
# (projects/<project>/profiles/<role>/ipc/agent.sock). 19 characters is the
# longest former role name (corporate-connector), which project-names.py uses
# for its Unix socket length check, so that check stays valid.
ROLE_NAME = re.compile(r'[a-z0-9]([a-z0-9-]{0,17}[a-z0-9])?')
# Default team of `team create-project` (version 2). A role leads only when it
# is marked `teamleader: true` (user decision 2026-12-22); the default team
# marks its role "teamleader".
DEFAULT_TEAM = {'teamleader':{'agent_profile':'claude-work','teamleader':True},'builder':'codex-work',
                'reviewer':'gemini-work','summarizer':'claude-work','observer':'claude-work'}
# Version 1 files: the eight fixed roles, read as version 2 without a team
# leader (they have no mark). The two former connector roles are skipped: they
# were placeholders without tools, and starting them as normal workers would
# give old projects new capabilities nobody asked for.
V1_ROLES = ['orchestrator','builder','investigator','challenger','summarizer','observer','private-connector','corporate-connector']
V1_SKIPPED = ['private-connector','corporate-connector']
# The builder uses codex-work: codex-priv is no longer used (user decision
# 2026-12-23; the profile stays installed).
V1_DEFAULTS = dict(zip(V1_ROLES, ['claude-work','codex-work','claude-work','gemini-work','claude-work','claude-work','claude-priv','claude-work']))
# One configured role; profile is None only for an unassigned version 1 role.
Role = collections.namedtuple('Role','name profile visible report lead')


def paths(root):
    source=pathlib.Path(__file__).resolve().with_name('install-paths.py')
    if not source.exists():source=pathlib.Path(__file__).resolve().parents[3]/'lib/install-paths.py'
    spec=importlib.util.spec_from_file_location('installation_paths',source)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.Paths(root)


def atomic(path, data, text=None):
    """Write JSON (or the given text) atomically with mode 0600."""
    path = pathlib.Path(path)
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    temporary = path.with_name(path.name+'.tmp-'+str(os.getpid()))
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, 'w') as file:
            if text is None:json.dump(data, file, indent=2);file.write('\n')
            else:file.write(text)
            file.flush();os.fsync(file.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def environment(home):
    path = paths(home).environment
    if not path.exists():
        atomic(path, {'version': 1, 'profiles': {name: {'enabled': (paths(home).model(name)/'.native-install.json').is_file()} for name in PROFILES}})
    data = json.loads(path.read_text())
    if set(data) != {'version','profiles'} or data['version'] != 1 or set(data['profiles']) != set(PROFILES):
        raise ValueError('conf/environment.conf must contain version 1 and the eight supported profiles')
    if any(set(value) != {'enabled'} or type(value['enabled']) is not bool for value in data['profiles'].values()):
        raise ValueError('Each environment profile must contain only a boolean enabled field')
    return data


def project_name_validator():
    source=pathlib.Path(__file__).resolve().with_name('project-names.py')
    if not source.exists():source=pathlib.Path(__file__).resolve().parents[3]/'lib/project-names.py'
    spec=importlib.util.spec_from_file_location('project_names',source)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.validate


class UniqueKeyLoader(yaml.SafeLoader):
    """Safe YAML loader that refuses duplicate keys (PyYAML keeps the last one)."""
    def construct_mapping(self, node, deep=False):
        keys=[self.construct_object(key,deep=deep) for key,_ in node.value]
        duplicates=sorted({str(key) for key in keys if keys.count(key)>1})
        if duplicates:raise yaml.constructor.ConstructorError(None,None,'duplicate key '+', '.join(duplicates),node.start_mark)
        return super().construct_mapping(node,deep=deep)


def read_config(path):
    """Load a project config (YAML; existing JSON files are valid YAML too).
    Name the file in every error, refuse duplicate keys."""
    try:return yaml.load(pathlib.Path(path).read_text(),Loader=UniqueKeyLoader)
    except yaml.YAMLError as error:raise ValueError(str(path)+': invalid YAML: '+str(error).replace('\n',' ')) from None
    except OSError as error:raise ValueError(str(path)+': cannot read: '+error.strerror) from None


def write_config(path, data):
    """Write a project config as YAML in key order, atomically, mode 0600."""
    atomic(path,data,text=yaml.safe_dump(data,sort_keys=False,default_flow_style=False))


def role_entry(role, value):
    """A role value is a profile name, or a mapping with agent_profile and
    optional visible and teamleader. The key "profile" of configs before
    2.10.0 is still read. Returns (profile, visible, teamleader)."""
    if isinstance(value,str):return value,role not in REPORT_ROLES,False
    keys=set(value) if isinstance(value,dict) else set()
    names=keys&{'agent_profile','profile'}
    if not isinstance(value,dict) or len(names)!=1 or not keys<={'agent_profile','profile','visible','teamleader'}:
        raise ValueError('role '+role+' needs a profile name or a mapping with "agent_profile" and optional "visible" and "teamleader"')
    profile=value[names.pop()]
    visible=value.get('visible',role not in REPORT_ROLES)
    teamleader=value.get('teamleader',False)
    if type(visible) is not bool:raise ValueError('role '+role+': "visible" must be true or false')
    if type(teamleader) is not bool:raise ValueError('role '+role+': "teamleader" must be true or false')
    if not isinstance(profile,str):raise ValueError('role '+role+': "agent_profile" must be a profile name')
    return profile,visible,teamleader


def version1_team(roles):
    """Read the eight fixed roles as version 2 without a team leader; connectors are skipped."""
    if not isinstance(roles,dict) or set(roles)!=set(V1_ROLES):
        raise ValueError('version 1 requires exactly the eight roles '+', '.join(V1_ROLES)
                         +'; for your own roles use "version": 2')
    team=[]
    for role in V1_ROLES:
        profile=roles[role]
        if profile is not None and profile not in PROFILES:raise ValueError('role '+role+': unsupported profile '+str(profile))
        if role in V1_SKIPPED:continue
        team.append(Role(role,profile,role not in REPORT_ROLES,role in REPORT_ROLES,False))
    return team


def version2_team(roles):
    if not isinstance(roles,dict) or not 1<=len(roles)<=MAX_ROLES:
        raise ValueError('"roles" must be a mapping with 1 to '+str(MAX_ROLES)+' roles')
    team=[];compact={}
    for role,value in roles.items():
        if not ROLE_NAME.fullmatch(role):
            raise ValueError('invalid role name '+json.dumps(role)+': use 1-19 lowercase letters, digits or inner hyphens')
        # Prompt headers like [Role: Code Review] match names without hyphens.
        key=role.replace('-','')
        if key in compact:raise ValueError('role names '+compact[key]+' and '+role+' differ only by hyphens')
        compact[key]=role
        profile,visible,teamleader=role_entry(role,value)
        if profile not in PROFILES:
            raise ValueError('role '+role+': unknown profile '+json.dumps(profile)+'; use one of '+', '.join(PROFILES))
        report=role in REPORT_ROLES
        if report and visible:raise ValueError('role '+role+' is a hidden report role; it cannot be visible')
        if report and PROFILES[profile]['vendor']!='claude':raise ValueError('report role '+role+' requires a Claude profile')
        if teamleader and (report or not visible):
            raise ValueError('role '+role+' is the team leader and must be a visible worker')
        team.append(Role(role,profile,visible,report,teamleader))
    leaders=[role.name for role in team if role.lead]
    if len(leaders)>1:raise ValueError('only one role may be the team leader: '+', '.join(leaders))
    return team


def validate_config(data, path, name):
    """Return the ordered team of a version 1 or 2 project config."""
    try:
        if not isinstance(data,dict) or set(data)!={'version','project','roles'}:
            # A mapping is required; an empty or scalar file is refused here.
            raise ValueError('requires exactly the keys "version", "project" and "roles"')
        if data['project']!=name:raise ValueError('"project" must be '+json.dumps(name))
        if type(data['version']) is not int or data['version'] not in [1,2]:raise ValueError('"version" must be 2 (or 1 for the eight fixed roles)')
        return version1_team(data['roles']) if data['version']==1 else version2_team(data['roles'])
    except ValueError as error:raise ValueError(str(path)+': '+str(error)) from None


def default_team(env):
    """Default roles; a disabled default falls back to the vendor's other enabled profile."""
    enabled=[p for p in PROFILES if env['profiles'][p]['enabled']]
    roles={}
    for role,value in DEFAULT_TEAM.items():
        default=value['agent_profile'] if isinstance(value,dict) else value
        choices=[p for p in enabled if PROFILES[p]['vendor']==PROFILES[default]['vendor']]
        # Without an enabled alternative the disabled default stays; `team start` names it.
        chosen=default if default in enabled else next(iter(choices),default)
        roles[role]=dict(value,agent_profile=chosen) if isinstance(value,dict) else chosen
    return roles


def legacy_project(home, name, env):
    """Version 1 config for a project from before project configs existed."""
    enabled = [p for p in PROFILES if env['profiles'][p]['enabled']]
    roles = {}
    for role, default in V1_DEFAULTS.items():
        choices = [p for p in enabled if PROFILES[p]['vendor'] == PROFILES[default]['vendor']]
        roles[role] = default if default in enabled else (None if role in V1_SKIPPED else next(iter(choices), None))
    # Preserve a legacy prompt's explicit account decision once, without retaining a second authority.
    prompt = pathlib.Path(home)/'projects'/name/'assistant-prompt.md'
    if prompt.exists():
        text = prompt.read_text(); current = None; output = []
        for line in text.splitlines(keepends=True):
            header = re.fullmatch(r'# Role: ([a-z-]+)\s*',line.strip())
            if header:current=header.group(1)
            match = re.fullmatch(r'Account:\s*(priv|work)\s*',line.strip())
            if match and current in V1_DEFAULTS:
                roles[current]=PROFILES[V1_DEFAULTS[current]]['vendor']+'-'+match.group(1)
                continue
            output.append(line)
        if ''.join(output)!=text:prompt.write_text(''.join(output))
    return {'version': 1, 'project': name, 'roles': roles}


def project(home, name, create=False):
    project_name_validator()(name,home)
    path = paths(home).project_config(name)
    if not path.exists():
        env = environment(home)
        if create:write_config(path, {'version': 2, 'project': name, 'roles': default_team(env)})
        else:write_config(path, legacy_project(home, name, env))
    data = read_config(path)
    validate_config(data, path, name)
    return data


def team(home, name):
    """The project's ordered roles; at most one is marked as team leader."""
    data=project(home,name)
    return validate_config(data,paths(home).project_config(name),name)


def role_directories(project_path):
    """Roles with a profile directory, including roles later removed from the config:
    stop and cleanup must still reach their containers."""
    profiles=pathlib.Path(project_path)/'profiles'
    if profiles.is_symlink():raise ValueError('Project profile directory must not be a symlink')
    if not profiles.is_dir():return []
    return sorted(entry.name for entry in profiles.iterdir()
                  if ROLE_NAME.fullmatch(entry.name) and entry.is_dir() and not entry.is_symlink())


def ensure_profiles(project_path, roles):
    """Create the profile directory and profile.json of configured roles that have none."""
    for role in roles:
        base=pathlib.Path(project_path)/'profiles'/role.name
        if base.is_symlink():raise ValueError('Role profile directory must not be a symlink: '+role.name)
        for directory in ['home','workspace','ipc','reports']:(base/directory).mkdir(mode=0o700,parents=True,exist_ok=True)
        if not (base/'profile.json').exists() and role.profile is not None:
            atomic(base/'profile.json',{'name':role.name,'flavour':PROFILES[role.profile]['vendor'],
                                        'visible':role.visible,'auth_directory':role.profile})


def assignments(home, name):
    env = environment(home);roles = team(home,name)
    errors = []
    for role in roles:
        if role.profile is None:errors.append(role.name+': select an enabled profile')
        elif not env['profiles'][role.profile]['enabled']:errors.append(role.name+': '+role.profile+' is disabled (team setup enables it)')
    if errors:raise ValueError('Edit '+str(paths(home).project_config(name))+': '+'; '.join(errors))
    return roles


def saved(home, profile):
    root = paths(home).model(profile)
    helper = root/'.login-result.py'
    if not helper.is_file():return False
    spec = importlib.util.spec_from_file_location('login_evidence',helper)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    definition=PROFILES[profile]
    metadata=root/'.native-install.json'
    provider=json.loads(metadata.read_text()).get('provider',definition['auth']) if metadata.is_file() else definition['auth']
    return bool(module.credential_snapshot(root,'vibe' if definition['vendor']=='mistral' else definition['vendor'],provider))


def setup(home, listing=False):
    env = environment(home)
    if listing:
        for name, definition in PROFILES.items():
            installed=(paths(home).model(name)/'.native-install.json').is_file()
            print(name+' | '+definition['vendor']+' | '+definition['auth']+' | '+('enabled' if env['profiles'][name]['enabled'] else 'disabled')+' | '+('installed' if installed else 'not installed')+' | '+('credentials saved; model access unverified' if saved(home,name) else 'credentials not confirmed'))
        return
    print('Select enabled profiles. Disabled credentials and running projects are preserved.')
    for name in PROFILES:
        current=env['profiles'][name]['enabled']
        answer=input(name+' enable? ['+('Y/n' if current else 'y/N')+'] ').strip().lower()
        if answer not in ['', 'y','yes','n','no']:raise ValueError('Answer yes or no; configuration was not changed')
        if answer:env['profiles'][name]['enabled']=answer in ['y','yes']
    atomic(paths(home).environment,env)
    for name in PROFILES:
        if not env['profiles'][name]['enabled']:continue
        if input('Run native login for '+name+' now? [y/N] ').strip().lower() in ['y','yes']:
            subprocess.run([str(paths(home).model(name)/'login')],check=False)
