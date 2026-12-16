import contextlib, csv, io, json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import literature as lit, panel, project as p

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
        with patch.object(p,'call',side_effect=AssertionError()),patch.object(lit,'fetch',side_effect=AssertionError()):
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
        for text in ('用户指定','不把一次安排当惯例','独立完成时不派活','优先自己做','逐次确认'):
            self.assertIn(text,rules)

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


    def test_manual_query_only(self):
        with patch.object(lit,'fetch') as net:
            for q in ('','file:///data','a@b.org','127.0.0.1','patient ID 72','DOI\nname','x'*161):
                with self.assertRaises(p.Stop):panel.dispatch(dict(action='literature',query=q))
            with self.assertRaises(p.Stop):panel.dispatch(dict(action='literature',query='language models',name='Sample'))
            net.assert_not_called()

    def test_mapping(self):
        a=lit.record('Europe PMC',dict(title='A study',doi='10.1234/Abc',pmid='221',pubYear='2026'))
        b=lit.record('Crossref',dict(title=['Other title'],DOI='https://doi.org/10.1234/abc',author=[{'family':'Li'}]))
        c=dict(a,doi='10.1234/other')
        merged=lit.merge([a,b,c])
        self.assertEqual(len(merged),2)
        self.assertEqual(merged[0]['authors'],['Li'])
        self.assertEqual(merged[0]['source'],'Europe PMC + Crossref')

    def test_partial_export_and_import(self):
        def mock(source,q):
            self.assertEqual(q,'public topic')
            if source=='Crossref':raise TimeoutError()
            return [{'title':'=1+1\nTY  - GEN','pmid':'1234','doi':'10.1234/x'}]
        with patch.object(lit,'fetch',side_effect=mock):
            r=panel.dispatch(dict(action='literature',query='public topic'))
            self.assertIn('请求失败',r['report'])
            self.assertEqual(r['count'],1)
            self.assertFalse((self.f/'资料').exists())
            out=panel.dispatch(dict(action='add',name='Sample',paths=[r['file']]))
            with (self.f/'资料'/out['files'][0]).open(encoding='utf-8-sig') as src:
                row=list(csv.DictReader(src))[0]
            self.assertTrue(row['title'].startswith("'="))
            self.assertEqual(row['全文证据位置'],'未核对全文')
            self.assertEqual((Path(r['folder'])/'papers.ris').read_text().count('\nER  - '),1)
            p.check(self.f,self.d)

    def test_dated_doi_not_an_ip(self):
        ref='10.1101/2024.03.02.123456'
        self.assertEqual(p.safe(ref),ref)
        for addr in ['127.0.0.1','１９２．０．２．１','10.1101/127.0.0.1','2001:db8::1']:
            with self.assertRaises(p.Stop):p.safe(ref+' '+addr)

    def test_empty_no_writes(self):
        with patch.object(lit,'fetch',return_value=[]):
            self.assertIn('problem',lit.search('empty query',self.root))
            self.assertFalse((self.root/'var').exists())

if __name__=='__main__':unittest.main()
