import contextlib, io, json, os, plistlib, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import cage_guard, configure, team


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.temp=Path(tmp.name).resolve()

    def test_fresh_setup_and_install(self):
        root=self.temp/'research work'
        root.mkdir()
        tools={'codex':Path(sys.executable),'agy':Path(sys.executable)}
        configure.setup_clients(root,tools)
        cfg=root/'var/config.json'
        conf=json.loads(cfg.read_text())
        self.assertEqual(set(conf['members']),{'codex','antigravity'})
        self.assertEqual(conf['tested'],{})
        self.assertIn('--sandbox',conf['members']['antigravity']['cmd'])
        configure.setup_clients(root,tools)
        self.assertTrue((root/'bin/codex').is_file())
        cfg.write_text('{}')
        with self.assertRaises(ValueError):configure.setup_clients(root,tools)
        self.assertEqual(cfg.read_text(),'{}')
        (self.temp/'.claude-cage').mkdir()
        configure.install_plugin(ROOT,self.temp)
        script=self.temp/'.claude-cage/plugins/agent-cast/server.py'
        msg='{"id":1,"method":"tools/list"}\n'
        result=subprocess.check_output([sys.executable,'-I','-B',str(script)],input=msg,text=True,cwd=self.temp)
        self.assertEqual(json.loads(result)['result']['tools'][0]['name'],'agent_cast')
        configure.install_plugin(ROOT,self.temp,upgrade=True)
        script.write_text('local changes')
        with self.assertRaises(ValueError):configure.install_plugin(ROOT,self.temp,upgrade=True)
        with self.assertRaises(ValueError):configure.install_plugin(ROOT,self.temp)
        self.assertEqual(script.read_text(),'local changes')

    def test_launcher_rejects_retired_or_unknown_commands_without_dispatch(self):
        # A stale or mistyped shortcut must never submit a paid request.
        script=self.temp/'Agent Cast.command'
        shutil.copy(ROOT/script.name,script)
        (self.temp/'team.py').write_text("raise SystemExit('dispatched')")
        for line in ('/demo',' /demo','/wrong','/work','/work     ',''):
            r=subprocess.run(['/bin/zsh','-f',str(script)],input=line+'\n',text=True,capture_output=True)
            self.assertNotIn('dispatched',r.stderr,line)
            self.assertIn('没有调用模型',r.stdout,line)

    def test_launcher_passes_task_as_data(self):
        script=self.temp/'Agent Cast.command'
        shutil.copy(ROOT/script.name,script)
        (self.temp/'team.py').write_text('import sys,json\nprint(json.dumps([sys.argv[1:],sys.stdin.read(),sys.flags.isolated]))')
        for prefix,args in [('',[]),('/work ',['--work'])]:
            text='A vs. B $(whoami) *'
            r=subprocess.run(['/bin/zsh','-f',str(script)],input=prefix+text+'\n',text=True,capture_output=True,check=True)
            self.assertEqual(json.loads(r.stdout.splitlines()[-1]),[args,text+'\n',1])

    def test_login_item(self):
        app=self.temp/'Cast Meter.app'
        exe=app/'Contents/MacOS/CastMeter'
        exe.parent.mkdir(parents=True)
        exe.touch()
        (self.temp/'meter').mkdir()
        shutil.copy(ROOT/'meter'/configure.PLIST,self.temp/'meter')
        configure.login_item(self.temp,self.temp)
        item=plistlib.loads((self.temp/'Library/LaunchAgents'/configure.PLIST).read_bytes())
        self.assertEqual(item['ProgramArguments'],['/usr/bin/open','-g',str(app)])
        self.assertTrue(item['RunAtLoad'])
        dest=self.temp/'Library/LaunchAgents'/configure.PLIST
        item['ProgramArguments'][-1]=str(self.temp/'三家额度.app')
        dest.write_bytes(plistlib.dumps(item,fmt=plistlib.FMT_BINARY))
        configure.login_item(self.temp,self.temp)
        self.assertEqual(plistlib.loads(dest.read_bytes())['ProgramArguments'][-1],str(app))
        item['KeepAlive']=True
        dest.write_bytes(plistlib.dumps(item))
        with self.assertRaises(ValueError):configure.login_item(self.temp,self.temp)
        self.assertEqual(plistlib.loads(dest.read_bytes()),item)

    def test_standalone_closed(self):
        with patch.object(team.shared,'ready',side_effect=team.shared.Stop('offline')),patch.object(team.subprocess,'run') as run:
            with self.assertRaises(RuntimeError):team.claude('sample',{})
            run.assert_not_called()

    def test_no_automatic_guest_share(self):
        guest=self.temp/'.claude-cage-downloads'
        profile=self.temp/'.claude-cage'
        guest.mkdir()
        profile.mkdir()
        (profile/'environment.json').write_text(json.dumps(dict(directory=str(guest))))
        cfg=profile/'projects.json'
        for paths in [[],[str(guest),str(self.temp)],[str(guest),str(guest/'sub')]]:
            cfg.write_text(json.dumps(dict(paths=paths)))
            with self.assertRaises(ValueError):cage_guard.empty_guest(self.temp)
        cfg.write_text(json.dumps(dict(paths=[str(guest)])))
        self.assertEqual(cage_guard.empty_guest(self.temp),guest)
        (guest/'.DS_Store').symlink_to(cfg)
        with self.assertRaises(ValueError):cage_guard.empty_guest(self.temp)

    def test_guard_and_submission(self):
        for example in ['２００１:db8::1','/private/test','user@example.org','api_key=sample','https://example.org']:
            with self.assertRaises(ValueError):team.checked(example)
        f=self.temp/'data.py'
        f.write_text('\n# result\nif True:\n    pass\n')
        self.assertEqual(team.submitted_code(self.temp),{'data.py':f.read_text()})

    def test_install_from_instructions_without_models(self):
        # Use a private home, stand-in CLIs and the same two commands a new user runs.
        root=self.temp/'agent-cast-research'
        root.mkdir()
        shutil.copy(ROOT/'configure.py',root)
        shutil.copytree(ROOT/'native/agent-cast',root/'native/agent-cast')
        env=dict(os.environ,HOME=str(self.temp),PATH=str(self.temp) + os.pathsep + os.defpath)
        for tool in ('codex','agy'):
            (self.temp/tool).symlink_to('/usr/bin/false')
        args=[sys.executable,'-I','-B','configure.py']
        def setup(*flags):
            return subprocess.run(args+list(flags),cwd=root,env=env,text=True,capture_output=True)
        self.assertEqual(setup().returncode,0)
        self.assertNotEqual(setup('--install-plugin').returncode,0)
        (self.temp/'.claude-cage').mkdir()
        self.assertEqual(setup('--install-plugin').returncode,0)
        self.assertTrue((self.temp/'.claude-cage/plugins/agent-cast/server.py').is_file())
        self.assertFalse(configure.copy_opted_in(root))
        self.assertFalse(list((root/'runs').iterdir()))

    def test_rehearsal_without_models(self):
        # Execute the complete coordinator and real upstream CLI with local fixture workers.
        root=self.temp
        (root/'var').mkdir()
        cfg=configure.configuration(root)
        for name,member in cfg['members'].items():
            member['cmd']=[sys.executable,'-I','-B',str(ROOT/'tests/fixture_worker.py'),name]
        config=root/'var/config.json'
        config.write_text(json.dumps(cfg))
        def orchestrate(prompt,payload):
            snap,=(root/'var/activity').glob('*.json')
            state=json.loads(snap.read_text())
            if 'answers' not in payload:
                self.assertEqual(state['phase'],'planning')
                result=json.dumps(dict(initial='已独立计算',codex='核对均值',antigravity='复核缺失值'))
            else:
                self.assertEqual(state['phase'],'reviewing')
                self.assertEqual({v["state"] for v in state['members'].values()},{'done'})
                self.assertEqual(set(payload['answers']),set(team.WORKERS))
                self.assertIn('保留零',payload['answers']['antigravity'])
                self.assertIn(format((.8+.9+0)/3,'.4f'),payload['answers']['codex'])
                result=' '.join(payload['answers'].values())
            return dict(model=['fixture'],result=result)
        with patch.multiple(team,ROOT=root,CONFIG=config,claude=orchestrate),contextlib.redirect_stdout(io.StringIO()):
            run=team.launch('虚构数据 A=0.8，B 缺失，C=0.9，D=0，计算非空均值。')
        snap,=(root/'var/activity').glob('*.json')
        self.assertEqual(json.loads(snap.read_text())['phase'],'complete')
        self.assertIn('0.5667',(run/'RESULT.md').read_text())
        self.assertTrue((run/'codex.json').is_file())
        self.assertTrue((run/'antigravity.json').is_file())

if __name__=='__main__':unittest.main()
