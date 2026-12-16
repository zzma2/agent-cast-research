import contextlib, io, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel, project as p

class FlowTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve()
        ctx=contextlib.ExitStack()
        self.addCleanup(ctx.close)
        ctx.enter_context(patch.multiple(p,ROOT=self.root,BASE=self.root/'base',STATE=self.root/'state'))
        ctx.enter_context(patch.object(p,'active',return_value=False))
        with contextlib.redirect_stdout(io.StringIO()):
            self.f=p.init('Sample')
        self.d=p.load('Sample')[1]

    def test_no_task_picker(self):
        with patch.object(p,'call',side_effect=AssertionError()):
            for action in ('options','compose'):
                with self.assertRaises(p.Stop):panel.dispatch(dict(action=action))

    def test_no_project_presets(self):
        self.assertFalse((self.f/'科研路线.md').exists())
        for name in ('AGENTS.md','CLAUDE.md','GEMINI.md'):
            rules=(self.f/name).read_text()
            for preset in ('科研路线','当前阶段','研究视角','Healthcare','World Model','对话模式'):
                self.assertNotIn(preset,rules)
        self.assertIn('保留未完事项',p.RULES)

    def test_direct_instructions(self):
        rules=p.TEMPLATES['CLAUDE.md']
        for text in ('用户指定','不把一次安排当惯例','独立完成时不派活','未要求协作时独立完成','解决冲突','逐次确认'):
            self.assertIn(text,rules)

    def test_previous_rules_still_open_without_silent_upgrade(self):
        import hashlib
        for name,h in [('AGENTS.md','899a6c091122cd7f309043a3ff5624ee7f9adc6b793e9c9855e0782723504583'),
                       ('CLAUDE.md','481f1bb4a02e979e9b58a870b6b69bfee5653cf10c2a062f47b9492bcee6e16c')]:
            self.assertEqual(hashlib.sha256(p.PREVIOUS_TEMPLATES[name].encode()).hexdigest(),h)
            (self.f/name).write_text(p.PREVIOUS_TEMPLATES[name])
        p.check(self.f,self.d)
        self.assertEqual((self.f/'CLAUDE.md').read_text(),p.PREVIOUS_TEMPLATES['CLAUDE.md'])
        p.upgrade_rules('Sample')
        self.assertIn('始终允许',(self.f/'CLAUDE.md').read_text())
        p.check(self.f,self.d)

    def test_legacy_guide_is_only_a_document(self):
        card=self.f/'科研路线.md'
        card.write_text('custom notes')
        p.upgrade_rules('Sample')
        p.check(self.f,self.d)
        self.assertEqual(card.read_text(),'custom notes')
        self.assertNotIn(card.name,p.TEMPLATES)

    def test_multiple_items_survive_handoff(self):
        body='整理文献已完成，待核验引用。\n实验等待结果，邮件已完成。\n'
        (self.f/'PROGRESS.md').write_text(body)
        record=p.updated(body,'先核验引用，再看实验状态。')
        p.save(self.f/'PROGRESS.md',record)
        for who in ('codex','gemini','claude'):
            inv={}
            progress=p.check(self.f,self.d,inv)
            p.handoff(self.f,self.d,who,progress,inv)
            self.assertEqual(p.check(self.f,self.d),record)
            self.assertEqual(p.parts(record)[0],body.rstrip())

    def test_integrity(self):
        for name in ('AGENTS.md','CLAUDE.md','GEMINI.md'):
            card=self.f/name
            original=card.read_text()
            card.write_text('untrusted')
            with self.assertRaises(p.Stop):p.check(self.f,self.d)
            with self.assertRaises(p.Stop):p.upgrade_rules('Sample')
            self.assertEqual(card.read_text(),'untrusted')
            card.write_text(original)

    def test_upgrade_does_not_add_presets(self):
        before={f.name:f.read_bytes() for f in self.f.iterdir()}
        p.upgrade_rules('Sample')
        p.upgrade_rules('Sample')
        self.assertEqual(before,{f.name:f.read_bytes() for f in self.f.iterdir()})

    def test_retired_operations_cannot_copy_or_query(self):
        sample=self.root/'input.csv'
        sample.write_text('sample')
        before=set(self.f.iterdir())
        with patch('socket.getaddrinfo',side_effect=AssertionError()),patch.object(p,'call',side_effect=AssertionError()):
            for action in ('add','literature'):
                with self.assertRaises(p.Stop):
                    panel.dispatch(dict(action=action,name='Sample',paths=[str(sample)],query='test'))
            with self.assertRaises(p.Stop):
                panel.dispatch(dict(action='literature',query='test'))
        self.assertEqual(set(self.f.iterdir()),before)
        self.assertFalse((self.root/'var').exists())

    def test_unregistered_folder_is_not_adopted(self):
        folder=p.BASE/'FromClaude'
        folder.mkdir()
        (folder/'notes.md').write_text('notes')
        self.assertNotIn('FromClaude',panel.names())
        with self.assertRaises(p.Stop):p.init('FromClaude')
        self.assertEqual((folder/'notes.md').read_text(),'notes')

    def test_only_registered_location(self):
        outside=self.root/'OneDrive'
        outside.mkdir()
        with self.assertRaises(p.Stop):p.validated(outside)
        link=p.BASE/'alias'
        link.symlink_to(outside,target_is_directory=True)
        with self.assertRaises(p.Stop):p.validated(link)

    def test_dated_doi_not_an_ip(self):
        ref='10.1101/2024.03.02.123456'
        self.assertEqual(p.safe(ref),ref)
        for addr in ['127.0.0.1','１９２．０．２．１','10.1101/127.0.0.1','2001:db8::1']:
            with self.assertRaises(p.Stop):p.safe(ref+' '+addr)

    def test_bind_before_adding_files(self):
        (self.f/'paper.pdf').write_bytes(b'test')
        with patch.object(p,'ready',return_value=11),patch.object(p,'registered',return_value=False),patch.object(p,'call') as op:
            with self.assertRaises(p.Stop):p.register('Sample')
            op.assert_not_called()

if __name__=='__main__':unittest.main()
