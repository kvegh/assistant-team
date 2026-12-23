"""Newest native CLIs for the team (user decisions 2026-12-23: no pinned CLI
versions; the host updates them before the roles start).

`team start` and `team restart` call update() for the CLIs that the project's
roles use. It asks the npm registry, PyPI or the Antigravity update manifest
for the newest release; when that is newer than the recorded version, it
builds a new harness image (Antigravity: downloads the new binary), records
the new version and keeps the previous image as a fallback. Every failure is
reported as a warning and the recorded version stays in use: an update never
blocks a start.

Files below the installation root (~/ac-agents), written by the deployment
and afterwards by update():
  conf/cli-versions.json                    version per CLI the team runs (0600)
  agent-connector/build/build-manifest.json build inputs, the same as the
                                            deployment's tasks/images.yml
"""
import hashlib, json, os, pathlib, re, shutil, subprocess, tarfile, tempfile, urllib.request

# Short limits: a slow registry must not hold up the start for long.
LOOKUP_TIMEOUT = 10
DOWNLOAD_TIMEOUT = 900
BUILD_TIMEOUT = 1800
# Versions come from the network and become image tags and directory names:
# accept plain dotted release numbers only.
VERSION = re.compile(r'\d+(\.\d+)*')
ANTIGRAVITY_DOWNLOADS = 'https://storage.googleapis.com/antigravity-public/'


def state_path(root):return pathlib.Path(root)/'conf/cli-versions.json'
def manifest_path(root):return pathlib.Path(root)/'agent-connector/build/build-manifest.json'
def antigravity_directory(root):return pathlib.Path(root)/'model-environments/gemini-priv/.install/antigravity'


def read(path):
    try:return json.loads(pathlib.Path(path).read_text())
    except (OSError,ValueError) as error:
        raise ValueError(str(path)+' is missing or invalid; rerun the deployment ('+str(error)+')') from error


def recorded(root):
    """Version per CLI (claude, codex, gemini, mistral, antigravity) the team runs now."""
    return read(state_path(root))


