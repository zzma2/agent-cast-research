"""Compile the production display reader and verify isolation, expiry and ordering."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]

@unittest.skipUnless(sys.platform=='darwin','Cast Meter targets macOS')
class ActivityReader(unittest.TestCase):
    def test_live_pending_expiry_and_untrusted_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            main=root/'main.swift'
            main.write_text("""import Foundation
typealias Obj = [String:Any]
let testRoot=URL(fileURLWithPath:CommandLine.arguments[1])
let rows=Activity.read(testRoot,now:5000)
print(rows.map { $0.phase.rawValue }.joined(separator:","))
print(rows.map { $0.elapsed(5000) }.joined(separator:","))
for entry in MeterMember.all {
    let step=rows.first?.members[entry.id]?.state.rawValue ?? "-"
    print([entry.key,entry.model,entry.app,entry.id,step].joined(separator:"|"))
}
""")
            tool=root/'read'
            subprocess.run(['swiftc','-module-cache-path',str(root/'cache'),
                            str(ROOT/'meter/Activity.swift'),str(ROOT/'meter/Locale.swift'),str(main),'-o',str(tool)],check=True)
            directory=root/'var/activity'
            directory.mkdir(parents=True)
            def row(n,phase,started,updated):
                path=directory/('%024x.json'%n)
                path.write_text(json.dumps(dict(phase=phase,started=started,updated=updated,
                    members={'codex':dict(started=started,at=started,state='testing')})))
                return path
            row(1,'waiting',4940,4999)
            row(2,'returned',4991,4995)
            row(3,'ready',4650,4700)
            row(4,'waiting',4500,4510)
            row(5,'private-text',4997,4998)
            row(6,'returned',4100,4600)
            row(7,'ready',2700,3200)
            row(8,'waiting',5100,5100)
            attack=row(9,'waiting',4980,4999)
            attack.rename(root/'external')
            attack.symlink_to(root/'external')
            row(10,'waiting',4950,4998)
            row(11,'ready',3910,4200)
            expired=row(12,'ready',4200,4870)
            expired.write_text(json.dumps(dict(json.loads(expired.read_text()),expires=4950)))
            check=lambda:subprocess.check_output([str(tool),str(root)],text=True).splitlines()
            actual=check()
            self.assertEqual(actual[:2],['waiting,waiting,ready,ready,returned','00:50,01:00,00:50,04:50,00:04'])
            # Quota records and event IDs must survive display name changes.
            self.assertEqual(actual[2:],['Claude|Claude|Claude Code|claude|-',
                                        'Codex|GPT|Codex|codex|testing',
                                        'Gemini|Gemini|Antigravity|gemini|-'])
            directory.rename(root/'other')
            directory.symlink_to(root/'other')
            self.assertEqual(check()[:2],['',''])

if __name__=='__main__':unittest.main()
