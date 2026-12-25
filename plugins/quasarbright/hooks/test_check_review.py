"""python3 hooks/test_check_review.py"""
import importlib.util, os, tempfile, unittest, uuid
spec = importlib.util.spec_from_file_location('cr', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check-review.py'))
cr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)
SHA = '42433dc' + '0' * 33
LINK = 'Play it: https://quasarbright.github.io/demo/'
GOOD = 'for: 42433dc demo/art-5\nux-review: done at 42433dc\nplaytest: skipped: only sounds changed here\nmark: done at 42433dc\npam: done at 42433dc.\nfindings: none open\n'


class Review(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(); cr.FILES = self.dir.name
        for d in ('review/records', 'personas', 'demo/art-5'): os.makedirs(os.path.join(cr.FILES, d))
        for p in ('mark', 'pam'): open('%s/personas/%s.md' % (cr.FILES, p), 'w').close()
        cr.head = lambda repo: SHA
        self.session = uuid.uuid4().hex

    def record(self, text):
        with open(cr.FILES + '/review/records/r.md', "w") as fh: fh.write(text)

    def post(self, text='', *files):
        return cr.check({'session_id': self.session, 'tool_input': {'text': text, 'attached_outputs': [
            {'kind': 'file', 'ref': '%s/%s' % (cr.FILES, f)} for f in files]}})

    def test_link_without_a_record_is_stopped(self): self.assertIn('no review record', self.post(LINK))
    def test_full_record_passes(self): self.record(GOOD); self.assertIsNone(self.post(LINK))
    def test_second_try_passes(self): self.post(LINK); self.assertIsNone(self.post(LINK))
    def test_new_commit_stops_again(self):
        self.post(LINK); cr.head = lambda repo: 'abc1234' + '0' * 33
        self.assertIn('abc1234', self.post(LINK))
    def test_record_for_an_older_commit_is_stopped(self):
        self.record(GOOD.replace('42433dc', '3dce5e7')); self.assertIn('no review record', self.post(LINK))
    def test_review_before_the_last_fix_is_stopped(self):
        self.record(GOOD.replace('ux-review: done at 42433dc', 'ux-review: done at 3dce5e7'))
        self.assertIn('ux-review: "done at 3dce5e7" is older', self.post(LINK))
    def test_missing_persona_is_stopped(self):
        self.record(GOOD.replace('mark: done at 42433dc\n', '')); self.assertIn('mark:', self.post(LINK))
    def test_skip_needs_a_reason(self):
        self.record(GOOD.replace('only sounds changed here', 'n/a')); self.assertIn('playtest:', self.post(LINK))
    def test_open_findings_are_stopped(self):
        self.record(GOOD.replace('none open', '3 open')); self.assertIn('findings', self.post(LINK))
    def test_clip_needs_record_and_canvas_link(self):
        out = self.post('Slash clip', 'demo/art-5/1.mp4')
        self.assertIn('pictures in demo/art-5', out); self.assertIn('review canvas', out)
    def test_covered_clip_with_canvas_link_passes(self):
        self.record(GOOD)
        self.assertIsNone(self.post('https://claude.ai/artifact/x#artboard-Slash-A', 'demo/art-5/1.mp4'))
    def test_plain_text_and_documents_pass(self): self.assertIsNone(self.post('Done.', 'demo/notes.md'))
    def test_unreadable_repo_passes(self): cr.head = lambda repo: ''; self.assertIsNone(self.post(LINK))
    def test_sketch_goes_by_name(self):
        link = 'https://quasarbright.github.io/sketches/snake/'
        self.assertIn('sketches/snake', self.post(link)); self.session = 'b'
        self.record(GOOD.replace('for: 42433dc', 'for: 42433dc sketches/snake')); self.assertIsNone(self.post(link))


if __name__ == '__main__': unittest.main()
