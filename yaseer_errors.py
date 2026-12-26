class خطأ(Exception):
    """خطأ يظهر للمستخدم برسالة عربية."""
    def __init__(self, msg, line=None):
        super().__init__(msg); self.line = line
