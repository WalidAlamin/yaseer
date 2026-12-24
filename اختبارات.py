import unittest
from yaseer import run

def go(src):
    out = []
    run(src, lambda *a: out.append(' '.join(a)))
    return out

class T(unittest.TestCase):
    def test_math(self): self.assertEqual(go('اطبع ٢ + ٣ * ٤'), ['14'])
    def test_loop(self): self.assertEqual(go('س=0\nكرر 3 مرات\nكرر 2 مرات\nس=س+1\nنهاية\nنهاية\nاطبع س'), ['6'])
    def test_else_if(self): self.assertEqual(go('اذا خطأ\nاطبع 1\nوالا اذا صح\nاطبع 2\nنهاية'), ['2'])
    def test_recursion(self): self.assertEqual(go('دالة ف(ن)\nإذا ن<=1\nأرجع 1\nنهاية\nأرجع ن*ف(ن-1)\nنهاية\nاطبع ف(5)'), ['120'])
    def test_text(self): self.assertEqual(go('اطبع وحد_الحروف("إلَى")'), ['الي'])
    def test_no_python(self):
        for bad in ['open("x")', 'اطبع __import__("os")', 'اطبع "a".__class__', 'import os', 'اطبع _print']:
            self.assertTrue(go(bad)[-1].startswith('خطأ'), bad)
    def test_line_number(self): self.assertIn('السطر 2', go('س = 1\nاطبع س / 0')[0])
    def test_index(self): self.assertTrue(go('ق=[1]\nاطبع ق[0]')[0].startswith('خطأ'))

    def test_dict(self): self.assertEqual(go('د=قاموس()\nد["أ"]=1\nد["أ"]=د["أ"]+1\nاطبع د["أ"]'), ['2'])
    def test_list_set(self): self.assertEqual(go('ق=[1،2]\nق[2]=5\nاطبع ق'), ['[1، 5]'])
    def test_no_read(self): self.assertIn('إذن', go('اطبع اقرأ("/etc/passwd")')[0])
    def test_crypto(self): self.assertEqual(go('م=مفتاح_جديد()\nاطبع فك_التشفير(شفر("سر"،م)،م)'), ['سر'])
    def test_wrong_key(self): self.assertIn('تعذر فك', go('اطبع فك_التشفير(شفر("سر"،مفتاح_جديد())،مفتاح_جديد())')[0])

unittest.main()
