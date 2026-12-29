"""Colore os exemplos de código da teoria, como um editor faria."""

import re

from terminal import amarelo, ciano, magenta, verde
from valores import PARTES

# A ordem importa: dentro de um texto ou de um comentário, nada mais é colorido.
CODIGO = re.compile(
    r"""
    (?P<comentario>;.*|//.*)
    |(?P<texto>"[^"]*"|'[^']*')
    |(?P<rotulo>^\s*[.\w]+:)
    |(?P<palavra>(?<![\w.])(?:adc|add|and|call|cmov\w+|cmp|cqo|dec|div|global|extern|idiv|imul|inc|int|ja|jae|jb|jbe|je|jg
        |jge|jl|jle|jmp|jne|jnz|js|jns|jz|lea|leave|loop|mov|movsx|movsxd|movzx|mul|neg|not|or|pop|push|rep|ret|rol
        |ror|sar|section|set\w{1,2}|shl|shr|sub|syscall|test|xchg|xor|db|dw|dd|dq|equ|resb|resw|resd|resq|times)(?![\w.]))
    |(?P<tamanho>\b(?:byte|word|dword|qword)\b)
    |(?P<registrador>\b(?:"""
    + "|".join(sorted(PARTES, key=len, reverse=True))
    + r""")\b)
    |(?P<numero>(?<![\w.])-?\d\w*)
    """,
    re.VERBOSE,
)
CORES = {
    "comentario": verde,
    "texto": amarelo,
    "rotulo": str,
    "palavra": magenta,
    "tamanho": magenta,
    "registrador": ciano,
    "numero": amarelo,
}


def colorir(codigo):
    return CODIGO.sub(lambda parte: CORES[parte.lastgroup](parte[0]), codigo)
