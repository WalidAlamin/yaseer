"""الخدمات المعلنة: الدالة لا تلمس العالم الخارجي إلا بما أعلنت أنها تحتاجه،
ويمكن للاختبار أن يضع بديلاً مكان أي خدمة."""
import functools
from yaseer_errors import خطأ

SERVICES = {
    'ملفات': ['اقرأ', 'بصمة_ملف'],
    'إدخال': ['اسأل'],
    'عشوائية': ['عشوائي'],
    'بيانات': ['قاعدة', 'أنشئ_جدول', 'أدرج', 'اختر', 'حدث', 'احذف', 'استعلم'],
}
OWNER = {name: service for service, names in SERVICES.items() for name in names}

class Effects:
    def __init__(self):
        self.current = None      # None: البرنامج الرئيسي، وله كل الخدمات
        self.testing = False
        self.tests = []          # (الاسم، الدالة)

    def guard(self, name, f):
        service = OWNER[name]
        def call(*args):
            if self.current is not None and service not in self.current:
                raise خطأ(f'«{name}» تحتاج خدمة «{service}». أضف «يحتاج {service}» إلى الدالة')
            return f(*args)
        return call

    def needs(self, *services):
        needed = set(services)
        def wrap(f):
            @functools.wraps(f)
            def call(*args):
                before = self.current
                if before is not None and not needed <= before:
                    missing = '، '.join(sorted(needed - before))
                    name = f.__name__.removeprefix('u_')
                    raise خطأ(f'«{name}» تحتاج: {missing}. أضف ذلك بعد «يحتاج» في الدالة التي تستدعيها')
                self.current = needed
                try: return f(*args)
                finally: self.current = before
            return call
        return wrap

    def test(self, name):
        return lambda f: self.tests.append((name, f))

    def run_tests(self, env, report):
        """يعيد عدد الاختبارات الفاشلة. لا خدمة حقيقية داخل الاختبار، إلا قاعدة في الذاكرة"""
        failed = 0
        for name, f in self.tests:
            saved = dict(env)
            for builtin, service in OWNER.items():
                if service != 'بيانات':
                    env['u_' + builtin] = self.missing_fake(builtin)
            self.current = None      # البدائل تحمي من الخدمات الحقيقية
            try: f(); report(name, None)
            except Exception as e: failed += 1; report(name, e)
            finally: env.clear(); env.update(saved); self.current = set() if self.testing else None
        return failed

    def missing_fake(self, name):
        def call(*args):
            raise خطأ(f'الاختبار يستخدم «{name}» دون بديل. أضف: بديل {name}(...)')
        return call
