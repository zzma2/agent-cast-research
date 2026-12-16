import contextlib, io, json, os, plistlib, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import cage_guard, configure, team
from examples.research.analyze import analyze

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

    def test_reproducible_example(self):
        folder=ROOT/'examples/research'
        src=folder/'scores.csv'
        before=src.read_bytes()
        expected=json.loads((folder/'expected.json').read_text())
        out=subprocess.check_output([sys.executable,'-I','-B',str(folder/'analyze.py')],cwd=self.temp)
        self.assertEqual(json.loads(out),expected)
        self.assertEqual((expected['n'],expected['zeros'],expected['missing'],expected['mean']),(3,1,1,'0.5667'))
        self.assertEqual(src.read_bytes(),before)
        for rows in [b'A,1\nA,2',b'A,',b'A,NaN',b',2']:
            with self.assertRaises(ValueError):analyze(b'id,score\n'+rows)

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
                result='样本量 3，均值 0.5667 '+' '.join(payload['answers'].values())
            return dict(model=['fixture'],result=result)
        with patch.multiple(team,ROOT=root,CONFIG=config,claude=orchestrate),contextlib.redirect_stdout(io.StringIO()):
            run=team.launch(team.DEMO,demo=True)
        snap,=(root/'var/activity').glob('*.json')
        self.assertEqual(json.loads(snap.read_text())['phase'],'complete')
        self.assertIn('0.5667',(run/'RESULT.md').read_text())
        self.assertTrue((run/'codex.json').is_file())
        self.assertTrue((run/'antigravity.json').is_file())

if __name__=='__main__':unittest.main()
