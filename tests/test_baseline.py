"""Baseline tests of existing lessons; never build or overwrite published media."""
import hashlib
import html
import os
import re
import shutil
import importlib.util
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TORUS = ROOT / 'Mathematics/Torus-Knot/render.py'
APOLLO = ROOT / 'History/Apollo-Software/priority_demo.py'
CHAPLIN = ROOT / 'Creative-Computing/Chaplin-Dance'


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TorusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load_module('torus_render', TORUS)
        cls.t = np.linspace(0, 2*np.pi, 4097)

    def test_closure(self):
        np.testing.assert_allclose(self.m.knot(0), self.m.knot(2*np.pi), atol=1e-12)

    def test_periodicity_vectorized(self):
        np.testing.assert_allclose(self.m.knot(self.t), self.m.knot(self.t+2*np.pi), atol=1e-12)

    def test_torus_surface_equation(self):
        x,y,z = self.m.knot(self.t).T
        np.testing.assert_allclose((np.hypot(x,y)-1.62)**2+z**2, 0.66**2, atol=1e-12)

    def test_frame_is_orthonormal(self):
        _, n, b = self.m.frame_at(self.t)
        tangent = self.m.unit(self.m.knot(self.t+0.0001)-self.m.knot(self.t-0.0001))
        basis = np.stack([tangent,n,b],axis=-1)
        np.testing.assert_allclose(basis.transpose(0,2,1)@basis, np.broadcast_to(np.eye(3), basis.shape), atol=1e-10)
        self.assertTrue(np.all(np.linalg.det(basis)>0.999999))

    def test_horizontal_tangent_bound(self):
        # Analytic derivative of current fixed (2,3) knot; cannot be vertical.
        dx = -1.98*np.sin(3*self.t)*np.cos(2*self.t)-2*(1.62+.66*np.cos(3*self.t))*np.sin(2*self.t)
        dy = -1.98*np.sin(3*self.t)*np.sin(2*self.t)+2*(1.62+.66*np.cos(3*self.t))*np.cos(2*self.t)
        self.assertGreaterEqual(float(np.hypot(dx,dy).min()), 2*(1.62-.66)-1e-12)

    def test_font_directory_override(self):
        # A real alternate path with spaces, without a trailing separator.
        with tempfile.TemporaryDirectory() as tmp:
            font_dir = Path(tmp)/'fonts with spaces'
            font_dir.mkdir()
            for name in ('DejaVuSansMono.ttf', 'DejaVuSerif.ttf'):
                shutil.copyfile(self.m.fontpath/name, font_dir/name)
            with patch.dict(os.environ, {'LDS_FONT_DIR': str(font_dir)}):
                portable = load_module('portable_torus', TORUS)
                self.assertEqual(portable.fontpath, font_dir)
                np.testing.assert_array_equal(np.asarray(portable.render(1.4)), np.asarray(self.m.render(1.4)))

    def test_missing_font_has_actionable_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, {'LDS_FONT_DIR': tmp}):
                with self.assertRaisesRegex(FileNotFoundError, 'DejaVuSansMono.ttf; set LDS_FONT_DIR'):
                    load_module('missing_font_torus', TORUS)

    def test_embedded_source_matches_download(self):
        page = TORUS.with_name('index.html').read_text(encoding='utf-8')
        match = re.search(r'<code id="python">(.*?)</code>', page, flags=re.S)
        self.assertIsNotNone(match)
        self.assertEqual(html.unescape(match.group(1)), TORUS.read_text(encoding='utf-8'))

    def test_preview_frame(self):
        im = self.m.render(1.4)
        self.assertEqual(im.size,(1080,1920))
        self.assertEqual(im.mode,'RGB')
        self.assertGreater(np.asarray(im).std(), 5)


class ApolloTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load_module('apollo', APOLLO)

    def test_priority(self):
        self.assertEqual(self.m.simulate(15,'priority'), (['Guidance','Control','Display'], ['Background'], 15))

    def test_arrival(self):
        self.assertEqual(self.m.simulate(15,'arrival'), (['Display','Background','Guidance'], ['Control'], 15))

    def test_budget_invariants_valid_domain(self):
        costs = dict(Display=15,Background=20,Guidance=35,Control=20)
        for policy in ('priority','arrival'):
            for interrupts in range(101):
                done,waiting,budget = self.m.simulate(interrupts,policy)
                self.assertCountEqual(done+waiting,costs.keys())
                self.assertGreaterEqual(budget,0)
                self.assertEqual(sum(costs[j] for j in done)+budget+interrupts,100)

    def test_negative_interrupts_should_be_rejected(self):
        with self.assertRaises(ValueError): self.m.simulate(-1,'arrival')

    def test_over_capacity_interrupts_should_be_rejected(self):
        with self.assertRaises(ValueError): self.m.simulate(101,'priority')

    def test_noninteger_interrupts_should_be_rejected(self):
        for value in (True, 1.5, "15", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError): self.m.simulate(value,'arrival')

    def test_unknown_policy_should_be_rejected(self):
        with self.assertRaises(ValueError): self.m.simulate(0,'unknown')


class ChaplinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = load_module('chaplin_build', CHAPLIN/'build.py')

    def test_hash_matches_reference_algorithm(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'source.webm'; p.write_bytes(b'archive fixture')
            self.assertEqual(self.build.sha256(p), hashlib.sha256(b'archive fixture').hexdigest())

    def test_hash_mismatch_stops_before_ffmpeg(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'source.webm'; p.write_bytes(b'not the archive')
            with patch.object(sys,'argv',['build.py','--source',str(p)]), patch.object(self.build,'run') as run:
                with self.assertRaisesRegex(SystemExit,'Archive hash mismatch'): self.build.main()
                run.assert_not_called()

    def test_missing_excerpt_stops_build(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(self.build,'ROOT',Path(tmp)), patch.object(sys,'argv',['build.py','--reuse-excerpt']), patch.object(self.build,'run') as run:
            with self.assertRaisesRegex(SystemExit,'Missing excerpt'): self.build.main()
            run.assert_not_called()

    def test_expected_frame_contract(self):
        self.assertEqual(self.build.LENGTH*self.build.FPS,624)

    def _verify(self, audio, width=1080):
        calls = []
        def fake(cmd):
            calls.append(cmd[0])
            if cmd[0]=='ffmpeg': return audio.astype(np.float32).tobytes()
            codec = 'aac' if cmd[-1].endswith('.mp4') else 'pcm_s16le'
            return json.dumps(dict(streams=[dict(codec_type='video',width=width,height=1920,r_frame_rate='24/1',codec_name='h264'),dict(codec_type='audio',codec_name=codec,sample_rate='44100',channels=2)],format=dict(duration='26'))).encode()
        with patch('subprocess.check_output',side_effect=fake):
            runpy.run_path(str(CHAPLIN/'verify.py'))
        return calls

    def test_verifier_accepts_valid_mocked_streams(self):
        self.assertEqual(self._verify(np.tile([.2,-.2],1000)), ['ffprobe','ffmpeg']*2)

    def test_verifier_rejects_silence(self):
        with self.assertRaises(AssertionError): self._verify(np.zeros(1000))

    def test_verifier_rejects_wrong_dimensions(self):
        with self.assertRaises(AssertionError): self._verify(np.full(1000,.2),width=720)

    def test_renderer_rejects_short_decoded_excerpt(self):
        # Two complete frames, but the contract requires 624. No archive is downloaded.
        with patch('subprocess.check_output',return_value=bytes(2*360*480)):
            with self.assertRaises(ValueError): runpy.run_path(str(CHAPLIN/'render.py'))

    def test_renderer_rejects_incomplete_frame_bytes(self):
        with patch('subprocess.check_output',return_value=bytes(360*480+1)):
            with self.assertRaisesRegex(ValueError,'complete 480x360'): runpy.run_path(str(CHAPLIN/'render.py'))

    @unittest.skipUnless(all((CHAPLIN/name).is_file() for name in ('LoveDataScience_The_Algorithm_of_a_Dance_Original_Piano.mp4','LoveDataScience_The_Algorithm_of_a_Dance_QuickTime.mov')), 'Generated media not checked into Git; run build.py first')
    def test_actual_media(self):
        subprocess.run([sys.executable,str(CHAPLIN/'verify.py')],check=True)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(); self.ids=set(); self.links=[]; self.tags=[]
        self.feed(path.read_text(encoding='utf-8'))
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        self.tags.append((tag,a))
        if 'id' in a: self.ids.add(a['id'])
        for attr in ('href','src','poster'):
            if attr in a and a[attr]: self.links.append(a[attr])


class PagesTests(unittest.TestCase):
    def test_keyboard_bypass(self):
        for page in ROOT.rglob('*.html'):
            with self.subTest(page=str(page.relative_to(ROOT))):
                tags = Page(page).tags
                links = [attrs for tag, attrs in tags if tag == 'a']
                self.assertIn(links[0].get('class'), ('skip-link', 'skip'))
                self.assertIn(links[0].get('href'), ('#main-content', '#main'))
                mains = [attrs for tag, attrs in tags if tag == 'main']
                self.assertEqual(len(mains), 1)
                self.assertEqual('#'+mains[0].get('id', ''), links[0]['href'])
                self.assertEqual(mains[0].get('tabindex'), '-1')

    def test_all_local_links_and_anchors(self):
        for page in ROOT.rglob('*.html'):
            if '.git' in page.parts: continue
            for link in Page(page).links:
                u=urlsplit(link)
                if u.scheme or u.netloc: continue
                with self.subTest(page=str(page.relative_to(ROOT)),link=link):
                    target=(page.parent/unquote(u.path)).resolve() if u.path else page
                    if target.is_dir(): target=target/'index.html'
                    self.assertTrue(target.is_relative_to(ROOT),str(target))
                    self.assertTrue(target.is_file(),str(target))
                    if u.fragment and target.suffix=='.html':
                        self.assertIn(unquote(u.fragment),Page(target).ids)

if __name__=='__main__': unittest.main()
