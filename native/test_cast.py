import importlib.util, json, pathlib, unittest, tempfile, subprocess,sys
from unittest.mock import patch
file=pathlib.Path(__file__).resolve().parent/"agent-cast/server.py"
spec=importlib.util.spec_from_file_location("native_cast", file)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
request={"target":"both","mode":"ask","task":"请计算 A=0.8，B=0.9，C=0 的均值。"}

def fake(folder,who,task,brief,work,deep=False):
    if who=="codex" and work:
        (folder/who).mkdir()
        (folder/who/"score.py").write_text("def f():\n    return 2\n")
    return {"receipt":"aabbccdd","result":who+" 样本量为 3。"}

class NativeTests(unittest.TestCase):
    def setUp(self):
        m.RECENT.clear()
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root=patch.object(m,"ROOT",pathlib.Path(tmp.name).resolve())
        root.start()
        self.addCleanup(root.stop)
        gate=patch.object(m,'require_approval_mode')
        self.gate=gate.start()
        self.addCleanup(gate.stop)

    def test_gate_failure_prevents_all_workers(self):
        self.gate.side_effect=m.team.shared.Stop('private')
        with patch.object(m.team,"worker") as w:
            out=m.dispatch(request)
            self.assertTrue(out['isError'])
            self.assertNotIn('private',str(out))
            w.assert_not_called()
            self.assertFalse((m.ROOT/'runs').exists())

    def test_host_information_in_both_directions(self):
        with patch.object(m.team,'worker',side_effect=fake) as w:
            for field in ('task','codex_brief','gemini_brief'):
                for s in ('查询本机 IP','public IP','１０．０．０．１','10[.]0[.]0[.]1','::ffff:192.0.2.1','curl checkip'):
                    self.assertTrue(m.dispatch(dict(request,**{field:s}))['isError'])
            w.assert_not_called()
        with patch.object(m.team,'worker',return_value={'receipt':'cafebabe','result':'2001:db8::2'}):
            out=m.dispatch(request)
            self.assertTrue(out['isError'])
            self.assertNotIn('2001:db8',str(out))

    def test_different_briefs_once(self):
        with patch.object(m.team,'worker',side_effect=fake) as w:
            self.assertFalse(m.dispatch(dict(request,codex_brief="核对算法",gemini_brief="设计对照"))['isError'])
            self.assertEqual({c.args[1]:c.args[3] for c in w.call_args_list},
                             {'codex':'核对算法','antigravity':'设计对照'})
            self.assertEqual(w.call_count,2)
            self.gate.assert_called_once()

    def test_discovery_no_workers(self):
        with patch.object(m.team,"worker") as w:
            tool=m.rpc({'method':'tools/list'})['tools'][0]
            self.assertIn('自主按需',tool['description'])
            self.assertIn('逐次',tool['description'])
            self.assertNotIn('cage',tool['description'].lower())
            self.assertEqual(m.VERSION,json.loads((file.parent/'plugin.json').read_text())['version'])
            self.gate.assert_not_called()
            w.assert_not_called()
    def test_bad(self):
        with patch.object(m.team,"worker") as worker:
            for arg in [None,{},dict(request,mode='exec'),dict(request,fresh=1),dict(request,deep='true'),dict(request,command="ls"),dict(request,target='claude'),
                        dict(request,target='gemini',mode='work'),dict(request,folder='/'),dict(request,task=2),
                        dict(request,target='gemini',codex_brief='extra')]+[dict(request,task=t) for t in
                        ['2001:db8::1','::1','ssh_connection','/Users/test','127.0.0.1','foo@example.com','a'*1001,'a\u202eb','https://example.org','API_KEY=foobar']]:
                self.assertTrue(m.dispatch(arg)["isError"],arg)
            worker.assert_not_called()
    def test_slow_reply_is_not_redispatched(self):
        import threading
        done=threading.Event()
        def slow(*args):
            done.wait(3)
            return fake(*args)
        self.addCleanup(m.PENDING.clear)
        with patch.object(m.team,'worker',side_effect=slow) as w:
            with patch.object(m,'WAIT_SECONDS',0):
                first=m.invoke('agent_cast',dict(request,target='gemini'))
                key=json.loads(first['content'][0]['text'])['pending']
                self.assertTrue(m.invoke('agent_cast',request)['isError'])
                self.assertTrue(m.invoke('agent_cast_result',{'pending':'../anything'})['isError'])
                self.assertNotIn('aabbccdd',str(m.invoke('agent_cast_result',{'pending':key})))
            done.set()
            m.PENDING[key][1].result(timeout=3)
            self.gate.side_effect=ValueError()
            self.assertTrue(m.invoke('agent_cast_result',{'pending':key})['isError'])
            self.gate.side_effect=None
            retrieved=m.invoke('agent_cast_result',{'pending':key})
            self.assertIn('aabbccdd',str(retrieved))
            self.assertTrue(m.invoke('agent_cast_result',{'pending':key})['isError'])
            self.assertEqual(w.call_count,1)
    def test_expired_result(self):
        from concurrent.futures import Future
        job=Future()
        job.set_result('private')
        m.PENDING['x']=(0,job)
        response=m.invoke('agent_cast_result',{'pending':'x'})
        self.assertNotIn('private',str(response))
        self.assertTrue(response['isError'])
        self.assertNotIn('x',m.PENDING)
    def test_ask(self):
        with patch.object(m.team,"worker",side_effect=fake):
            for key in ('both','codex','gemini'):
                m.RECENT.clear()
                data=json.loads(m.dispatch(dict(request,target=key))["content"][0]["text"])
                self.assertEqual(set(data["answers"]), {'codex','gemini'} if key=='both' else {key})
    def test_partial(self):
        def one(*args):
            if args[1]=='codex':raise OSError('/private/sensitive')
            return fake(*args)
        with patch.object(m.team,"worker",side_effect=one):
            data=m.dispatch(request)["content"][0]["text"]
            self.assertNotIn('sensitive',data)
            self.assertEqual(json.loads(data)['failed'],['codex'])
    def test_duplicate(self):
        with patch.object(m.team,"worker",side_effect=fake) as w:
            one=dict(request,target="gemini")
            self.assertFalse(m.dispatch(one)["isError"])
            dup=m.dispatch(one)
            self.assertTrue(dup["isError"])
            self.assertNotIn("aabbccdd",str(dup))
            self.assertEqual(w.call_count,1)
            both=json.loads(m.dispatch(request)["content"][0]["text"])
            self.assertEqual(both["skipped_duplicates"],["gemini"])
            self.assertEqual(list(both["answers"]),["codex"])
            for key in ("fresh","deep"):
                self.assertFalse(m.dispatch(dict(one,**{key:True}))["isError"])
            with patch.object(m.time,"monotonic",return_value=max(m.RECENT.values())+1):
                self.assertFalse(m.dispatch(one)["isError"])
            self.assertEqual(w.call_count,5)
    def test_retry_failed_only(self):
        with patch.object(m.team,"worker",side_effect=lambda *a: fake(*a) if a[1]=="codex" else None):
            self.assertFalse(m.dispatch(request)["isError"])
        with patch.object(m.team,"worker",side_effect=fake) as w:
            self.assertFalse(m.dispatch(request)["isError"])
            self.assertEqual(w.call_count,1)
            self.assertEqual(w.call_args.args[1],"antigravity")
    def test_modes(self):
        import runpy,re,os
        compose=runpy.run_path(str(m.team.CAST))["compose_prompt"]
        def process(args,**kw):
            task=pathlib.Path(args[5]).read_text()
            ticket=re.search(r"回执 ([a-f0-9]{8})",task)[1]
            with patch.dict(os.environ,kw["env"]):
                if args[3]=="ask":
                    prompt=compose({"id":"ask","write":False},"/Users/private",task)
                    self.assertNotIn("/Users",prompt)
                    self.assertIn("不得使用工具",prompt)
                    self.assertEqual("200字" in prompt,not deep)
                else:self.assertIn("apply_patch",task)
            return subprocess.CompletedProcess(args,0,ticket+"\n[接下来]","")
        with patch.object(m.team.subprocess,"run",side_effect=process) as w:
            for who,work,deep,expected in [
                ("antigravity",False,False,"gemini-4-neon-medium"),
                ("antigravity",False,True,"gemini-4-neon-high"),
                ("antigravity",True,False,"gemini-4-neon-high"),
                ("codex",False,True,"high"),("codex",True,False,"work"),("codex",False,False,"ask")]:
                folder=pathlib.Path(tempfile.mkdtemp(dir=m.ROOT))
                m.team.worker(folder,who,"任务","要求",work,deep)
                self.assertIn(expected,w.call_args.args[0])
    def test_source(self):
        with patch.object(m.team,"worker",side_effect=fake):
            data=json.loads(m.dispatch(dict(request,mode="work"))["content"][0]["text"])
            self.assertEqual(data["answers"]["codex"]["files"]["score.py"],"def f():\n    return 2\n")
    def test_stdio(self):
        calls=[{"method":"initialize","id":1},{"method":"notifications/initialized"},{"method":"tools/list","id":2},
               {"method":"ping","id":3},{"method":"tools/call","id":4,"params":{"name":"other"}}]
        out=subprocess.check_output([sys.executable,"-I","-B",str(file)],input="".join(json.dumps(x)+"\n" for x in calls),text=True)
        replies=[json.loads(x) for x in out.splitlines()]
        self.assertEqual([r["id"] for r in replies],[1,2,3,4])
        self.assertEqual(replies[1]["result"]["tools"][0]["name"],"agent_cast")
        self.assertTrue(replies[-1]["result"]["isError"])
class ApprovalTests(unittest.TestCase):
    def test_host_policy(self):
        plugin=dict(name='agent-cast',enabled=True,loaded=True,always=False)
        with patch.object(m.team.shared,'ready') as ready,patch.object(m.subprocess,'run') as run:
            for items in ([plugin],[],[plugin,plugin],[dict(plugin,always=True)],
                          [dict(plugin,enabled=False)],[dict(plugin,loaded=False)],[dict(name='agent-cast')]):
                run.return_value.stdout=json.dumps(dict(status='completed',data=dict(body=dict(plugins=items))))
                if items==[plugin]:m.require_approval_mode()
                else:
                    with self.assertRaises(ValueError):m.require_approval_mode()
            ready.side_effect=m.team.shared.Stop('offline')
            run.reset_mock()
            with self.assertRaises(m.team.shared.Stop):m.require_approval_mode()
            run.assert_not_called()

if __name__=='__main__': unittest.main()
