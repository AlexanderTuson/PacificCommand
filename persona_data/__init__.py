"""Culture banks and personas, one module per power.

Each module defines CULTURES (real material from one people) and PERSONAS
(recipes over three cultures). A root culture shared by several powers is
defined once, in the first power that needs it; the registry below merges
them all.
"""
from . import (calayan, banyumas, abra, malay, tayabas, marudu, kelabit,
               benguet, kelantan, ponorogo, kenyah, apayao, besuki)

MODULES = [calayan, banyumas, abra, malay, tayabas, marudu, kelabit,
           benguet, kelantan, ponorogo, kenyah, apayao, besuki]

CULTURES = {}
PERSONAS = {}
for _m in MODULES:
    for _k, _v in _m.CULTURES.items():
        if _k in CULTURES:
            raise ValueError(f'culture {_k} defined twice')
        CULTURES[_k] = _v
    for _k, _v in _m.PERSONAS.items():
        if _k in PERSONAS:
            raise ValueError(f'persona {_k} defined twice')
        PERSONAS[_k] = _v
