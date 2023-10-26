from django.db.models import Value
from django.db.models.functions import Concat, ConcatPair


class ConcatWSPair(ConcatPair):
    function = "Concat_ws"


class ConcatWS(Concat):
    def __init__(self, *expressions, sep=" ", **extra):
        if len(expressions) < 2:
            raise ValueError("Concat_ws must take at least two expressions")
        paired = ConcatWSPair(Value(sep), *expressions)
        super(Concat, self).__init__(paired, **extra)
