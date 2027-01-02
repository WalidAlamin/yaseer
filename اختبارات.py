import importlib.util, os, unittest
from yaseer import run, make_env, TASHKEEL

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

class M(unittest.TestCase):
    def check(self, src, result): self.assertEqual(go(src), [result])
    def test_round(self): self.check('اطبع قرّب(٧٣٫٣٣٣٣، ٢)', '73.33')
    def test_trig(self): self.check('اطبع جا(30)، جتا(90)، ظا(45)', '0.5 0 1')
    def test_tan90(self): self.assertIn('غير معرّف', go('اطبع ظا(90)')[0])
    def test_calculus(self): self.check('دالة د(س)\nأرجع س*س\nنهاية\nاطبع مشتقة(د،3)، مشتقة_ثانية(د،3)، تكامل(د،0،3)، حل(د،0،1)', '6 2 9 0')
    def test_matrix(self): self.check('م=[[1،2]،[3،4]]\nاطبع ضرب_مصفوفات(م،معكوس(م))، محدد(م)', '[[1، 0]، [0، 1]] -2')
    def test_system(self): self.check('اطبع حل_معادلات([[2،1]،[1،3]]،[5،10])', '[1، 3]')
    def test_singular(self): self.assertIn('معكوس', go('اطبع معكوس([[1،2]،[2،4]])')[0])
    def test_finance(self): self.check('اطبع قسط_شهري(10000،5،12)، فائدة_مركبة(1000،7،3)، معدل_العائد_الداخلي([-100،110])', '856.07 1225.04 10')
    def test_domain(self): self.assertIn('مجال', go('اطبع جذر(-1)')[0])
    def test_huge(self): self.assertIn('الأس', go('اطبع أس(9،999999999)')[0])

class D(unittest.TestCase):
    base = 'ق=قاعدة("ذاكرة")\nأنشئ_جدول(ق،"ط"،["ا"،"د"])\nأدرج(ق،"ط"،["سارة"،90])\nأدرج(ق،"ط"،["علي"،45])\n'
    def test_crud(self):
        src = self.base + 'حدّث(ق،"ط"،"د"،60،"ا"،"=="،"علي")\nاحذف(ق،"ط"،"د"،">"،80)\nاطبع اختر(ق،"ط")'
        self.assertEqual(go(src), ['[[علي، 60]]'])
    def test_injection(self): self.assertEqual(go(self.base + 'اطبع اختر(ق،"ط"،"ا"،"=="،"x\' OR 1=1 --")'), ['[]'])
    def test_no_permission(self): self.assertIn('إذن', go('ق=قاعدة("x.db")')[0])
    def test_no_attach(self):
        for sql in ["ATTACH 'x.db' AS x", "VACUUM INTO 'x.db'"]:
            self.assertTrue(go(f'ق=قاعدة("ذاكرة")\nاستعلم(ق،"{sql}")')[0].startswith('خطأ'), sql)
        self.assertFalse(os.path.exists('x.db'))

class S(unittest.TestCase):
    def check(self, src, result): self.assertEqual(go(src), [result])
    def test_stats(self): self.check('د=[2،4،4،4،5،5،7،9]\nاطبع متوسط(د)، وسيط(د)، منوال(د)، تباين(د)، σ(د)', '5 4.5 [4] 4 2')
    def test_regression(self): self.check('اطبع خط_الانحدار([1،2،3]،[3،5،7])، معامل_الارتباط([1،2،3]،[3،5،7])', '[2، 1] 1')
    def test_counting(self): self.check('اطبع ق(5،2)، ل(5،2)، 5!', '10 20 120')
    def test_complex(self): self.check('ع=3+4ت\nاطبع ع، مقياس(ع)، مرافق(ع)، ت²', '3 + 4ت 5 3 - 4ت -1')
    def test_quadratic(self): self.check('اطبع حل_تربيعية(1،-2،5)', '[1 + 2ت، 1 - 2ت]')
    def test_symbols(self): self.check('اطبع √16، 2^3، -2²، 6×2÷3، 3≥2، 1≠1', '4 8 -4 4 صح خطأ')
    def test_power_names(self): self.check('س=3\nاطبع س²+√(س²)', '12')
    def test_not_equal(self): self.check('اطبع 3!=6', 'صح')
    def test_trig_names(self): self.check('اطبع ظتا(45)، قا(60)، قتا(30)', '1 2 2')
    def test_ode(self):
        self.check('دالة د(س،ص)\nأرجع ص\nنهاية\nاطبع قرّب(معادلة_تفاضلية(د،0،1،1)،6)', '2.718282')
        self.check('دالة د(س،ص،م)\nأرجع -ص\nنهاية\nاطبع قرّب(معادلة_تفاضلية_ثانية(د،0،0،1،π/2)،6)', '1')
    def test_arabic_digits(self):
        out = []; run('اطبع 3.5، [12]', lambda *a: out.append(' '.join(a)), arabic=True)
        self.assertEqual(out, ['٣٫٥ [١٢]'])