def record(root, name, version):
    """Store one new version atomically, mode 0600 (same JSON form as the deployment writes)."""
    versions=recorded(root);versions[name]=version
    path=state_path(root);temporary=path.with_name(path.name+'.tmp-'+str(os.getpid()))
    descriptor=os.open(temporary,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(descriptor,'w') as file:
        json.dump(versions,file,indent=4,sort_keys=True);file.write('\n')
    os.replace(temporary,path)


def image_name(root, flavour, version=None):
    """localhost/assistant-connector-<flavour>:<CLI version>-<image revision>."""
    revision=read(manifest_path(root))['revision']
    return 'localhost/assistant-connector-'+flavour+':'+(version or recorded(root)[flavour])+'-'+revision


def release_numbers(version):
    if not isinstance(version,str) or not VERSION.fullmatch(version):raise ValueError('unexpected version '+repr(version))
    return tuple(int(part) for part in version.split('.'))


def newer(candidate, current):
    """True when candidate is a higher release than current."""
    return release_numbers(candidate)>release_numbers(current)


def fetch_json(url):
    with urllib.request.urlopen(url,timeout=LOOKUP_TIMEOUT) as response:return json.load(response)


def latest(manifest, name):
    """Newest release of one CLI: (version, Antigravity release or None)."""
    if name=='antigravity':
        release=fetch_json(manifest['antigravity_manifest'])
        return release['version'],release
    image=manifest['images'][name]
    data=fetch_json(manifest['registries'][image['registry']]%image['package'])
    return (data['info']['version'] if image['registry']=='pypi' else data['version']),None


def build_image(root, manifest, flavour, version):
    """podman build with the arguments of the deployment's tasks/images.yml, then check the CLI version."""
    image=manifest['images'][flavour];build=manifest['build_dir'];name=image_name(root,flavour,version)
    if subprocess.run(['podman','image','exists',name]).returncode:
        result=subprocess.run(['podman','build','--tag',name,'--file',build+'/'+image['containerfile'],
                               '--build-arg','BASE_IMAGE='+manifest['base_image'],'--build-arg','PACKAGE='+image['package'],
                               '--build-arg','PACKAGE_VERSION='+version,build],
                              capture_output=True,text=True,timeout=BUILD_TIMEOUT)
        if result.returncode:
            raise ValueError('podman build failed: '+' | '.join((result.stderr or result.stdout).strip().splitlines()[-5:]))
    check=subprocess.run(['podman','run','--rm','--network=none',name,image['command'],'--version'],
                         capture_output=True,text=True,timeout=120)
    if check.returncode or version not in check.stdout:raise ValueError('the new image does not report version '+version)


def install_antigravity(root, release):
    """Download the release to gemini-priv/.install/antigravity/<version>/antigravity, checked with its SHA-512."""
    version=release['version'];target=antigravity_directory(root)/version
    if (target/'antigravity').is_file():return
    if not release['url'].startswith(ANTIGRAVITY_DOWNLOADS):raise ValueError('unexpected download address '+release['url'])
    with tempfile.TemporaryDirectory(dir=antigravity_directory(root)) as temporary:
        archive=pathlib.Path(temporary)/'cli.tar.gz';digest=hashlib.sha512()
        with urllib.request.urlopen(release['url'],timeout=DOWNLOAD_TIMEOUT) as response,archive.open('wb') as file:
            for chunk in iter(lambda:response.read(1<<20),b''):
                digest.update(chunk);file.write(chunk)
        if digest.hexdigest()!=release['sha512'].lower():raise ValueError('SHA-512 of the download does not match the manifest')
        staged=pathlib.Path(temporary)/'antigravity'
        with tarfile.open(archive) as tar:
            member=tar.getmember('antigravity')
            if not member.isfile():raise ValueError('the archive has no antigravity file')
            with tar.extractfile(member) as source,staged.open('wb') as file:shutil.copyfileobj(source,file)
        staged.chmod(0o700)
        target.mkdir(mode=0o700,exist_ok=True)
        os.replace(staged,target/'antigravity')


def remove_old_images(flavour, keep):
    """Remove other tags of this harness image; podman refuses tags that containers still use."""
    repository='localhost/assistant-connector-'+flavour
    tags=subprocess.run(['podman','images','--format','{{.Tag}}',repository],capture_output=True,text=True).stdout.split()
    for tag in tags:
        if tag not in keep and tag!='<none>':
            subprocess.run(['podman','rmi',repository+':'+tag],capture_output=True)


def remove_old_antigravity(root, keep):
    """Remove other Antigravity versions; the login copy's version (.native-install.json) stays."""
    keep=set(keep)|{read(pathlib.Path(root)/'model-environments/gemini-priv/.native-install.json').get('version')}
    for directory in antigravity_directory(root).iterdir():
        if directory.name not in keep and VERSION.fullmatch(directory.name) and directory.is_dir() and not directory.is_symlink():
            shutil.rmtree(directory)


def update(root, names):
    """Bring each CLI in names to its newest release; warn and keep the recorded version on any failure."""
    try:manifest=read(manifest_path(root));versions=recorded(root)
    except ValueError as error:
        print('WARNING: CLI update skipped: '+str(error),flush=True);return
    for name in sorted(names):
        current=versions.get(name)
        try:
            version,release=latest(manifest,name)
            if current and not newer(version,current):continue
            release_numbers(version)
            print('CLI update: '+name+' '+str(current)+' -> '+version+(': downloading' if release else ': building the image (some minutes)')+' ...',flush=True)
            if release:install_antigravity(root,release)
            else:build_image(root,manifest,name,version)
            record(root,name,version)
            print('CLI update: '+name+' '+version+' ready',flush=True)
        # Deliberately broad: network, registry, build and disk errors all mean
        # "start with the recorded version" (user decision: never block the start).
        except Exception as error:
            print('WARNING: CLI update of '+name+' failed; the team uses '+str(current)+': '+str(error),flush=True)
            continue
        # Disk space: older versions go, the new and the previous one stay (fallback).
        try:
            if release:remove_old_antigravity(root,[version,current])
            else:remove_old_images(name,[version+'-'+manifest['revision'],str(current)+'-'+manifest['revision']])
        except (OSError,ValueError) as error:
            print('WARNING: older '+name+' versions were not removed: '+str(error),flush=True)
