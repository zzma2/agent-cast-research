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
    def test_bad(self):
        with patch.object(m.team,"worker") as worker:
            for arg in [None,{},dict(request,mode='exec'),dict(request,fresh=1),dict(request,deep='true'),dict(request,command="ls"),dict(request,target='claude'),
                        dict(request,target='gemini',mode='work'),dict(request,folder='/'),dict(request,task=2),
                        dict(request,target='gemini',codex_brief='extra')]+[dict(request,task=t) for t in
                        ['2001:db8::1','::1','ssh_connection','/Users/test','127.0.0.1','foo@example.com','a'*1001,'a\u202eb','https://example.org','API_KEY=foobar']]:
                self.assertTrue(m.dispatch(arg)["isError"],arg)
            worker.assert_not_called()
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
if __name__=='__main__': unittest.main()
