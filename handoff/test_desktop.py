import contextlib, io, json, os, sys, tempfile, unittest, subprocess
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel as ui
p=ui.p
desk=ui.desktop

class DesktopTests(unittest.TestCase):
    def setUp(self):
        self.ctx=contextlib.ExitStack()
        self.addCleanup(self.ctx.close)
        self.root=Path(self.ctx.enter_context(tempfile.TemporaryDirectory())).resolve()
        self.ctx.enter_context(patch.multiple(p,BASE=self.root/'projects',STATE=self.root/'state',PROFILE=self.root))
        self.ctx.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.active=self.ctx.enter_context(patch.object(p,'active',return_value=False))
        self.name='桌面测试'
        self.f=p.init(self.name)
        f=str(self.f)
        (self.root/'projects.json').write_text(json.dumps(dict(paths=[f],groups=[dict(workspace=f,folders=[f])])))
        self.ctx.enter_context(patch.object(p,'ready',return_value=11))
        p.register(self.name)
        self.row=self.view()
        self.mock=self.ctx.enter_context(patch.object(desk,'open_window'))
        self.ctx.enter_context(patch.object(desk,'application',side_effect=desk.APPS.__getitem__))
        self.material=self.root/'样本.csv'
        self.material.write_text('编号,成绩\nA,0.90\n')
    def view(self):
        return ui.dispatch(dict(action='view',name=self.name))
    def submit(self,action='desktop',who='codex',**kw):
        return ui.dispatch(dict(action=action,name=self.name,who=who,memo='请复核成绩',rev=self.row['rev'],**kw))
    def release(self,session):
        return self.submit('release',session=session,stopped=True)
    def test_persistent(self):
        session=self.submit()['session']
        self.mock.assert_called_once()
        row=self.view()
        self.assertTrue(row['busy'])
        self.assertEqual(row['who'],'codex')
        self.assertEqual(row['phase'],'desktop')
        self.assertEqual(row['memo'],'请复核成绩')
        self.assertEqual(p.load(self.name)[1]['desktop']['id'],session)
        for action in ['launch','save','desktop']:
            with self.assertRaises(p.Stop):self.submit(action)
        with self.assertRaises(p.Stop):p.launch(self.name,'gemini')
        self.submit('front',session=session)
        self.assertEqual(self.mock.call_count,2)
        with self.assertRaises(p.Stop):self.submit('release',session=session)
        with self.assertRaises(p.Stop):self.release('stale')
        self.release(session)
        self.assertFalse(self.view()['busy'])
        self.assertEqual(self.view()['phase'],'unchanged')
        self.row=self.view()
        other=self.submit(who='gemini')['session']
        self.assertNotEqual(other,session)
        with self.assertRaises(p.Stop):self.release(session)
        (self.f/'PROGRESS.md').write_text('已完成核对。')
        self.release(other)
        self.assertEqual(self.view()['phase'],'updated')
    def test_can_release_on_error(self):
        token=self.submit()['session']
        (self.f/'.env').touch()
        self.assertTrue(self.view()['warning'])
        self.release(token)
        self.assertNotIn('desktop',p.load(self.name)[1])
    def test_rollback(self):
        self.mock.side_effect=p.Stop('open error')
        with self.assertRaises(p.Stop):self.submit()
        row=self.view()
        self.assertEqual(row['owner'],'claude')
        self.assertFalse(row['busy'])
        self.assertEqual(row['memo'],'请复核成绩')
    def test_disabled(self):
        with patch.object(p,'ready',side_effect=p.Stop('offline')):
            with self.assertRaises(p.Stop):self.submit(who='claude')
            self.mock.assert_not_called()
            self.submit(who='gemini')
    def test_cage_desktop(self):
        # If WRITER changed, verify the mount both before and after publication.
        seen=[]
        def verify(folder,d,who):
            seen.append((folder/'WRITER.md').read_text())
            self.assertEqual(seen[-1],p.writer(who,d.get('brief','')))
        with patch.object(p,'preflight',side_effect=verify) as check,patch.object(desk,'cage_app') as state:
            session=self.submit(who='claude')['session']
            self.assertEqual(seen,[p.writer('claude'),p.writer('claude',p.recovery.GUIDE)])
            state.assert_called_once()
            self.release(session)
            self.row=self.view()
            check.reset_mock()
            state.reset_mock()
            self.submit(who='claude')
            check.assert_called_once()
            state.assert_called_once()
    def test_active(self):
        self.active.return_value=True
        with self.assertRaises(p.Stop):self.submit()
        self.mock.assert_not_called()
    def test_import(self):
        target=self.f/'资料'/self.material.name
        with patch.object(p.subprocess,'Popen') as proc:
            m=self.submit('add',paths=[str(self.material)])
            self.assertEqual(m['files'],['样本.csv'])
            self.assertEqual(target.read_bytes(),self.material.read_bytes())
            self.assertNotEqual(target.stat().st_ino,self.material.stat().st_ino)
            self.material.write_text('same name')
            with self.assertRaises(p.Stop):self.submit('add',paths=[str(self.material)])
            self.assertNotEqual(target.read_bytes(),self.material.read_bytes())
            proc.assert_not_called()
    def test_import_held(self):
        session=self.submit()['session']
        with self.assertRaises(p.Stop):self.submit('add',paths=[str(self.material)])
        self.submit('add',paths=[str(self.material)],session=session)
        self.assertTrue(self.view()['busy'])
    def test_special(self):
        for name,data in [('secret.txt','hi'),('账户恢复密钥.txt','hello'),('fake.txt','127.0.0.1'),('run.command','code'),('AGENTS.md','x')]:
            src=self.root/name
            src.write_text(data)
            with self.assertRaises(p.Stop):self.submit('add',paths=[str(src)])
        src=self.root/'link.csv'
        src.symlink_to(self.material)
        with self.assertRaises(p.Stop):self.submit('add',paths=[str(src)])
        (self.f/'资料').symlink_to(self.root)
        with self.assertRaises(p.Stop):self.submit('add',paths=[str(self.material)])
    def test_protect_unregistered(self):
        (self.root/'projects.json').write_text('{"paths":[],"groups":[]}')
        with self.assertRaises(p.Stop):self.submit(who='claude')
        self.mock.assert_not_called()

