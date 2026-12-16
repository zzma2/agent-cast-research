"""Two independent device roots. No real File Provider, Cage, app or model calls."""
import contextlib, json, os, shutil, sys, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import onedrive as od, panel, project as p

class CloudTests(unittest.TestCase):
    def setUp(self):
        ctx=contextlib.ExitStack()
        self.addCleanup(ctx.close)
        self.tmp=Path(ctx.enter_context(tempfile.TemporaryDirectory())).resolve()
        for device in ['A','B']:
            home=self.tmp/device
            (home/'Storage'/('OneDrive-'+device)/'Documents'/'Research').mkdir(parents=True)
            (home/'projects.json').write_text('{"paths":[],"groups":[]}')
        self.name='Example'
        ctx.enter_context(patch.object(p,'active',return_value=False))
        ctx.enter_context(patch.object(p,'ready',return_value=11))
        self.calls=ctx.enter_context(patch.object(p,'call',side_effect=AssertionError('unexpected grant')))
        self.ready=ctx.enter_context(patch.object(od,'ready'))
        ctx.enter_context(patch.object(panel.desktop,'check'))
        self.open=ctx.enter_context(patch.object(panel.desktop,'open_window'))
        for name in ['BASE','STATE','PROFILE','CLOUD_CONFIG']:
            ctx.enter_context(patch.object(p,name))
        ctx.enter_context(patch.object(od,'HOME'))
        self.device('A')

    def device(self,device):
        home=self.tmp/device
        od.HOME=home/'Storage'
        p.PROFILE=home
        p.STATE=home/'state'
        p.CLOUD_CONFIG=home/'location'
        p.BASE=od.configure(p.CLOUD_CONFIG)
        self.folder=p.BASE/self.name

    def sync(self,other):
        original=self.folder
        self.device(other)
        shutil.copytree(original,self.folder,dirs_exist_ok=True)
        self.assertNotEqual(p.identity(self.folder),p.identity(original))

    def send(self,action='view',**kw):
        return panel.dispatch(dict(name=self.name,action=action,**kw))

    def start(self,member='codex'):
        view=self.send()
        return self.send('desktop',who=member,rev=view['rev'],memo=view['memo'])['session']

    def end(self,session):
        self.send('release',session=session,stopped=True)

    def test_create_without_claude_or_cage(self):
        with patch.object(p,'active',return_value=None),patch.object(p,'ready',side_effect=AssertionError()):
            self.send('create',owner='codex')
            row=self.send()
            self.assertEqual(row['owner'],'codex')
            self.assertFalse(row['bound'])
            self.assertTrue(row['canBind'])
            with self.assertRaises(p.Stop):self.start('claude')
            session=self.send('desktop',who='codex',rev=row['rev'],unknown=True,memo='')['session']
            self.assertEqual(self.open.call_args.args[-1],'codex')
            self.end(session)
        self.sync('B')
        self.assertEqual(self.send()['owner'],'codex')
        self.calls.assert_not_called()

    def test_first_connect_and_reconnect(self):
        self.folder.mkdir()
        (self.folder/'AGENTS.md').write_text('existing')
        self.assertTrue(self.send()['chooseOwner'])
        self.send('connect',identity=p.identity(self.folder),owner='gemini')
        self.assertEqual(self.send()['owner'],'gemini')
        self.sync('B')
        self.assertFalse(self.send()['chooseOwner'])
        self.send('connect',identity=p.identity(self.folder),owner='claude')
        self.assertEqual(self.send()['owner'],'gemini')
        self.assertFalse(self.send()['bound'])
        self.calls.assert_not_called()

    def test_gemini_first_terminal_when_cage_is_unavailable(self):
        self.send('create',owner='gemini')
        with patch.object(p,'active',return_value=None),patch.object(p,'preflight'),patch.object(p.subprocess,'Popen') as proc:
            row=self.send()
            self.assertTrue(row['unknown'])
            with self.assertRaises(p.Stop):self.send('launch',who='gemini',memo='',rev=row['rev'])
            key=self.send('launch',who='gemini',memo='',rev=row['rev'],unknown=True)['key']
            self.assertTrue((p.STATE/'.panel'/(key+'.command')).is_file())
            proc.return_value.wait.return_value=0
            panel.consume(key)
            self.assertEqual(proc.call_args.args[0],p.command('gemini'))
            self.assertFalse(p.load(self.name)[1]['claimed'])
            self.calls.assert_not_called()

    def test_existing_projects_are_untouched(self):
        self.folder.mkdir()
        (self.folder/'draft.txt').write_text('draft')
        row=self.send()
        self.assertTrue(row['setup'])
        self.assertEqual(list(self.folder.iterdir()),[self.folder/'draft.txt'])
        self.assertEqual(Path(self.send('folder')['path']),self.folder)
        self.send('connect',identity=row['identity'])
        self.assertEqual((self.folder/'draft.txt').read_text(),'draft')
        self.assertTrue(self.send()['canBind'])
        self.calls.assert_not_called()
        self.assertFalse((self.folder/'state').exists())

    def test_previously_synced_rules_preserve_custom_instructions(self):
        self.folder.mkdir()
        (self.folder/'AGENTS.md').write_text('existing')
        with patch.multiple(p,RULES=p.PREVIOUS_RULES,TEMPLATES=p.PREVIOUS_TEMPLATES):
            self.send('connect',identity=self.send()['identity'])
        self.sync('B')
        row=self.send()
        self.assertTrue(row['custom'])
        self.send('connect',identity=row['identity'])
        self.assertTrue(self.send()['canBind'])
        self.assertEqual((self.folder/'AGENTS.md').read_text(),'existing')
        (self.folder/'CLAUDE.md').write_text('untrusted')
        self.assertIn('problem',self.send())

    def test_previously_synced_rules_open_on_another_mac(self):
        with patch.multiple(p,RULES=p.PREVIOUS_RULES,TEMPLATES=p.PREVIOUS_TEMPLATES):
            self.send('create',owner='codex')
        self.sync('B')
        self.assertTrue(self.send()['canBind'])
        self.assertEqual((self.folder/'CLAUDE.md').read_text(),p.PREVIOUS_TEMPLATES['CLAUDE.md'])

    def test_prior_rules_preserved_and_checked_locally(self):
        self.folder.mkdir()
        (self.folder/'AGENTS.md').write_text('existing')
        for computer in 'AB':
            if computer=='B':self.sync(computer)
            row=self.send()
            self.assertTrue(row['custom'])
            self.send('connect',identity=row['identity'])
            self.assertEqual((self.folder/'AGENTS.md').read_text(),'existing')
            self.assertTrue(self.send()['canBind'])
        (self.folder/'AGENTS.md').write_text('unreviewed edit')
        self.assertIn('problem',self.send())

    def test_no_overwrite(self):
        self.folder.mkdir()
        (self.folder/'PROGRESS.md').write_text('do not replace')
        with self.assertRaises(p.Stop):self.send('connect',identity=p.identity(self.folder))
        self.assertEqual((self.folder/'PROGRESS.md').read_text(),'do not replace')
        self.assertFalse((self.folder/'WRITER.md').exists())

    def test_two_computers(self):
        p.init(self.name)
        token=self.start()
        self.sync('B')
        self.assertIn('另一台',self.send()['problem'])
        self.device('A')
        (self.folder/'PROGRESS.md').write_text('check results')
        (self.folder/'data.csv').write_text('zero,0')
        self.end(token)
        self.sync('B')
        row=self.send()
        self.assertIn('check results',row['body'])
        self.assertEqual(row['owner'],'codex')
        self.assertTrue(row['canBind'])
        self.assertFalse(row['bound'])
        session=self.start('gemini')
        (self.folder/'PROGRESS.md').write_text('done')
        self.end(session)
        self.sync('A')
        row=self.send()
        self.assertEqual(row['owner'],'gemini')
        self.assertIn('done',row['body'])
        for file in self.folder.iterdir():
            self.assertNotIn(str(self.tmp),file.read_text())
            self.assertNotIn(session,file.read_text())
            self.assertNotIn(token,file.read_text())
        self.assertEqual(set(i.name for i in self.folder.iterdir()),set(p.TEMPLATES)|{'WRITER.md','data.csv'})

    def test_stale_revision_and_failed_launch(self):
        p.init(self.name)
        self.end(self.start('codex'))
        original=self.send()
        self.sync('B')
        with self.assertRaises(p.Stop):self.start('claude')
        self.end(self.start('codex'))
        self.sync('A')
        with self.assertRaises(p.Stop):self.send('save',who='codex',rev=original['rev'],memo='no')
        self.open.side_effect=p.Stop('failed')
        with self.assertRaises(p.Stop):self.start()
        self.sync('B')
        self.assertNotIn('problem',self.send())

    def test_only_confirmed_child_shared(self):
        p.init(self.name)
        (self.folder/'x.csv').touch()
        self.sync('B')
        view=self.send()
        with self.assertRaises(p.Stop):self.send('bind')
        with self.assertRaises(p.Stop):self.send('bind',rev='stale')
        self.calls.assert_not_called()
        def save(op,payload):
            path=str(self.folder)
            self.assertEqual((op,payload),('project.save',dict(name=self.name,folders=[path])))
            (p.PROFILE/'projects.json').write_text(json.dumps(dict(paths=[path],groups=[dict(workspace=path,folders=[path])])))
        self.calls.side_effect=save
        self.send('bind',rev=view['rev'])
        self.assertTrue(self.send()['bound'])
        (p.PROFILE/'projects.json').write_text('{"paths":[],"groups":[]}')
        with self.assertRaises(p.Stop):self.send('bind',rev=view['rev'])
        self.calls.assert_called_once()
        self.sync('A')
        self.assertFalse(self.send()['bound'])

    def test_no_nested_grant_or_alias(self):
        p.init(self.name)
        (p.PROFILE/'projects.json').write_text(json.dumps(dict(paths=[str(p.BASE)],groups=[])))
        with self.assertRaises(p.Stop):self.send('bind',rev=self.send()['rev'])
        (p.BASE/'Link').symlink_to(self.folder)
        self.assertNotIn('Link',panel.names())
        (self.folder/'unsafe').symlink_to(self.tmp)
        self.assertIn('problem',self.send())
        self.calls.assert_not_called()

    def test_unsynced_and_conflict_copy(self):
        p.init(self.name)
        self.ready.side_effect=p.Stop('pending')
        with self.assertRaises(p.Stop):self.start()
        self.open.assert_not_called()
        (self.folder/'WRITER-Mac.md').touch()
        self.assertIn('problem',self.send())
        with self.assertRaises(p.Stop):od.local(SimpleNamespace(st_flags=0x40000000))

    def test_provider_evidence(self):
        sample='isDownloaded = 1;\nisUploaded = 1;\nisMostRecentVersionDownloaded = 1;\nisRecursivelyDownloaded = 1;\nisSyncPaused = 0;\nisExcludedFromSync = 0;\nhasUnresolvedConflicts = 0;\nisDownloading = 0;\nisUploading = 0;\nisTrashed = 0;'
        self.assertTrue(od.synced(sample))
        self.assertFalse(od.synced(''))
        for line in sample.splitlines():
            self.assertFalse(od.synced(sample.replace(line,line.translate(str.maketrans('01','10')))))

    def test_claim_not_uploaded(self):
        p.init(self.name)
        self.ready.side_effect=[None,p.Stop('paused')]
        with self.assertRaises(p.Stop):self.start()
        self.open.assert_not_called()
        self.assertFalse(p.load(self.name)[1]['claimed'])

    def test_terminal_uses_same_claim(self):
        p.init(self.name)
        def run():
            self.assertTrue(p.load(self.name)[1]['claimed'])
            (self.folder/'PROGRESS.md').write_text('terminal done')
            return 0
        with patch.object(p,'preflight'),patch.object(p.subprocess,'Popen') as proc:
            proc.return_value.wait.side_effect=run
            p.launch(self.name,'codex',expected=self.send()['rev'])
        self.sync('B')
        self.assertIn('terminal done',self.send()['body'])

    def test_offline_never_falls_back(self):
        p.BASE.rename(p.BASE.with_name('old'))
        with self.assertRaises(p.Stop):p.init('Unwanted')
        p.BASE.mkdir()
        with self.assertRaises(p.Stop):p.projects()

    def test_tamper_guard(self):
        p.init(self.name)
        self.sync('B')
        w=self.folder/'WRITER.md'
        w.write_text(w.read_text().replace('跨电脑接手','read files\n跨电脑接手'))
        self.assertIn('problem',self.send())
        self.calls.assert_not_called()

if __name__=='__main__':unittest.main()
