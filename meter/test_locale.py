"""Validate the menu bar catalog without launching apps or reading account data."""
import ast
import json
from pathlib import Path
import re
import unittest

ROOT=Path(__file__).resolve().parents[1]

class Localization(unittest.TestCase):
    def setUp(self):
        self.catalog={}
        path=ROOT/'meter/en.lproj/Localizable.strings'
        for line in path.read_text().splitlines():
            key,value=map(json.loads,line.removesuffix(';').split(' = ',1))
            self.assertNotIn(key,self.catalog)
            self.catalog[key]=value

    def test_labels_and_arguments(self):
        for key,value in self.catalog.items():
            self.assertEqual(key.count('%@'),value.count('%@'),key)
            self.assertNotIn('%',value.replace('%@',''))
            self.assertTrue(value.strip(),key)
            self.assertNotRegex(value,r'[\u4e00-\u9fff]')
        for source in ['main.swift','Handoff.swift','Activity.swift']:
            text=(ROOT/'meter'/source).read_text()
            for literal in re.findall(r'\btr\(("(?:\\.|[^"\\])*")',text):
                self.assertIn(json.loads(literal),self.catalog)

    def test_backend_alerts(self):
        for module in ('project','panel','desktop','onedrive'):
            code=(ROOT/'handoff'/(module+'.py')).read_text()
            for node in ast.walk(ast.parse(code)):
                if isinstance(node,ast.Call) and ast.unparse(node.func).endswith('Stop') and node.args:
                    if isinstance(node.args[0],ast.Constant):
                        self.assertIn(node.args[0].value,self.catalog)

    def test_bundle_and_shortcut(self):
        for file in ['meter/build.sh','Handoff.command','configure.py','README.md','README.en.md']:
            self.assertIn('Cast Meter.app',(ROOT/file).read_text())
        for file in ['meter/build.sh','Handoff.command','README.md','README.en.md']:
            self.assertNotIn('三家额度.app',(ROOT/file).read_text())

if __name__=='__main__':unittest.main()
