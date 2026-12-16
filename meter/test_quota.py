import json,sys,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import quota as q
import tokens

class QuotaTests(unittest.TestCase):
    def test_codex_weekly_only(self):
        with patch.object(q,'exchange',return_value={'rateLimits':{'primary':{'windowDurationMins':10080,'usedPercent':8}}}) as ex:
            self.assertEqual(q.codex(),{'week':{'used':8,'reset':None}})
            self.assertEqual([r["method"] for r in ex.call_args.args[1]],['initialize','initialized','account/rateLimits/read'])
    def test_google(self):
        with patch.object(q.subprocess,'check_output',return_value=json.dumps({'num_turns':0,'response':
            'Gemini Models\tWeekly Limit Remaining\t79%\nClaude Models\tWeekly Limit Remaining\t88%'})) as popen:
            self.assertEqual(q.gemini(),{'week':{'used':21,'reset':None}})
            self.assertEqual(popen.call_args.args[0][1:],['usage','--json'])
    def test_window(self):
        for x in [True,None,-1,101,float('nan')]:self.assertIsNone(q.window(x,None))
        self.assertIsNone(q.window(16,10))
        self.assertEqual(q.window(0,None)['used'],0)
    def test_cache(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(q,'CACHE',Path(directory)/'limits.json'),patch.object(q.time,'time',return_value=6000) as t:
            q.CACHE.write_text(json.dumps({'accounts':{n:{'at':5900,'week':{'used':22,'reset':6500}} for n in q.PROVIDERS}}))
            with patch.object(q,'claude',side_effect=OSError) as m,patch.object(q,'codex',m),patch.object(q,'gemini',m):
                self.assertEqual(q.snapshot()['accounts']['Claude']['week']['used'],22)
                m.assert_not_called()
                data=q.snapshot(True)['accounts']['Claude']
                self.assertIn('error',data)
                self.assertEqual(data['week']['used'],22)
                t.return_value=6600
                self.assertNotIn('week',q.snapshot()['accounts']['Claude'])
    def test_cage(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(q,'HOME',Path(directory).resolve()), patch.object(q.subprocess,'run') as status, patch.object(q,'exchange') as ex:
            folder=q.HOME/'.claude-cage-downloads'
            folder.mkdir()
            profile=q.HOME/'.claude-cage'
            profile.mkdir()
            for f,data in [('projects',{'paths':[str(folder)]}),('environment',{'directory':str(folder)})]:
                (profile/(f+'.json')).write_text(json.dumps(data))
            info=dict(ready=True,network_open=True,vm_running=True,safety={'report':{'checks':[{'critical':True,'state':'failed'}]}})
            status.return_value.stdout=json.dumps({'status':'completed','data':info})
            with self.assertRaises(ValueError):q.claude()
            ex.assert_not_called()
            info['safety']['report']['checks'][0]['state']='passed'
            status.return_value.stdout=json.dumps({'status':'completed','data':info})
            with self.assertRaises(ValueError):q.claude()
            ex.assert_not_called()
            info['safety']['report']['checks']=[dict(id=k,critical=True,state='passed') for k in q.cage_guard.CHECKS]
            status.return_value.stdout=json.dumps({'status':'completed','data':info})
            ex.return_value={'rate_limits':{'five_hour':{'utilization_precise':3.7}}}
            self.assertEqual(q.claude()['short']['used'],3.7)
            cmd,requests,cwd,control=ex.call_args.args
            self.assertEqual(cmd[:2],[q.CAGE,'claude'])
            self.assertEqual(cwd,folder)
            self.assertEqual([r['request']['subtype'] for r in requests],['initialize','get_usage'])
            (folder/'unexpected').touch()
            with self.assertRaises(ValueError):q.claude()
            self.assertEqual(ex.call_count,1)
    def test_resumed_usage_counted_once_per_provider(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(tokens,'ROOT',Path(tmp)):
            day=tokens.datetime.date.today().strftime('%Y%m%d')
            key='12345678-abcd-1234-abcd-1234567890ab'
            for hour in ('10','11'):
                path=Path(tmp)/'runs'/('chat-'+day+'-'+hour+'0000-abc')
                path.mkdir(parents=True)
                for name in ('codex','antigravity'):
                    (path/(name+'.json')).write_text(json.dumps({'session':key}))
            with patch.object(tokens,'get_codex',return_value=(120,40,10)),patch.object(tokens,'get_gemini',return_value=(50,5,6)):
                rows=tokens.history()
            self.assertEqual(len(rows),2)
            for provider,n in [('Codex',120),('Gemini',50)]:
                self.assertEqual(sum(r[provider][0] for r in rows if r.get(provider)),n)
                self.assertEqual(rows[0][provider][0],n)
                self.assertIsNone(rows[1][provider])

    def test_history_failed(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(tokens,'ROOT',Path(directory)):
            folder=tokens.ROOT/'runs'/tokens.datetime.date.today().strftime('chat-%Y%m%d-120000-abc')
            folder.mkdir(parents=True)
            (folder/'codex.task').touch()
            row=tokens.history()[0]
            self.assertIsNone(row['Codex'])
            self.assertNotIn('Gemini',row)
if __name__=='__main__':unittest.main()
