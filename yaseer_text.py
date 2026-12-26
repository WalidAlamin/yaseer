"""تشكيل النصوص العربية، بنماذج text2tashkeel (رخصة Apache-2.0) التي تعمل دون إنترنت."""
import re, sys
from yaseer_errors import خطأ

# اختير هذا المزيج بعد تجربة محدودة على جمل قصيرة
MODEL = 'rawi-v2-int8+rawi-int8'
MARKS = re.compile('[\u064b-\u0652\u0670]')
WORD = re.compile('[\u0621-\u065f\u0670\u0671]+')
_model = None

def model():
    global _model
    if _model is None:
        if sys.platform == 'emscripten':
            raise خطأ('«شكّل» لا تعمل في محرر الويب بعد؛ شغّلها على الحاسوب')
        try: from text2tashkeel import Diacritizer
        except ImportError: raise خطأ('التشكيل يحتاج: pip install text2tashkeel')
        _model = Diacritizer(MODEL)
    return _model

def keep_manual(original, result):
    """كل كلمة شكّلها الكاتب بيده تبقى كما كتبها"""
    before, after = WORD.findall(original), WORD.findall(result)
    if len(before) != len(after): return result
    pairs = iter(zip(before, after))
    def pick(_):
        mine, theirs = next(pairs)
        return mine if MARKS.search(mine) else theirs
    return WORD.sub(pick, result)

def diacritize(text):
    if not isinstance(text, str): raise خطأ('«شكّل» تحتاج نصاً')
    if not WORD.search(text): return text
    return keep_manual(text, model()(text))
