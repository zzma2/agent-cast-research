import contextlib, csv, io, json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import flow, literature as lit, panel, project as p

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

    def test_routes(self):
        menu=panel.dispatch({'action':'options'})
        with patch.object(p,'call',side_effect=AssertionError()),patch.object(lit,'fetch',side_effect=AssertionError()):
            for stage in menu['stages']:
                for topic in menu['topics']:
                    for mode in menu['modes']:
                        out=panel.dispatch(dict(action='compose',stage=stage,topic=topic,mode=mode,who='claude'))['prompt']
                        self.assertLess(len(out),300)
                        self.assertIn(flow.MODES[mode],out)
                        if stage=='日常任务':
                            self.assertNotIn('Healthcare',out)
                            self.assertNotIn('实验代码',out)
                        elif topic!='跟随任务':
                            self.assertIn(flow.FOCUS[topic],out)

    def test_scopes(self):
        for mode in ('手动点名','自动按需'):
            self.assertIn('本对话后续',flow.compose('寻找 idea','跨方向',mode,'claude','chat'))
            self.assertIn('仅本次',flow.compose('日常任务','跟随任务',mode,'claude'))
        with self.assertRaises(ValueError):flow.compose('读论文','跟随任务','只请 Gemini','claude','chat')

    def test_no_delegate_or_unknown(self):
        for member in ('codex','gemini'):
            self.assertIn('不转派',flow.compose('读论文','跟随任务','自动按需',member))
            with self.assertRaises(ValueError):flow.compose('读论文','跟随任务','只请 Codex',member)
        with self.assertRaises(ValueError):flow.compose('../custom','跟随任务','自动按需','claude')

    def test_integrity(self):
        inv={}
        p.check(self.f,self.d,inv)
        self.assertNotIn('科研路线.md',inv)
        self.assertIn('手动',(self.f/'CLAUDE.md').read_text())
        card=self.f/'科研路线.md'
        self.assertLess(len(card.read_bytes()),4096)
        card.write_text('untrusted')
        with self.assertRaises(p.Stop):p.check(self.f,self.d)
        with self.assertRaises(p.Stop):p.upgrade_rules('Sample')
        self.assertEqual(card.read_text(),'untrusted')

    def test_missing_card(self):
        card=self.f/'科研路线.md'
        card.unlink()
        before=(self.f/'PROGRESS.md').read_bytes()
        p.upgrade_rules('Sample')
        p.upgrade_rules('Sample')
        self.assertEqual(card.read_text(),flow.research_guide())
        self.assertEqual(before,(self.f/'PROGRESS.md').read_bytes())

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
