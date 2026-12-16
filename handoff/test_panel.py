"""Exercise the handoff transaction in disposable projects, without model calls."""
import contextlib, io, json, os, sys, tempfile, unittest, subprocess
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel as ui
p=ui.p

class PanelTests(unittest.TestCase):
    def setUp(self):
        self.ctx=contextlib.ExitStack()
        self.addCleanup(self.ctx.close)
        self.root=Path(self.ctx.enter_context(tempfile.TemporaryDirectory())).resolve()
        self.ctx.enter_context(patch.multiple(p,BASE=self.root/'projects',STATE=self.root/'state',PROFILE=self.root))
        # Exercise executable checks without requiring a signed-in user's CLI installation.
        self.ctx.enter_context(patch.object(p,"CODEX",Path(sys.executable)))
        self.ctx.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.active=self.ctx.enter_context(patch.object(p,'active',return_value=False))
        self.name='试验 1'
        self.f=p.init(self.name)
        self.folder,self.d=p.load(self.name)
        self.cfg=self.root/'projects.json'
        self.cfg.write_text('{"paths":[],"groups":[]}')
        self.row=self.view()
    def view(self):
        return ui.dispatch(dict(action='view',name=self.name))
    def submit(self,action='launch',who='codex',memo='继续补齐边界测试',**kw):
        return ui.dispatch(dict(action=action,name=self.name,who=who,memo=memo,rev=self.row['rev'],**kw))
    def panel_response(self,action,name):
        out=io.StringIO()
        request=io.StringIO(json.dumps(dict(action=action,name=name)))
        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.object(p,'ready',return_value=11))
            stack.enter_context(patch.object(sys,'argv',['panel.py']))
            stack.enter_context(patch.object(sys,'stdin',request))
            stack.enter_context(contextlib.redirect_stdout(out))
            stack.callback(os.umask,os.umask(0o077))
            ui.main()
        return json.loads(out.getvalue())
    def test_registration_is_single_json(self):
        f=str(self.f)
        self.cfg.write_text(json.dumps(dict(paths=[f],groups=[dict(workspace=f,folders=[f])])))
        self.assertEqual(self.panel_response('bind',self.name),dict(ok=True))
    def test_create_is_single_json_and_shares_only_new_folder(self):
        name='新测试'
        f=str(p.BASE/name)
        def save(op,payload):
            self.assertEqual((op,payload),('project.save',dict(name=name,folders=[f])))
            self.cfg.write_text(json.dumps(dict(paths=[f],groups=[dict(workspace=f,folders=[f])])))
        with patch.object(p,'call',side_effect=save) as cage:
            self.assertEqual(self.panel_response('create',name),dict(ok=True))
        cage.assert_called_once()
        self.assertTrue(p.load(name)[1]['registered'])
        self.assertEqual((ui.desk()/'last').read_text(),name)
    def test_new_local_leads_skip_registration(self):
        with patch.object(p,'register',side_effect=AssertionError('unexpected registration')):
            for who in ('codex','gemini'):
                ui.dispatch(dict(action='create',name=who,owner=who))
                f,d=p.load(who)
                self.assertEqual(d['owner'],who)
                self.assertFalse(d['registered'])
                self.assertEqual((f/'WRITER.md').read_text(),p.writer(who))
        self.assertEqual(self.view()['owner'],'claude')

    def test_invalid_lead_never_creates_or_grants(self):
        with patch.object(p,'register',side_effect=AssertionError()):
            for owner in ('bad','',None,[]):
                with self.assertRaises(p.Stop):ui.dispatch(dict(action='create',name='Bad',owner=owner))
                self.assertFalse((p.BASE/'Bad').exists())

    def test_terminal_lead_selection(self):
        with patch.object(p,'register') as register:
            for choice,who in [('2','codex'),('3','gemini'),('','claude')]:
                with patch('builtins.input',side_effect=['n',who,choice,'y','']):p.menu()
                self.assertEqual(p.load(who)[1]['owner'],who)
            register.assert_called_once_with('claude')

    def test_manual_edit_and_clear(self):
        with patch.object(p.subprocess,'Popen') as client:
            self.submit('save')
            self.row=self.view()
            self.assertEqual(self.row['memo'],'继续补齐边界测试')
            self.assertEqual(self.row['owner'],'claude')
            with (self.f/'PROGRESS.md').open('a') as f:f.write('验证：后续新增记录\n')
            self.row=self.view()
            self.submit('save',memo='复核')
            self.row=self.view()
            self.assertIn('后续新增记录',self.row['body'])
            self.assertNotIn('继续补齐',self.row['body'])
            self.submit('save',memo='')
            self.assertEqual(self.view()['memo'],'')
            self.assertIn('后续新增记录',self.view()['body'])
            client.assert_not_called()
    def test_reject_changed_data(self):
        (self.f/'PROGRESS.md').write_text('记录已更新。')
        with self.assertRaises(p.Stop):self.submit()
        self.assertEqual(self.view()['body'],'记录已更新。')
    def test_input(self):
        for text in ['\nnew line','a'*181,'https://foo','127.0.0.1','token=abc','<!-- manual -->','2001:db8::1','/Users/example','abc\x1b']:
            with self.assertRaises(p.Stop):self.submit(memo=text)
        self.assertEqual(self.row['rev'],self.view()['rev'])
    def test_lock_and_replay(self):
        key=self.submit()['key']
        self.assertTrue(self.view()['busy'])
        with self.assertRaises(p.Stop):self.submit()
        with patch.object(p.subprocess,'Popen') as client:
            client.return_value.wait.return_value=0
            ui.consume(key)
            with self.assertRaises(p.Stop):ui.consume(key)
            self.assertEqual(client.call_count,1)
            self.assertEqual(client.call_args.kwargs['cwd'],self.f)
            self.assertNotIn('继续补齐边界测试',str(client.call_args.args))
        self.assertFalse(self.view()['busy'])
        self.assertEqual(self.view()['phase'],'unchanged')
        self.assertEqual(self.view()['owner'],'codex')
    def test_race(self):
        key=self.submit()['key']
        (self.f/'PROGRESS.md').write_text('新记录')
        with patch.object(p.subprocess,'Popen') as client:
            with self.assertRaises(p.Stop):ui.consume(key)
            client.assert_not_called()
        self.assertEqual(self.view()['owner'],'claude')
        self.assertEqual(self.view()['phase'],'failed')
    def test_load_rebind(self):
        self.active.return_value=True
        self.assertTrue(self.view()['busy'])
        with self.assertRaises(p.Stop):self.submit()
        self.active.return_value=None
        self.assertTrue(self.view()['unknown'])
        with self.assertRaises(p.Stop):self.submit()
        self.submit('save',unknown=True)
    def test_pending_timeout(self):
        with patch.object(ui.time,'time',return_value=20):key=self.submit()['key']
        self.assertEqual(self.view()['phase'],'expired')
        with self.assertRaises(p.Stop):ui.consume(key)
        self.assertFalse(self.view()['busy'])
    def test_cancel(self):
        key=self.submit()['key']
        ui.dispatch(dict(name=self.name,action='cancel',key=key))
        self.assertFalse(self.view()['busy'])
        with self.assertRaises(p.Stop):ui.consume(key)
    def test_launch_failure(self):
        key=self.submit()['key']
        with patch.object(p.subprocess,'Popen',side_effect=OSError):
            with self.assertRaises(OSError):ui.consume(key)
        self.assertEqual(self.view()['owner'],'claude')
        self.assertEqual(self.view()['memo'],'继续补齐边界测试')
    def test_cage_denied(self):
        with self.assertRaises(p.Stop):self.submit(who='claude')
        self.assertEqual(self.view()['rev'],self.row['rev'])
    def test_last_project(self):
        p.init('另外一个')
        ui.dispatch(dict(action='view',name=self.name,remember=True))
        self.assertEqual(ui.dispatch(dict(action='view'))['name'],self.name)
    def test_not_executable_input(self):
        text='$(echo sample); "quote"'
        key=self.submit(memo=text)['key']
        script=(ui.desk()/(key+'.command')).read_text()
        self.assertEqual(script,ui.SCRIPT)
        self.assertNotIn(text,script)
        self.assertNotIn(text,(ui.desk()/(key+'.request')).read_text())
    def test_end_to_end(self):
        # Exercise actual child processes, not the model clients. Each sees the prior file.
        for target,entry,task in [('codex','CODEX','验证均值'),('gemini','AGY','核对空值')]:
            executable=self.root/target
            executable.write_text('#!/usr/bin/python3\nfrom pathlib import Path\nf=Path("PROGRESS.md")\nassert "'+task+'" in f.read_text()\nassert "'+p.NAMES[target]+'" in Path("WRITER.md").read_text()\nf.write_text("已完成 '+task+'")\n')
            executable.chmod(0o700)
            key=self.submit(who=target,memo=task)['key']
            with patch.object(p,entry,executable):ui.consume(key)
            self.row=self.view()
            self.assertEqual(self.row['owner'],target)
            self.assertEqual(self.row['phase'],'updated')
            self.assertEqual(self.row['body'],'已完成 '+task)
            self.assertFalse(self.row['busy'])
if __name__=='__main__':unittest.main()