class E(unittest.TestCase):
    def test_comments(self):
        self.assertEqual(go('# أ\n// ب\n/* ج\nد */\nاطبع 1 // هـ\nاطبع /* و */ 2\nاطبع "// ليس تعليقاً /*"'), ['1', '2', '// ليس تعليقاً /*'])
    def test_line_after_block(self): self.assertIn('السطر 4', go('/*\n\n*/\nاطبع 1/0')[0])
    def test_messages(self):
        cases = {'اطبع "أ': 'غير مغلق', '/* أ': 'تعليق غير مغلق', 'إذا 1 = 1\nنهاية': '==', 'نهاية': 'زائدة',
                 'وإلا': 'دون «إذا»', 'كرر 3 مرات\nاطبع 1': 'السطر 1', 'العداد=1\nاطبع العدد': 'هل تقصد «العداد»',
                 'اطبع طول(5)': '«طول»', 'دالة ف(س)\nأرجع س\nنهاية\nف(1،2)': '«ف»', 'اطبع جذر()': '«جذر»',
                 'س=5\nس(1)': 'ليس دالة', 'لكل ع في 5\nنهاية': '«لكل»', 'اطبع 3 > "أ"': 'المقارنة',
                 'ع=0\nدالة ز()\nع=ع+1\nنهاية\nز()': 'داخل الدالة'}
        for src, part in cases.items():
            self.assertIn(part, go(src)[-1], src)

class X(unittest.TestCase):
    def test_lessons_run(self):
        import glob, builtins
        answers = {'04': ['وليد', '2000'], '10': list(map(str, range(1, 11)))}
        files = sorted(glob.glob('أمثلة/دروس/*.يسر'))
        self.assertEqual(len(files), 10)
        for path in files:
            replies, out = iter(answers.get(os.path.basename(path)[:2], [])), []
            write = lambda *a: out.append(' '.join(a))
            env = make_env(write, lambda q: next(replies))
            self.assertTrue(run(open(path, encoding='utf-8').read(), write, env), (path, out))

class A(unittest.TestCase):
    def test_all_output_arabic(self):
        out = []
        src = 'اطبع "عندي 3 كتب بسعر 2.5"\nاطبع ["غرفة 12"]\nاطبع "10.0.0.5 و abc123"\nدالة ف(س)\nنهاية\nف(1،2)'
        run(src, lambda *a: out.append(' '.join(a)), arabic=True)
        self.assertEqual(out[:3], ['عندي ٣ كتب بسعر ٢٫٥', '[غرفة ١٢]', '١٠.٠.٠.٥ و abc123'])
        self.assertIn('(٢)', out[3])

class T2(unittest.TestCase):
    def test_keep_manual(self):
        from yaseer_text import keep_manual
        self.assertEqual(keep_manual('المُشَكَّلة هنا', 'المُشْكِلَةُ هُنَا'), 'المُشَكَّلة هُنَا')
    @unittest.skipUnless(importlib.util.find_spec('text2tashkeel'), 'text2tashkeel غير مثبت')
    def test_diacritize(self):
        out = go('اطبع شكّل("العلم نور")')[0]
        self.assertEqual(TASHKEEL.sub('', out), 'العلم نور'); self.assertNotEqual(out, 'العلم نور')

class L(unittest.TestCase):
    def test_multiline_list(self):
        self.assertEqual(go('ق = [\n 1،\n 2\n]\nاطبع ق'), ['[1، 2]'])
        self.assertIn('السطر 4', go('ق = [\n1\n]\nاطبع 1/0')[0])

class F(unittest.TestCase):
    prog = 'دالة عد(م) يحتاج ملفات\nأرجع طول(اقرأ(م))\nنهاية\n'
    def mode(self, src, mode):
        out = []
        ok = run(src, lambda *a: out.append(' '.join(a)), mode=mode)
        return ok, '\n'.join(out)
    def test_undeclared(self):
        self.assertIn('تحتاج خدمة «ملفات»', go('دالة ف()\nأرجع اقرأ("x")\nنهاية\nف()')[0])
    def test_alias_cannot_escape(self):
        self.assertIn('تحتاج خدمة', go('ق=اقرأ\nدالة ف()\nأرجع ق("x")\nنهاية\nف()')[0])
    def test_caller_must_declare(self):
        self.assertIn('تحتاج: ملفات', go(self.prog + 'دالة ف()\nأرجع عد("x")\nنهاية\nف()')[0])
    def test_fake(self):
        src = self.prog + 'اطبع "لا يظهر"\nاختبار "يعد"\nبديل اقرأ(م)\nأرجع ["أ"، "ب"]\nنهاية\nتأكد عد("x") == 2\nنهاية'
        self.assertEqual(self.mode(src, 'اختبر'), (True, '✓ يعد\nنجح 1 من 1'))
        self.assertEqual(go(src), ['لا يظهر'])
    def test_no_real_service_in_tests(self):
        ok, out = self.mode(self.prog + 'اختبار "ت"\nتأكد عد("x") == 0\nنهاية', 'اختبر')
        self.assertFalse(ok); self.assertIn('دون بديل', out)
    def test_failure_and_restore(self):
        src = 'اختبار "أ"\nبديل عشوائي(أ، ب)\nأرجع 7\nنهاية\nتأكد عشوائي(1،9) == 3\nنهاية\nاختبار "ب"\nتأكد عشوائي(1،9) > 0\nنهاية'
        ok, out = self.mode(src, 'اختبر')
        self.assertIn('المتوقع 3، والناتج 7', out); self.assertIn('دون بديل', out); self.assertIn('نجح 0 من 2', out)
    def test_check(self):
        ok, out = self.mode('دالة ف()\nأرجع عشوائي(1،2) + مجهول\nنهاية', 'افحص')
        self.assertFalse(ok); self.assertIn('«عشوائية»', out); self.assertIn('مجهول', out)
        self.assertEqual(self.mode(self.prog, 'افحص'), (True, 'لا مشاكل'))

unittest.main()
