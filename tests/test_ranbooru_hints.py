"""Ranbooru's hover descriptions (javascript/ranbooru_hints.js) must name
real setting titles, and descriptions must not reappear as inline text."""
import ast
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, 'scripts', 'ranbooru.py')
HINTS = os.path.join(ROOT, 'javascript', 'ranbooru_hints.js')


def literal_labels():
    """Every literal label= string passed to a call in ranbooru.py."""
    with open(SCRIPT, encoding='utf-8') as handle:
        tree = ast.parse(handle.read())
    labels = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            for keyword in node.keywords:
                if (keyword.arg == 'label'
                        and isinstance(keyword.value, ast.Constant)
                        and isinstance(keyword.value.value, str)):
                    labels.add(keyword.value.value)
    return labels


def hint_keys():
    with open(HINTS, encoding='utf-8') as handle:
        source = handle.read()
    body = source[source.index('RANBOORU_HINTS = {'):]
    body = body[:body.index('};')]
    # Keys are JS double-quoted strings, which JSON can read.
    return [json.loads(key) for key in
            re.findall(r'^\s*("(?:[^"\\]|\\.)*")\s*:', body, re.M)]


class RanbooruHintTests(unittest.TestCase):
    def test_every_hint_names_a_setting(self):
        labels = literal_labels()
        keys = hint_keys()
        self.assertGreater(len(keys), 20)
        self.assertEqual(sorted(set(keys) - labels), [])

    def test_no_inline_descriptions(self):
        with open(SCRIPT, encoding='utf-8') as handle:
            tree = ast.parse(handle.read())
        found = [node.lineno for node in ast.walk(tree)
                 if isinstance(node, ast.Call)
                 and any(k.arg == 'info' for k in node.keywords)]
        self.assertEqual(found, [], 'put descriptions in ranbooru_hints.js')


if __name__ == '__main__':
    unittest.main()
