"""Compara os registradores, a memória e os arquivos do fim do programa com o que o cabeçalho pede."""

import re
from dataclasses import dataclass

TAMANHOS = {"db": 1, "dw": 2, "dd": 4, "dq": 8}
ITEM = re.compile(r'"([^"]*)"|\'([^\']*)\'|([^,\s]+)')


def _partes_de_registradores():
    """Nome de cada registrador ou pedaço dele: (registrador inteiro, quantos bits, a partir de qual)."""
    partes = {}
    for letra in "abcd":
        inteiro = f"r{letra}x"
        partes |= {inteiro: (inteiro, 64, 0), f"e{letra}x": (inteiro, 32, 0), f"{letra}x": (inteiro, 16, 0)}
        partes |= {f"{letra}l": (inteiro, 8, 0), f"{letra}h": (inteiro, 8, 8)}
    for nome in ("si", "di", "bp", "sp"):
        inteiro = f"r{nome}"
        partes |= {inteiro: (inteiro, 64, 0), f"e{nome}": (inteiro, 32, 0), nome: (inteiro, 16, 0)}
        partes[f"{nome}l"] = inteiro, 8, 0
    for numero in range(8, 16):
        inteiro = f"r{numero}"
        partes |= {inteiro: (inteiro, 64, 0), f"{inteiro}d": (inteiro, 32, 0), f"{inteiro}w": (inteiro, 16, 0)}
        partes[f"{inteiro}b"] = inteiro, 8, 0
    return partes


PARTES = _partes_de_registradores()


@dataclass
class Valor:
    nome: str
    esperado: str
    obtido: str
    certo: bool


def ler_parte(registradores, nome):
    inteiro, bits, desde = PARTES[nome]
    return registradores[inteiro] >> desde & (1 << bits) - 1, bits


def com_sinal(valor, bits):
    return valor - (1 << bits) if valor >> (bits - 1) else valor


def nome_do_endereco(valor, simbolos):
    """O nome que o aluno deu a este endereço, se houver."""
    return next((n for n, e in simbolos.items() if e == valor and not n.startswith(("_", ".")) and n != "fim"), None)


def conferir(exercicio, relatorio, simbolos):
    if "chegou" not in relatorio:
        return []
    conferidos = []
    for nome, esperado in exercicio.registradores_esperados:
        valor, bits = ler_parte(relatorio["registradores"], nome)
        certo = valor == int(esperado, 0) & (1 << bits) - 1
        obtido = esperado if certo else _como(esperado, valor, bits)
        if not certo and (rotulo := nome_do_endereco(valor, simbolos)):
            obtido += f" (o endereço de {rotulo})"
        conferidos.append(Valor(nome, esperado, obtido, certo))
    for nome, tipo, itens in exercicio.memoria_esperada:
        esperado = _em_bytes(tipo, itens)
        obtido = relatorio["memoria"].get(simbolos.get(nome), b"")
        certo = obtido == esperado
        conferidos.append(Valor(nome, itens, itens if certo else _escrever(tipo, itens, obtido), certo))
    return conferidos


def conferir_arquivo(nome, esperado, obtido):
    if obtido is None:
        return Valor(f"arquivo {nome}", _em_uma_linha(esperado), "não foi criado", False)
    return Valor(f"arquivo {nome}", _em_uma_linha(esperado), _em_uma_linha(obtido), esperado == obtido)


def lugares(exercicio, simbolos):
    """O endereço e o tamanho do que ler da memória no fim."""
    pedidos = [(nome, len(_em_bytes(tipo, itens))) for nome, tipo, itens in exercicio.memoria_esperada]
    return [(simbolos[nome], tamanho) for nome, tamanho in pedidos if nome in simbolos]


def _como(modelo, valor, bits):
    """Escreve o valor do mesmo jeito que o esperado: em hexadecimal, com sinal ou sem."""
    if modelo.startswith("0x"):
        return f"0x{valor:x}"
    if modelo.startswith("0b"):
        return f"0b{valor:0{len(modelo) - 2}b}"
    # Perto do limite, quase sempre é um negativo, e não um número enorme.
    assinado = com_sinal(valor, bits)
    return str(assinado if modelo.startswith("-") or -(1 << 31) <= assinado < 0 and bits == 64 else valor)


def _itens(texto):
    """Os de "ANA", 0, -5: um texto vira bytes, e um número continua número."""
    for m in ITEM.finditer(texto):
        yield (m[1] or m[2] or "").encode() if m[3] is None else int(m[3], 0)


def _em_bytes(tipo, texto):
    tamanho = TAMANHOS[tipo]
    pronto = b""
    for item in _itens(texto):
        pronto += item if isinstance(item, bytes) else (item & (1 << 8 * tamanho) - 1).to_bytes(tamanho, "little")
    return pronto


def _escrever(tipo, modelo, conteudo):
    if not conteudo:
        return "(não achei na memória)"
    if '"' in modelo or "'" in modelo:
        # Como no NASM: o que é letra vai entre aspas, e o resto, como número.
        partes = re.findall(rb"[ !#-~]+|[^ !#-~]", conteudo)
        return ", ".join(f'"{p.decode()}"' if 32 <= p[0] < 127 and p != b'"' else str(p[0]) for p in partes)
    tamanho = TAMANHOS[tipo]
    numeros = [int.from_bytes(conteudo[i : i + tamanho], "little") for i in range(0, len(conteudo), tamanho)]
    if "-" in modelo:
        numeros = [com_sinal(numero, 8 * tamanho) for numero in numeros]
    return ", ".join(map(str, numeros))


def _em_uma_linha(texto):
    return '"' + texto.removesuffix("\n").replace("\n", "\\n") + '"' if texto else "(vazio)"
