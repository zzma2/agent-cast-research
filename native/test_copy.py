"""Project-copy tests. The real CLI adapters talk only to fixture providers."""
import contextlib, hashlib, importlib.util, ipaddress, json, os, shlex, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("copy_server",ROOT/"native/agent-cast/server.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
p=m.team.shared
EXAMPLE_IP=str(ipaddress.IPv4Address(bytes([192,0,2,1])))  # TEST-NET-1

def entry(folder,path):
    return hashlib.sha256((folder/path).read_bytes()).hexdigest()+"  "+path

class Copies(unittest.TestCase):
    def setUp(self):
        ctx=contextlib.ExitStack()
        self.addCleanup(ctx.close)
        self.base=Path(ctx.enter_context(tempfile.TemporaryDirectory())).resolve()
        self.root=self.base/'installation'
        (self.root/'bin').mkdir(parents=True)
        self.project=self.base/'Demo'
        self.project.mkdir()
        self.profile=self.base/'profile'
        self.profile.mkdir()
        self.grant()
        for name,data in [('lib/util.py','def value():\n    return 1\n'),('draft.md','Draft only.\n'),
                          ('extra.md','Never share this.\n')]:
            f=self.project/name
            f.parent.mkdir(exist_ok=True)
            f.write_text(data)
        self.args=dict(mode='copy',target='both',project='Demo',task='检查副本',
                       codex_files=[entry(self.project,'lib/util.py'),'new  test_value.py'],
                       gemini_files=[entry(self.project,'draft.md')])
        cfg=self.root/'config.json'
        cfg.write_text(json.dumps(m.configure.configuration(self.root)))
        for name in ('codex','agy'):
            cli=self.root/'bin'/name
            cli.write_text('#!/bin/sh\nexec '+shlex.join([sys.executable,'-I','-B',str(ROOT/'tests/copy_provider.py'),name])+' "$@"\n')
            cli.chmod(0o700)
        ctx.enter_context(patch.multiple(m,ROOT=self.root,RECENT={},PENDING={}))
        ctx.enter_context(patch.object(m.team,"CONFIG",cfg))
        ctx.enter_context(patch.multiple(p,PROFILE=self.profile,BASE=self.base/'managed',STATE=self.base/'state'))
        self.gate=ctx.enter_context(patch.object(m,'require_approval_mode',return_value=False))
        self.once=ctx.enter_context(patch.object(m,'confirm_once',return_value=True))

    def grant(self):
        f=str(self.project)
        (self.profile/'projects.json').write_text(json.dumps(dict(paths=[f],groups=[dict(name='Demo',workspace=f,folders=[f])])))

    def run_copy(self,**changes):
        return m.invoke('agent_cast',dict(self.args,**changes))

    def test_native_folders_and_large_inputs(self):
        for index in range(11):
            (self.project/'lib'/('part%d.py'%index)).write_text('# sample\n'*4400)
        (self.project/'lib'/'.env').write_text('never')
        (self.project/'lib'/'AGENTS.md').write_text('never')
        (self.project/'lib'/'raw.csv').write_text('never')
        (self.project/'paper').mkdir()
        (self.project/'draft.md').rename(self.project/'paper'/'draft.md')
        data=self.run_copy(codex_files=['lib/'],gemini_files=['paper/'])
        self.assertFalse(data['isError'],data)
        out=json.loads(data['content'][0]['text'])
        self.assertEqual(out['failed'],[])
        self.assertIn('+    return 2',out['answers']['codex']['diff'])
        self.assertIn('Reviewed.',out['answers']['gemini']['diff'])
        self.assertIn('test_value.py',out['answers']['codex']['diff'])
        self.assertIn('test',out['answers']['codex']['report'])
        self.assertNotIn('sample',str(data))
        self.assertFalse((self.project/'lib/test_value.py').exists())
        self.assertTrue(self.run_copy(codex_files=['lib/'],gemini_files=['paper/'])['isError'])

    def test_client_must_finish_and_actual_changes_are_counted(self):
        self.assertTrue(self.run_single('interrupted')['isError'])
        result=self.run_single('unchanged')
        self.assertFalse(result['isError'],result)
        answer=json.loads(result['content'][0]['text'])['answers']['codex']
        self.assertEqual((answer['changed'],answer['diff']),(0,''))
        self.assertIn('未修改',answer['report'])

    def test_crlf_across_chunk_boundaries(self):
        value='x'*2047+'\r\nnext\r\n'
        (self.project/'lib/crlf.py').write_bytes(value.encode())
        self.assertFalse(self.run_single('line endings')['isError'])

    def test_nested_link_and_conflicting_scopes(self):
        (self.project/'lib'/'link.py').symlink_to('../draft.md')
        for path in ('../','/var/','lib/../','lib/','./lib/','lib//','.git/'):
            self.assertTrue(self.run_copy(codex_files=[path])['isError'])
        (self.project/'lib'/'link.py').unlink()
        with self.assertRaises(ValueError):
            m.validate(dict(self.args,codex_files=['lib/',entry(self.project,'lib/util.py')]))
        with self.assertRaises(ValueError):
            m.validate(dict(self.args,gemini_files=['./','lib/']))

    def test_equal_baseline_divergent_edits_and_new_files(self):
        (self.project/'extra.md').write_text('Common context')
        for name in ['data/raw.txt','lib/raw.csv','lib/.env','CLAUDE.md','lib/AGENTS.md']:
            path=self.project/name
            path.parent.mkdir(exist_ok=True)
            path.write_text('Never share')
        (self.project/'notes.txt').write_text('x'*800)
        before={f:f.read_bytes() for f in self.project.rglob('*') if f.is_file()}
        # The memory guard applies once to the common input, not per recipient.
        with patch.object(m.project_copy,'MEMORY_BUDGET',1024):
            r=self.run_copy(task='parallel',codex_files=['./'],gemini_files=['./'])
        self.assertFalse(r['isError'],r)
        out=json.loads(r['content'][0]['text'])
        self.assertEqual(out['failed'],[])
        self.assertEqual(set(out['review_paths']),{'lib/util.py','lib/test_value.py'})
        for name,num in [('codex',2),('gemini',3)]:
            diff=out['answers'][name]['diff']
            self.assertIn('-    return 1',diff)
            self.assertIn('+    return %d'%num,diff)
            self.assertIn('+++ b/lib/test_value.py',diff)
        self.assertNotIn('Common context',str(out))
        self.assertEqual(before,{f:f.read_bytes() for f in self.project.rglob('*') if f.is_file()})

    def test_same_edit_once_and_unchanged_baseline(self):
        (self.project/'extra.md').write_text('Common context')
        r=self.run_copy(task='identical',codex_files=['./'],gemini_files=['./'])
        self.assertFalse(r['isError'],r)
        out=json.loads(r['content'][0]['text'])
        self.assertEqual(out['failed'],[])
        self.assertFalse(out.get('review_paths'))
        self.assertEqual(out['answers']['gemini']['same_as'],'codex')
        self.assertEqual(str(out).count('+    return 2'),1)

    def test_overlapping_tree_and_explicit_digest(self):
        file=entry(self.project,'lib/util.py')
        args=dict(self.args,codex_files=['lib/'],gemini_files=[file])
        _,groups=m.project_copy.snapshot(args,['codex','gemini'],m.clean)
        self.assertEqual(groups['codex'],groups['gemini'])
        args['gemini_files']=['0'*64+'  lib/util.py']
        with self.assertRaises(ValueError):
            m.project_copy.snapshot(args,['codex','gemini'],m.clean)
        args['gemini_files']=['new  lib/util.py',entry(self.project,'draft.md')]
        with self.assertRaises(ValueError):
            m.project_copy.snapshot(args,['codex','gemini'],m.clean)

    def test_reject_cli_edits_outside_scope(self):
        for case in ['escape','link','address','delete','secret']:
            self.assertTrue(self.run_single(case)['isError'],case)
            self.assertFalse(m.RECENT)
            self.assertEqual((self.project/'lib/util.py').read_text(),'def value():\n    return 1\n')

    def run_single(self,case):
        single=dict(self.args,target='codex',task=case,codex_files=['lib/'])
        del single['gemini_files']
        return m.invoke('agent_cast',single)

    def test_large_diff_can_be_collected_without_redispatch(self):
        r=self.run_single('large')
        self.assertFalse(r['isError'],r)
        data=json.loads(r['content'][0]['text'])
        full=data['answers']['codex']['diff']
        self.assertIn('pending',data)
        path,=(self.root/'var/activity').glob('*.json')
        self.assertEqual(json.loads(path.read_text())['phase'],'ready')
        with patch.object(m.project_copy,'edit',side_effect=AssertionError):
            while data.get('pending'):
                r=m.invoke('agent_cast_result',dict(pending=data['pending']))
                data=json.loads(r['content'][0]['text'])
                full+=data['answers']['codex']['diff']
        self.assertEqual(json.loads(path.read_text())['phase'],'returned')
        self.assertIn('+line 4999',full)
        self.assertFalse(m.PENDING)

    def test_both_and_no_original_write(self):
        before={f:f.read_bytes() for f in self.project.rglob('*') if f.is_file()}
        result=self.run_copy()
        self.assertFalse(result['isError'],result)
        out=json.loads(result['content'][0]['text'])
        self.assertEqual(set(out['answers']),{'codex','gemini'})
        diff=out['answers']['codex']['diff']
        self.assertIn('+    return 2',diff)
        self.assertIn('+++ b/test_value.py',diff)
        self.assertIn('+Reviewed.',out['answers']['gemini']['diff'])
        self.assertNotIn('Draft only',diff)
        self.assertNotIn(str(self.base),str(out))
        self.assertEqual(before,{f:f.read_bytes() for f in self.project.rglob('*') if f.is_file()})
        # Apply both fixture diffs to a disposable verification tree, never to the inputs.
        verify=self.base/'verify'
        (verify/'lib').mkdir(parents=True)
        for path,value in before.items():
            (verify/path.relative_to(self.project)).write_bytes(value)
        combined=diff+out['answers']['gemini']['diff']
        subprocess.run(['git','apply','-'],input=combined.encode(),cwd=verify,check=True)
        self.assertEqual((verify/'lib/util.py').read_text(),'def value():\n    return 2\n')
        self.assertEqual((verify/'draft.md').read_text(),'Reviewed.\n')
        self.assertEqual((verify/'test_value.py').read_text(),'from lib.util import value\nassert value()==2\n')
        self.assertFalse(self.once.called)
        self.assertTrue(self.run_copy()['isError'])
        records=list((self.root/'runs').rglob('*'))
        self.assertEqual({f.name for f in records if f.is_file()},{'codex.json','antigravity.json'})
        for f in records:
            if f.is_file():
                self.assertIn('session',json.loads(f.read_text()))
                self.assertNotIn('return 1',f.read_text())

    def test_refuse_wrong_project_or_manifest(self):
        with patch.object(m.project_copy.native_workers,'launch') as worker:
            for args in [dict(project='../Demo'),dict(project='Other'),dict(mode='ask'),dict(mode='work'),
                         dict(codex_files=['new  new.py']),dict(codex_files=['0'*64+'  lib/util.py']),
                         dict(codex_files=self.args['gemini_files']*2),dict(codex_files='abc'),
                         dict(gemini_files=[]),dict(gemini_files=[entry(self.project,'draft.md'),'new  extra.md']),
                         dict(target='codex'),dict(command='run'),dict(project='/Demo')]:
                self.assertTrue(self.run_copy(**args)['isError'],args)
            for path in ('../file.py','a//b.md','~/v.md','.env','CLAUDE.md','WRITER.md','p/.git/a.md',
                         'secret.key','x.png','p/../y.py','a\\b.py','/main.py','-x.md','a:1.py'):
                self.assertTrue(self.run_copy(codex_files=[entry(self.project,'lib/util.py'),'new  '+path])['isError'],path)
            worker.assert_not_called()

    def test_copy_approval_cli_only_changes_local_preference(self):
        script=self.root/'configure.py'
        script.write_bytes((ROOT/'configure.py').read_bytes())
        for mode,expected in [('always',True),('always',True),('ask',False),('ask',False)]:
            proc=subprocess.run([sys.executable,'-I','-B',str(script),'--copy-approval',mode],capture_output=True)
            self.assertEqual(proc.returncode,0,proc.stderr)
            self.assertEqual(m.configure.copy_opted_in(self.root),expected)
        self.assertFalse((self.root/'var/config.json').exists())

    def test_optional_copy_grant_and_revocation(self):
        self.gate.return_value=True
        self.once.return_value=False
        with patch.object(m,'AUTO_CALLS',[]),patch.object(m,'AUTO_LIMIT',2):
            self.assertTrue(self.run_copy()['isError'])
            self.assertTrue(self.run_copy(copy_approval='always')['isError'])
            self.once.assert_called_once()
            self.once.reset_mock()
            m.configure.set_copy_approval(self.root,'always')
            self.assertFalse(self.run_copy()['isError'])
            self.assertEqual(len(m.AUTO_CALLS),2)
            self.assertTrue(self.run_copy(task='budget')['isError'])
            self.once.assert_not_called()
            m.configure.set_copy_approval(self.root,'ask')
            self.assertTrue(self.run_copy(task='again')['isError'])
            self.once.assert_called_once()

    def test_copy_grant_cannot_override_revoked_cage_or_link(self):
        self.gate.return_value=True
        m.configure.set_copy_approval(self.root,'always')
        with patch.object(m.project_copy.native_workers,'launch') as worker:
            self.gate.side_effect=[True,False]
            self.assertTrue(self.run_copy()['isError'])
            worker.assert_not_called()
            self.gate.side_effect=None
            self.once.return_value=False
            flag=self.root/'var/copy-approval'
            flag.rename(self.base/'other')
            flag.symlink_to(self.base/'other')
            self.assertTrue(self.run_copy()['isError'])
            worker.assert_not_called()

    def test_no_unauthorized_reads_or_sends(self):
        with patch.object(m.project_copy.native_workers,'launch') as worker:
            self.gate.return_value=True
            self.once.return_value=False
            self.assertTrue(self.run_copy()['isError'])
            self.once.assert_called_once()
            self.once.return_value=True
            (self.profile/'projects.json').write_text('{}')
            self.assertTrue(self.run_copy()['isError'])
            self.grant()
            (self.project/'WRITER.md').write_text('当前写入者：Codex\n')
            self.assertTrue(self.run_copy()['isError'])
            worker.assert_not_called()

    def test_exclude_links_private_and_binary(self):
        with patch.object(m.project_copy.native_workers,'launch') as worker:
            f=self.project/'draft.md'
            for text in (EXAMPLE_IP,str(Path('/','Users','example','x')),'::1','what is my IP','api_key=secret','\x01'*40000,'\x00'):
                f.write_text(text)
                self.assertTrue(self.run_copy(gemini_files=[entry(self.project,'draft.md')])['isError'])
            f.unlink()
            f.symlink_to('extra.md')
            self.assertTrue(self.run_copy(gemini_files=[entry(self.project,'draft.md')])['isError'])
            f.unlink()
            os.link(self.project/'extra.md',f)
            self.assertTrue(self.run_copy(gemini_files=[entry(self.project,'draft.md')])['isError'])
            (self.project/'src').symlink_to('lib')
            self.assertTrue(self.run_copy(codex_files=[entry(self.project,'src/util.py')])['isError'])
            worker.assert_not_called()

    def test_unlisted_writes_and_untrusted_reports(self):
        def tamper(member,tree,*args):
            (tree/'unlisted.txt').write_text('unexpected')
            return None,'edited',0
        with patch.object(m.project_copy.native_workers,'launch',side_effect=tamper):
            self.assertTrue(self.run_copy()['isError'])
        self.assertFalse((self.project/'unlisted.txt').exists())
        self.assertFalse(m.RECENT)

    def test_managed_owner_and_single_target(self):
        with patch.object(p,'BASE',self.base):
            self.project.rename(self.base/'unmanaged')
            f=p.init('Demo')
            folder,d=p.load('Demo')
            d['registered']=True
            p.persist(folder,d)
            (f/'draft.md').write_text('Draft only.\n')
            single=dict(self.args,target='gemini')
            del single['codex_files']
            self.assertFalse(m.invoke('agent_cast',single)['isError'])
            m.RECENT.clear()
            p.switch(f,d,'codex')
            with patch.object(m.project_copy.native_workers,'launch') as worker:
                self.assertTrue(m.invoke('agent_cast',single)['isError'])
                worker.assert_not_called()

    def test_stale_original_after_valid_reply(self):
        orig=m.project_copy.edit
        def change(*args):
            reply=orig(*args)
            (self.project/'draft.md').write_text('Later version\n')
            return reply
        with patch.object(m.project_copy,'edit',side_effect=change):
            r=self.run_copy()
            self.assertTrue(r['isError'])
            self.assertNotIn('Reviewed.',str(r))
            self.assertFalse(m.RECENT)

    def test_partial_retry_and_no_grant_bypass(self):
        self.gate.return_value=True
        original=m.project_copy.edit
        def no_gemini(*args):
            if args[1]=='antigravity':
                raise ValueError('not a usable edit')
            return original(*args)
        with patch.object(m.project_copy,'edit',side_effect=no_gemini):
            one=json.loads(self.run_copy()['content'][0]['text'])
            self.assertEqual(one['failed'],['gemini'])
            self.assertIn('codex',one['answers'])
        with patch.object(m.project_copy,'edit',wraps=original) as call:
            second=json.loads(self.run_copy()['content'][0]['text'])
            self.assertEqual(second['skipped_duplicates'],['codex'])
            self.assertEqual(call.call_count,1)
            self.assertEqual(call.call_args.args[1],'antigravity')
            self.assertEqual(self.once.call_count,2)

    def test_ambiguous_grants_and_nested_directories(self):
        cfg=self.profile/'projects.json'
        g=json.loads(cfg.read_text())
        g['groups']*=2
        cfg.write_text(json.dumps(g))
        with patch.object(m.project_copy.native_workers,'launch') as worker:
            self.assertTrue(self.run_copy()['isError'])
            self.grant()
            g=json.loads(cfg.read_text())
            g['paths'].append(str(self.project.parent))
            cfg.write_text(json.dumps(g))
            self.assertTrue(self.run_copy()['isError'])
            worker.assert_not_called()

    def test_observe_both_clis_without_leaking_event_details(self):
        import time
        with patch.object(m,"WAIT_SECONDS",0):
            r=self.run_copy(task="observe")
            key=json.loads(r['content'][0]['text'])['pending']
        seen=set()
        job=m.PENDING[key][1]
        while not job.done():
            for f in (self.root/'var/activity').glob('*.json'):
                raw=f.read_text()
                self.assertNotIn("private-detail",raw)
                self.assertNotIn(str(self.base),raw)
                for member,status in json.loads(raw)['members'].items():
                    seen.add((member,status['state']))
            time.sleep(.02)
        job.result(timeout=4)
        result=m.invoke('agent_cast_result',dict(pending=key))
        self.assertFalse(result['isError'],result)
        self.assertEqual(json.loads(result['content'][0]['text'])['failed'],[])
        self.assertNotIn('private-detail',str(result))
        self.assertIn(('codex','testing'),seen)
        self.assertIn(('gemini','editing'),seen)
        self.assertIn(('gemini','reading'),seen)

    def test_config_and_schema(self):
        tool=m.rpc(dict(method='tools/list'))['tools'][0]
        self.assertIn('copy',tool['inputSchema']['properties']['mode']['enum'])
        self.assertIn('sha256sum',p.TEMPLATES['CLAUDE.md'])
        self.assertIn('子目录',p.TEMPLATES['CLAUDE.md'])
        self.assertNotIn('maxItems',tool['inputSchema']['properties']['codex_files'])
        cfg=json.loads(m.team.CONFIG.read_text())
        cfg['members']['antigravity']['cmd'].remove('--sandbox')
        m.team.CONFIG.write_text(json.dumps(cfg))
        with patch.object(m.project_copy.native_workers,'launch') as worker:
            self.assertTrue(self.run_copy()['isError'])
            worker.assert_not_called()

    def test_change_after_dispatch_or_before_collection(self):
        for phase in ('post','collect'):
            self.grant()
            m.RECENT.clear()
            if phase=='post':
                def change(*args,**kw):
                    (self.project/'draft.md').write_text('Changed elsewhere\n')
                    return None,'edited',0
                with patch.object(m.project_copy.native_workers,'launch',side_effect=change):
                    self.assertTrue(self.run_copy()['isError'])
                (self.project/'draft.md').write_text('Draft only.\n')
            else:
                with patch.object(m,'WAIT_SECONDS',0):
                    r=self.run_copy()
                    k=json.loads(r['content'][0]['text'])['pending']
                    self.assertFalse(m.PENDING[k][1].result(timeout=15)['isError'])
                (self.profile/'projects.json').write_text('{}')
                r=m.invoke('agent_cast_result',dict(pending=k))
                self.assertTrue(r['isError'])
                self.assertNotIn('Reviewed.',str(r))

if __name__=='__main__': unittest.main()
