import hashlib
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from build_site import build, release_time, ROOT

class RecipesTest(unittest.TestCase):
    def test_release_boundary_and_asset_gating(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)/'site'
            self.assertEqual(build(datetime.fromisoformat('2027-01-08T10:59:59+00:00'), out), [])
            self.assertFalse((out/'recipes/cards').exists())
            self.assertNotIn('butternut-squash-soup', (out/'sitemap.xml').read_text())
            self.assertFalse((out/'recipe-content').exists())
            self.assertFalse((out/'scripts').exists())
            self.assertEqual(len(build(datetime.fromisoformat('2027-01-08T11:00:00+00:00'), out)), 1)
            recipe = out/'recipes/butternut-squash-soup/index.html'
            text = recipe.read_text()
            self.assertEqual(text.count('type="checkbox"'), 10)
            schema = json.loads(text.split('<script type="application/ld+json">')[1].split('</script>')[0])
            self.assertEqual(len(schema['recipeInstructions']), 5)
            self.assertEqual(schema['datePublished'], '2027-01-08T06:00:00-05:00')
            self.assertIn('maple syrup', text)
            self.assertIn('butternut-squash-soup/', (out/'sitemap.xml').read_text())
            self.assertEqual((out/'recipes/cards/butternut-squash-soup.webp').read_bytes(), (ROOT/'recipe-content/cards/butternut-squash-soup.webp').read_bytes())
            for p in ROOT.glob('*.html'):
                self.assertEqual(p.read_bytes(), (out/p.name).read_bytes())
            self.assertEqual((ROOT/'CNAME').read_bytes(), (out/'CNAME').read_bytes())
            build(datetime.fromisoformat('2026-12-17T00:00:00+00:00'), out)
            self.assertFalse(recipe.exists())  # Rebuild removes previously generated content.
    def test_eastern_dst(self):
        self.assertEqual(release_time('2027-07-09T06:00:00').isoformat(), '2027-07-09T06:00:00-04:00')
        for value in ['2027-03-14T02:30:00', '2027-11-07T01:30:00']:
            with self.assertRaises(ValueError): release_time(value)

if __name__ == '__main__': unittest.main()
