#!/usr/bin/env python3
"""Local checks of cli-versions.py without network, Podman or an installation:
version comparison, the state file (atomic, mode 0600, the deployment's JSON
form), the image name, and that a failed or unneeded update keeps the recorded
version. Run: python3 app/routing/validate_cli_versions.py
"""
import importlib.util,json,os,pathlib,stat,tempfile

spec=importlib.util.spec_from_file_location('cli_versions',pathlib.Path(__file__).with_name('cli-versions.py'))
cli=importlib.util.module_from_spec(spec);spec.loader.exec_module(cli)


def expect_error(function,*args):
    try:function(*args)
    except ValueError:return
    raise AssertionError(function.__name__+' accepted '+repr(args))


def main():
    assert cli.newer('2.1.357','2.1.292') and cli.newer('0.180.0','0.160.1') and cli.newer('1.10','1.9')
    assert not cli.newer('2.1.292','2.1.292') and not cli.newer('1.3.1','1.6.3')
    for bad in ['1.2.3-beta','v1.2','1.2/../x','',None]:expect_error(cli.release_numbers,bad)
    with tempfile.TemporaryDirectory() as root:
        root=pathlib.Path(root);(root/'conf').mkdir();(root/'agent-connector/build').mkdir(parents=True)
        expect_error(cli.recorded,root)
        # The form of the deployment's copy (to_nice_json): indent 4, sorted keys.
        start={'antigravity':'1.6.3','claude':'2.1.292','codex':'0.160.1','gemini':'0.63.0','mistral':'2.26.0'}
        cli.state_path(root).write_text(json.dumps(start,indent=4,sort_keys=True)+'\n')
        (cli.manifest_path(root)).write_text(json.dumps({'revision':'r2','images':{},'registries':{}}))
        assert cli.image_name(root,'claude')=='localhost/assistant-connector-claude:2.1.292-r2'
        cli.record(root,'claude','2.1.357')
        assert stat.S_IMODE(os.stat(cli.state_path(root)).st_mode)==0o600
        assert cli.state_path(root).read_text()==json.dumps(dict(start,claude='2.1.357'),indent=4,sort_keys=True)+'\n'
        assert not list((root/'conf').glob('*.tmp-*'))
        # No build for the same version; a failed lookup only warns.
        built=[]
        cli.build_image=lambda *args:built.append(args)
        cli.latest=lambda manifest,name:('2.1.357',None)
        cli.update(root,{'claude'})
        def offline(manifest,name):raise OSError('network unreachable')
        cli.latest=offline
        cli.update(root,{'codex','antigravity'})
        assert not built and cli.recorded(root)==dict(start,claude='2.1.357')
        # A failed build keeps the recorded version.
        def broken(*args):raise ValueError('podman build failed')
        cli.build_image=broken
        cli.latest=lambda manifest,name:('0.180.0',None)
        cli.update(root,{'codex'})
        assert cli.recorded(root)['codex']=='0.160.1'
    print('PASSED: cli-versions.py version comparison, state file, image name and update fallbacks.')


if __name__=='__main__':main()
