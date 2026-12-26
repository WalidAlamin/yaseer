"""رسائل الخطأ: ماذا حدث، وكيف تصلحه."""
import difflib, re
from yaseer_errors import خطأ

TYPES = {'int': 'عدد', 'float': 'عدد', 'complex': 'عدد مركب', 'str': 'نص', 'list': 'قائمة',
         'dict': 'قاموس', 'function': 'دالة', 'builtin_function_or_method': 'دالة',
         'NoneType': 'لا شيء', 'bool': 'قيمة منطقية', 'Database': 'قاعدة بيانات'}

def kind(name): return TYPES.get(name, 'قيمة')
def plain(name): return name.split('.')[-1].removeprefix('u_')

def type_error(text):
    if m := re.match(r"(\S+)\(\) missing (\d+) required", text):
        return f'الدالة «{plain(m[1])}» تحتاج قيماً أكثر (ينقصها {m[2]})'
    if m := re.match(r"(\S+)\(\) takes .*? (\d+) (?:was|were) given", text):
        return f'الدالة «{plain(m[1])}» استلمت قيماً أكثر من اللازم ({m[2]})'
    if m := re.match(r"(\S+) expected (?:at least |at most )?\d+ arguments?, got (\d+)", text):
        return f'عدد القيم المعطاة للدالة «{plain(m[1])}» غير صحيح ({m[2]})'
    if m := re.match(r"'(\w+)' object is not callable", text):
        return f'هذا {kind(m[1])} وليس دالة، فلا تضع بعده قوسين'
    if m := re.match(r"object of type '(\w+)' has no len", text):
        return f'«طول» تعمل على النصوص والقوائم، لا على {kind(m[1])}'
    if m := re.match(r"'(\w+)' object is not iterable", text):
        return f'«لكل» تحتاج قائمة أو نصاً، وهذا {kind(m[1])}. للأعداد استخدم «مدى(١، ١٠)» أو «كرر»'
    if m := re.match(r"'(\w+)' object is not subscriptable", text):
        return f'لا يمكن أخذ عنصر بالأقواس [ ] من {kind(m[1])}'
    if m := re.search(r"'([<>]=?)' not supported between instances of '(\w+)' and '(\w+)'", text):
        return f'لا يمكن المقارنة بـ {m[1]} بين {kind(m[2])} و{kind(m[3])}'
    if m := re.search(r"unsupported operand type\(s\) for (\S+?): '(\w+)' and '(\w+)'", text):
        return f'لا تصلح العملية {m[1]} بين {kind(m[2])} و{kind(m[3])}'
    if 'concatenate' in text:
        return 'لا يمكن جمع نص أو قائمة مع نوع آخر. حوّل العدد بـ «نص(س)»، أو افصل بفاصلة: اطبع "الناتج"، س'
    if m := re.search(r"must be (?:a )?real number, not (\w+)", text):
        return f'هذه الدالة تحتاج عدداً، وأعطيتها {kind(m[1])}'
    return 'نوع القيمة غير مناسب لهذه العملية'

def explain(e, names=()):
    """يعيد (الرسالة، رقم السطر إن عُرف)"""
    if isinstance(e, خطأ): return str(e), e.line
    if isinstance(e, SyntaxError): return 'تركيب غير صحيح (ربما «أرجع» خارج دالة)', e.lineno
    if isinstance(e, UnboundLocalError):
        name = plain(str(e).split("'")[1])
        return (f'المتغير «{name}» يُغيَّر داخل الدالة قبل أن تعطيه قيمة فيها. '
                'مرّره للدالة كقيمة، ثم أرجع الناتج'), None
    if isinstance(e, NameError):
        name = plain(str(e).split("'")[1])
        close = difflib.get_close_matches(name, names, 1, 0.6)
        hint = f'. هل تقصد «{close[0]}»؟' if close else '. أعطه قيمة قبل استخدامه'
        return f'اسم غير معروف: «{name}»{hint}', None
    if isinstance(e, KeyError): return f'المفتاح «{e.args[0]}» غير موجود في القاموس. تحقق بـ «يحتوي»', None
    if isinstance(e, TypeError): return type_error(str(e)), None
    if isinstance(e, ValueError): return 'قيمة خارج مجال الدالة (مثل جذر أو لوغاريتم عدد سالب)', None
    table = {ZeroDivisionError: 'لا يمكن القسمة على صفر',
             IndexError: 'الموضع أكبر من عدد العناصر. تحقق بـ «طول»، والترقيم يبدأ من ١',
             RecursionError: 'الدالة تستدعي نفسها بلا توقف. أضف شرطاً يوقفها',
             MemoryError: 'القيمة أكبر من اللازم', OverflowError: 'القيمة أكبر من اللازم',
             EOFError: 'أُوقف البرنامج', KeyboardInterrupt: 'أُوقف البرنامج'}
    return table.get(type(e), 'تعذر تنفيذ البرنامج'), None
