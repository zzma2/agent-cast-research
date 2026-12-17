import contextlib, io, json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch,MagicMock
sys.path.insert(0,str(Path(__file__).resolve().parent))
import project as p

class Projects(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root=Path(tmp.name).resolve()
        self.ctx=contextlib.ExitStack()
        self.addCleanup(self.ctx.close)
        self.ctx.enter_context(patch.multiple(p,BASE=root/'base',STATE=root/'state',PROFILE=root))
        self.ctx.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.name='新项目'
        self.f=p.init(self.name)
        self.d=p.load(self.name)[1]
        self.setreg()
    def setreg(self,extra=None):
        f=str(self.f)
        (p.PROFILE/'projects.json').write_text(json.dumps(dict(paths=[f],groups=[dict(workspace=f,folders=[f]+(extra or []))])))
    def test_init(self):
        self.assertTrue(p.registered(self.f))
        self.assertEqual(p.check(self.f,self.d),p.TEMPLATES['PROGRESS.md'])
        for name in ['..','../other','/tmp','abc.def','.','Name\n','',self.name]:
            with self.assertRaises(p.Stop):p.init(name)
    def test_smart_project(self):
        rules=(self.f/'CLAUDE.md').read_text()
        for token in ('agent_cast','逐次确认','codex','gemini','不重试','手动接手'):
            self.assertIn(token,rules)
        self.assertIn('其他成员不得转派',p.RULES)

    def test_upgrade_guards(self):
        original=(self.f/'AGENTS.md').read_bytes()
        with patch.object(p,'active',return_value=False):
            p.upgrade_rules(self.name)
            (self.f/'CLAUDE.md').write_text('custom')
            with self.assertRaises(p.Stop):p.upgrade_rules(self.name)
            self.assertEqual((self.f/'CLAUDE.md').read_text(),'custom')
            self.assertEqual((self.f/'AGENTS.md').read_bytes(),original)
        for state in (None,True):
            with patch.object(p,'active',return_value=state),patch.object(p,'save') as save:
                with self.assertRaises(p.Stop):p.upgrade_rules(self.name)
                save.assert_not_called()

    def test_no_extra_mount(self):
        self.setreg(['/tmp/test'])
        with self.assertRaises(p.Stop):p.registered(self.f)
    def test_only_template(self):
        (p.PROFILE/'projects.json').write_text('{"paths":[],"groups":[]}')
        (self.f/'private.txt').touch()
        with patch.object(p,'ready'),patch.object(p,'call') as call:
            with self.assertRaises(p.Stop):p.register(self.name)
            call.assert_not_called()
    def test_switch(self):
        for who in ['codex','gemini','claude']:
            p.switch(self.f,self.d,who)
            f,d=p.load(self.name)
            self.assertEqual(d['owner'],who)
            self.assertEqual(p.check(f,d),p.TEMPLATES['PROGRESS.md'])
    def test_handoff_labels_keep_existing_writer_format(self):
        for who,client,writer in [('claude','Claude Code','Claude'),('codex','Codex','Codex'),
                                  ('gemini','Antigravity','Gemini')]:
            p.switch(self.f,self.d,who)
            self.assertEqual((self.f/'WRITER.md').read_text().splitlines()[0],'当前写入者：'+writer)
            self.assertEqual(p.load(self.name)[1]['owner'],who)
            with patch('builtins.input',side_effect=['1','']),contextlib.redirect_stdout(io.StringIO()) as out:
                p.menu()
            self.assertIn('当前写入者 '+client,out.getvalue())
            self.assertIn('Antigravity',out.getvalue())
            self.assertIn('Claude Code',out.getvalue())

    def test_rollback(self):
        with patch.object(p,'persist',side_effect=OSError):
            with self.assertRaises(OSError):p.switch(self.f,self.d,'codex')
        p.check(self.f,self.d)
    def test_lock(self):
        with p.lock(self.name):
            with self.assertRaises(p.Stop):p.launch(self.name,'gemini')
        with p.lock(self.name):pass
    def test_active(self):
        for closed in [False,True]:
            with patch.object(p,'call',return_value=[dict(workspace=str(self.f),closed=closed)]):
                self.assertEqual(p.active(self.f),not closed)
        with patch.object(p,'active',return_value=True),patch.object(p.subprocess,'Popen') as proc:
            with self.assertRaises(p.Stop):p.launch(self.name,'codex')
            proc.assert_not_called()
    def test_offline(self):
        # Use a known executable for mocked clients even on a clean checkout.
        self.ctx.enter_context(patch.multiple(p,CODEX=Path(sys.executable),AGY=Path(sys.executable)))
        with patch.object(p,'call',side_effect=p.Stop('offline')),patch.object(p.subprocess,'Popen') as proc,patch('builtins.input',return_value='y'):
            with self.assertRaises(p.Stop):p.launch(self.name,'claude')
            proc.assert_not_called()
            for who in ['codex','gemini']:
                proc.return_value.wait.return_value=0
                p.launch(self.name,who)
                args,kw=proc.call_args
                self.assertEqual(kw['cwd'],self.f)
                self.assertNotIn(p.CAGE,args[0])
                self.assertNotIn('-p',args[0])
                self.assertIn('--sandbox',args[0])
            self.assertEqual(proc.call_count,2)
    def test_missing_client_does_not_launch(self):
        with patch.multiple(p,CODEX=self.f/'missing',AGY=self.f/'missing'):
            for who in ['codex','gemini']:
                with self.assertRaises(p.Stop):p.preflight(self.f,self.d,who)
    def test_no_fallback(self):
        self.d['registered']=True
        p.persist(self.f,self.d)
        with patch.object(p,'call',side_effect=p.Stop('offline')),patch.object(p.subprocess,'Popen') as proc,patch('builtins.input',return_value='y'):
            with self.assertRaises(p.Stop):p.launch(self.name,'claude')
            proc.assert_not_called()
        self.assertEqual(p.command('claude')[:2],[p.CAGE,'claude'])
    def test_fs(self):
        (self.f/'link').symlink_to(p.PROFILE)
        with self.assertRaises(p.Stop):p.check(self.f,self.d)
        (self.f/'link').unlink()
        (self.f/'.mcp.json').touch()
        with self.assertRaises(p.Stop):p.check(self.f,self.d)
    def test_progress(self):
        f=self.f
        for s in ['IP 127.0.0.1','IP 2001:db8::1','/Users/test','token=abcdef','https://test.org','ｉｐ １２７.０.０.１','x'*181,'text\x1b']:
            with self.assertRaises(p.Stop):p.note(f,'old',s)
        p.note(f,'old','继续验证')
        p.note(f,p.check(f,self.d),'核对结果')
        text=p.check(f,self.d)
        self.assertNotIn('继续验证',text)
        self.assertIn('核对结果',text)
        self.assertIn('old',text)
    def test_checks(self):
        rows=[dict(id=k,state='passed',critical=True) for k in p.CHECKS]
        info=dict(network_open=True,ready=True,vm_running=True,safety=dict(report=dict(checks=rows)))
        with patch.object(p,'call',return_value=info):
            self.assertEqual(p.ready(),len(p.CHECKS))
            rows[-1]['state']='unknown'
            with self.assertRaises(p.Stop):p.ready()
            rows.pop()
            with self.assertRaises(p.Stop):p.ready()
    def test_replace(self):
        self.f.rename(p.BASE/'old')
        self.f.mkdir()
        with self.assertRaises(p.Stop):p.load(self.name)
    def test_clock(self):
        self.assertEqual(p.safe('完成于 14:20:19'),'完成于 14:20:19')
    def test_host_modified_rules(self):
        (self.f/'CLAUDE.md').write_text('changed')
        with self.assertRaises(p.Stop):p.check(self.f,self.d)
    def test_same_folder_one_model(self):
        with patch.object(p,'active',return_value=False),patch.object(p,'preflight'),patch.object(p.subprocess,'Popen') as proc,patch('builtins.input',return_value='y'):
            proc.return_value.wait.return_value=0
            for who in p.NAMES:p.launch(self.name,who)
            self.assertEqual([c.kwargs['cwd'] for c in proc.call_args_list],[self.f]*3)
            self.assertEqual([c.args[0] for c in proc.call_args_list],[p.command(k) for k in p.NAMES])
if __name__=='__main__': unittest.main()
