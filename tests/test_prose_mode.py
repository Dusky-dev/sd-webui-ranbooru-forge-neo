"""Prose mode's prompt splitter (split_prose / join_prose)."""
import ast
import re
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / 'scripts' / 'ranbooru.py'
FUNCTIONS = {'_prose_brackets', '_prose_segments', '_prose_like_tag', '_prose_capital',
             'split_prose', 'join_prose'}


def load_helpers():
    parsed = ast.parse(MODULE_PATH.read_text(encoding='utf-8'))
    nodes = [node for node in parsed.body
             if (isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS)
             or (isinstance(node, ast.Assign) and any(
                 isinstance(t, ast.Name) and t.id.startswith('PROSE_')
                 for t in node.targets))]
    found = {n.name for n in nodes if isinstance(n, ast.FunctionDef)}
    if found != FUNCTIONS:
        raise AssertionError(f'Missing helpers: {FUNCTIONS - found}')
    namespace = {'re': re}
    module = ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[]))
    exec(compile(module, str(MODULE_PATH), 'exec'), namespace)
    return namespace


H = load_helpers()


def split(prompt):
    return H['split_prose'](prompt)


class SplitProseTests(unittest.TestCase):
    def assertRoundTrip(self, prompt):
        self.assertEqual(''.join(split(prompt)), prompt)

    def test_tags_only(self):
        for prompt in ('masterpiece, 1girl, (red hoodie:1.2), <lora:x:0.8>',
                       '1girl, (masterpiece. best:1.2), solo',
                       'score_9, score_8_up, [smile|frown]',
                       '1girl,\nsolo, smile'):
            self.assertEqual(split(prompt), (prompt, '', ''))

    def test_empty(self):
        self.assertEqual(split(''), ('', '', ''))
        self.assertEqual(split('   '), ('   ', '', ''))
        self.assertEqual(split(None), (None, '', ''))

    def test_prose_only(self):
        self.assertEqual(split('A girl stands in the rain.'),
                         ('', '', 'A girl stands in the rain.'))

    def test_prose_with_commas_stays_whole(self):
        self.assertEqual(
            split('1girl, solo, A girl, smiling softly, stands in the rain.'),
            ('1girl, solo', ', ', 'A girl, smiling softly, stands in the rain.'))

    def test_capitalised_tag_before_prose(self):
        self.assertEqual(split('1girl, Hatsune Miku, She sings, loudly.'),
                         ('1girl, Hatsune Miku', ', ', 'She sings, loudly.'))

    def test_line_break_starts_the_prose(self):
        self.assertEqual(split('tags, more\nthe sun, warm, shines.'),
                         ('tags, more', '\n', 'the sun, warm, shines.'))
        self.assertEqual(split('1girl,\nShe walks home slowly, humming.'),
                         ('1girl', ',\n', 'She walks home slowly, humming.'))

    def test_long_phrase_without_punctuation(self):
        self.assertEqual(
            split('score_9, 1girl, a woman walking down a busy street at night'),
            ('score_9, 1girl', ', ', 'a woman walking down a busy street at night'))

    def test_weights_inside_prose(self):
        prompt = '1girl, The (red:1.2) car, parked outside, gleams.\n\nIt is late.'
        tags, _, prose = split(prompt)
        self.assertEqual(tags, '1girl')
        self.assertEqual(prose, 'The (red:1.2) car, parked outside, gleams.\n\nIt is late.')
        self.assertRoundTrip(prompt)

    def test_stray_brackets_are_plain_text(self):
        self.assertEqual(split('1girl, >_<, solo, She waves at you.'),
                         ('1girl, >_<, solo', ', ', 'She waves at you.'))
        self.assertEqual(split('1girl, <3, :(, She cries.'),
                         ('1girl, <3, :(', ', ', 'She cries.'))
        # An unclosed bracket can't hide prose on the next line.
        self.assertEqual(split('1girl, (smile\nshe waves at you.'),
                         ('1girl, (smile', '\n', 'she waves at you.'))

    def test_punctuation_tags_are_not_sentences(self):
        for prompt in ('1girl, ?, solo', '1girl, !?, ..., solo', 'spoken_ellipsis, ...'):
            self.assertEqual(split(prompt), (prompt, '', ''))

    def test_keywords_are_not_capitals(self):
        self.assertEqual(split('1girl, solo BREAK, the sun, warm, shines.'),
                         ('1girl, solo BREAK, the sun, warm', ', ', 'shines.'))
        self.assertEqual(split('1girl BREAK\nthe sun, warm, shines.'),
                         ('1girl BREAK', '\n', 'the sun, warm, shines.'))

    def test_tags_stop_the_walk_back(self):
        # A capitalised name is not taken as the start of the sentence when
        # a tag sits between it and the prose.
        self.assertEqual(split('1girl, Hatsune Miku, solo, she sings loudly.'),
                         ('1girl, Hatsune Miku, solo', ', ', 'she sings loudly.'))
        # Known limit: right before a lowercase sentence, the name is taken
        # as its start. A line break before the prose avoids this.
        self.assertEqual(split('1girl, Hatsune Miku, she sings loudly.'),
                         ('1girl', ', ', 'Hatsune Miku, she sings loudly.'))
        self.assertEqual(split('1girl, Hatsune Miku\nshe sings loudly.'),
                         ('1girl, Hatsune Miku', '\n', 'she sings loudly.'))

    def test_titles_ending_in_punctuation_are_tags(self):
        for prompt in ('1girl, k-on!, blue hair', '1girl, bocchi_the_rock!, solo',
                       '1girl, haikyuu!!, solo', 'love_live!, 1girl'):
            self.assertEqual(split(prompt), (prompt, '', ''))
        # Known limit: a spaced title with ! reads as a sentence.
        self.assertEqual(split('1girl, love live!, solo'),
                         ('1girl', ', ', 'love live!, solo'))

    def test_round_trips(self):
        for prompt in ('a, b, C d e. f', '(x, y), z w v u t s', 'x\n\n  Y is here.'):
            self.assertRoundTrip(prompt)


class JoinProseTests(unittest.TestCase):
    def test_join(self):
        join = H['join_prose']
        self.assertEqual(join('a, b', ', ', 'Prose.'), 'a, b, Prose.')
        self.assertEqual(join('a, b,', ',\n', 'Prose.'), 'a, b,\nProse.')
        self.assertEqual(join('', '', 'Prose.'), 'Prose.')
        self.assertEqual(join('a', '', ''), 'a')
        self.assertEqual(join(['a', 'b'], '\n', 'P.'), ['a\nP.', 'b\nP.'])
        # No separator (prompt was prose only): a comma goes between.
        self.assertEqual(join('a, b', '', 'Prose.'), 'a, b, Prose.')


if __name__ == '__main__':
    unittest.main()