class Launch(unittest.TestCase):
    def test_wrong_app_identity(self):
        import plistlib
        with tempfile.TemporaryDirectory() as tmp:
            app=Path(tmp).resolve()/'Test.app'
            (app/'Contents').mkdir(parents=True)
            info=app/'Contents/Info.plist'
            with patch.dict(desk.APPS,codex=app):
                info.write_bytes(plistlib.dumps({'CFBundleIdentifier':'unexpected'}))
                with self.assertRaises(p.Stop):desk.application('codex')
                info.write_bytes(plistlib.dumps({'CFBundleIdentifier':desk.BUNDLES['codex']}))
                self.assertEqual(desk.application('codex'),app)
    @patch.object(desk,'application',new=desk.APPS.__getitem__)
    def test_routes(self):
        folder=Path('/synthetic/Example')
        with patch.object(desk.subprocess,'run',return_value=subprocess.CompletedProcess([],0)) as proc,patch.object(p,'ready'),patch.object(p,'registered',return_value=True),patch.object(p,'call') as op:
            for who,app in [('claude','Cage.app'),('codex','ChatGPT.app'),('gemini','Antigravity.app')]:
                desk.open_window(folder,{'registered':True},who)
                args=proc.call_args.args[0]
                self.assertEqual(args,['/usr/bin/open','-a','/Applications/'+app]+([str(folder)] if who=='codex' else []))
            op.assert_called_once_with('project.open',dict(workspace=str(folder),activate=True,add=False))
if __name__=='__main__':unittest.main()
