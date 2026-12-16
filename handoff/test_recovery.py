"""Abrupt handoffs in isolated workspaces, without contacting any model."""
import contextlib, io, json, os, sys, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel as ui
p=ui.p

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.ctx=contextlib.ExitStack()
        self.addCleanup(self.ctx.close)
        self.root=Path(self.ctx.enter_context(tempfile.TemporaryDirectory())).resolve()
        self.ctx.enter_context(patch.multiple(p,BASE=self.root/'projects',STATE=self.root/'state',PROFILE=self.root))
        self.ctx.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.ctx.enter_context(patch.object(p,'active',return_value=False))
        self.ctx.enter_context(patch.object(p,'ready',return_value=11))
        self.ctx.enter_context(patch.object(p,'preflight'))
        self.ctx.enter_context(patch.object(ui.desktop,'check'))
        self.opened=self.ctx.enter_context(patch.object(ui.desktop,'open_window'))
        self.name='断额测试'
        self.f=p.init(self.name)
        path=str(self.f)
        (self.root/'projects.json').write_text(json.dumps(dict(paths=[path],groups=[dict(workspace=path,folders=[path])])))
        p.register(self.name)
        self.progress=self.f/'PROGRESS.md'
        self.writer=self.f/'WRITER.md'
    def view(self):
        return ui.dispatch(dict(action='view',name=self.name))
    def begin(self,who='claude',memo=None):
        v=self.view()
        req=dict(action='desktop',name=self.name,who=who,rev=v['rev'],memo=v['memo'] if memo is None else memo)
        return ui.dispatch(req)['session']
    def end(self,session):
        ui.dispatch(dict(action='release',name=self.name,session=session,stopped=True))
        return self.view()
    def test_omitted_final_summary(self):
        session=self.begin(memo='目标是计算均值')
        before=self.progress.read_bytes()
        writer=self.writer.read_bytes()
        (self.f/'计算.py').write_text('not for the handoff')
        self.assertIn('计算.py',self.view()['body'])
        self.assertEqual(writer,self.writer.read_bytes())  # no writes while working
        v=self.end(session)
        self.assertFalse(v['busy'])
        self.assertIn('待核实',v['body'])
        self.assertIn('新增',v['body'])
        for who in ('codex','gemini','claude'):
            session=self.begin(who)
            s=self.writer.read_text()
            self.assertIn(p.NAMES[who],s)
            self.assertEqual(s.count('计算.py'),1)
            self.assertNotIn('not for the handoff',s)
            self.assertEqual(self.progress.read_bytes(),before)
            self.end(session)
        self.assertEqual(self.view()['memo'],'目标是计算均值')
    def test_resume_after_checkpoint_and_manual_note(self):
        session=self.begin()
        (self.f/'前一步.txt').touch()
        time.sleep(.015)
        self.progress.write_text('已核对第一步。下一步跑测试。')
        time.sleep(.015)
        (self.f/'后一步.py').touch()
        v=self.end(session)
        self.assertIn('后一步.py',v['body'])
        self.assertNotIn('前一步.txt',v['body'])
        session=self.begin('codex','仅验证结果')
        self.assertIn('后一步.py',self.writer.read_text())
        time.sleep(.015)
        self.progress.write_text(p.updated('已验证第二步','仅验证结果'))
        v=self.end(session)
        self.assertEqual(v['body'],'已验证第二步')
        self.assertNotIn('后一步.py',self.writer.read_text())
    def test_terminal_crash_and_missing_file(self):
        src=self.f/'模型.py'
        src.write_text('draft')
        old=self.f/'草稿.md'
        old.touch()
        time.sleep(.015)
        self.progress.write_text('目标已保存')
        def crash():
            src.write_text('edited')
            old.unlink()
            return 137
        with patch.object(p,'preflight'),patch.object(p.subprocess,'Popen') as proc:
            proc.return_value.wait.side_effect=crash
            p.launch(self.name,'claude',expected=self.view()['rev'])
            proc.assert_called_once()
        text=self.writer.read_text()
        for item in ['修改','模型.py','缺失','草稿.md','待核实']:
            self.assertIn(item,text)
        self.assertEqual(self.progress.read_text(),'目标已保存')
    def test_direct_work_without_open_panel(self):
        (self.f/'结果表.csv').write_text('synthetic')
        session=self.begin('gemini')
        self.assertIn('结果表.csv',self.writer.read_text())
        self.end(session)
    def test_noop_and_stale_session(self):
        session=self.begin()
        self.assertIn('目标',self.writer.read_text())
        with self.assertRaises(p.Stop):self.end('stale')
        self.assertTrue(self.view()['busy'])
        v=self.end(session)
        self.assertTrue(v['initial'])
        self.assertNotIn('待核实',self.writer.read_text())
    def test_limit_and_private_data(self):
        session=self.begin()
        for name in ['.cache','node_modules','__pycache__']:
            (self.f/name).mkdir()
            (self.f/name/'ignore.py').touch()
        for name in ['127.0.0.1.txt','私钥.txt','secret.pem','bad\nname.txt','raw.log','<tag>.txt','private.key']:
            (self.f/name).touch()
        for i in range(50):
            (self.f/('分析%d.csv'%i)).write_text('no file payload')
        v=self.end(session)
        self.assertIn('50',v['body'])
        self.assertLessEqual(v['body'].count('.csv'),5)
        self.assertLess(len(self.writer.read_text()),360)
        evidence=v['body']+self.writer.read_text()+''.join(x.read_text() for x in p.STATE.glob('*.snapshot'))
        for token in ['127.0','私钥','secret','bad','ignore.py','raw.log','<tag>','private.key','no file payload',str(self.root)]:
            self.assertNotIn(token,evidence)
    def test_do_not_publish_on_unsafe_directory(self):
        session=self.begin()
        (self.f/'危险.txt').symlink_to(self.root/'projects.json')
        before=self.writer.read_bytes()
        ui.dispatch(dict(action='release',name=self.name,session=session,stopped=True))
        self.assertNotIn('desktop',p.load(self.name)[1])
        self.assertIn('problem',self.view())
        self.assertEqual(before,self.writer.read_bytes())
    def test_failed_launch_rolls_back(self):
        (self.f/'新结果.csv').touch()
        self.opened.side_effect=p.Stop('client unavailable')
        with self.assertRaises(p.Stop):self.begin('codex')
        self.assertEqual(self.view()['owner'],'claude')
        self.assertFalse(self.view()['busy'])
        self.assertIn('新结果.csv',self.view()['body'])

    def test_memo_only_does_not_acknowledge_unsummarized_work(self):
        self.progress.write_text('目标：先校对旧文件')
        time.sleep(.015)
        (self.f/'附件.csv').touch()
        v=self.view()
        ui.dispatch(dict(action='save',name=self.name,who='codex',rev=v['rev'],memo='改为先复核附件'))
        v=self.view()
        self.assertIn('附件.csv',v['body'])
        self.assertEqual(v['memo'],'改为先复核附件')
        session=self.begin('codex')
        self.assertIn('附件.csv',self.writer.read_text())
        self.end(session)
    def test_incomplete_private_index(self):
        time.sleep(.015)
        (self.f/'新稿.docx').touch()
        index=p.snapshot_path(self.f)
        for raw in ['{','[]',json.dumps(dict(identity=p.identity(self.f)))]:
            index.write_text(raw)
            v=self.view()
            self.assertIn('近期保存',v['body'])
            self.assertNotIn('新增',v['body'])
        session=self.begin('codex')
        self.assertIn('新稿.docx',self.writer.read_text())
        self.end(session)
    def test_snapshot_symlink_denied(self):
        index=p.snapshot_path(self.f)
        index.unlink()
        index.symlink_to(self.root/'projects.json')
        self.assertIn('problem',self.view())
        self.opened.assert_not_called()
    def test_no_unnecessary_writes(self):
        session=self.begin()
        (self.f/'摘要.txt').touch()
        self.end(session)
        index=p.snapshot_path(self.f)
        files=(index,self.writer,self.progress)
        saved=[f.stat().st_mtime_ns for f in files]
        self.end(self.begin())
        self.assertEqual(saved,[f.stat().st_mtime_ns for f in files])
    def test_limit_with_long_progress(self):
        self.progress.write_text('甲'*1365)
        session=self.begin()
        (self.f/'图片.png').touch()
        self.end(session)
        self.assertIn('图片.png',self.writer.read_text())
        self.assertEqual(len(self.progress.read_bytes()),4095)

if __name__=='__main__':unittest.main()
