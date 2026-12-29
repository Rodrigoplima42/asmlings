"""Monta, liga e roda os exercícios em uma pasta temporária."""

import os
import re
import select
import signal
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path

import queda
import valores

LIMITE_FERRAMENTAS = 60  # segundos
LIMITE_PROGRAMA = 2
LIMITE_SAIDA = 50_000  # bytes

MONTAR = [
    "nasm", "-f", "elf64", "-g", "-F", "dwarf",
    # O NASM 3 conhece instruções que quase nenhum processador tem ainda: com elas, um erro como
    # "add rax, rbx, rcx" passaria. E ele avisa quando o arquivo não diz default abs, que é o normal.
    "--before", "cpu x64", "--before", "default abs",
    # Um aviso quase sempre é um erro de verdade, como syscal no lugar de syscall.
    "-Werror",
]  # fmt: skip
LIGAR_SOZINHO = ["ld", "-z", "noexecstack"]
LIGAR_COM_C = ["gcc", "-no-pie", "-z", "noexecstack"]
COMPILAR_C = ["gcc", "-std=gnu17", "-O1", "-fno-pie", "-Wall", "-c"]

DIAGNOSTICO = re.compile(r"^.+?:(\d+): (?:error|warning|fatal): (.*?)(?: \[-w\+(?:error=)?([a-z0-9-]+)\])?$")
NAO_DEFINIDO = re.compile(r"undefined (?:reference to|symbol:?) [`'](.+?)'")
LINHA_DO_LIGADOR = re.compile(r"\.asm:(\d+)")
SECAO_DO_ALUNO = re.compile(r"^ \.text\S*\s+0x([0-9a-f]+)\s+0x([0-9a-f]+) \S*exercicio\.o$", re.MULTILINE)
LINHA_DO_DWARF = re.compile(r"^\S+\s+(\d+)\s+0x([0-9a-f]+)")

# Instruções em que o tamanho vem do registrador. Só com um endereço e um número, não há de onde tirar.
SEM_REGISTRADOR = re.compile(
    r"^(?:\w+:)?\s*(mov|add|sub|cmp|and|or|xor|test|inc|dec|neg|not|mul|imul|div|idiv|shl|shr|sar|push|pop)"
    r"\s+(\[[^\]]*\])\s*(?:,\s*(.+))?$",
    re.IGNORECASE,
)
MUL_COM_DOIS = re.compile(r"^(?:\w+:)?\s*(?:mul|div|idiv)\s[^,]*,", re.IGNORECASE)
REGISTRADOR = re.compile(r"^(?:[re]?[abcd]x|[abcd][lh]|[re]?(?:si|di|bp|sp)|(?:si|di|bp|sp)l|r\d+[dwb]?)$", re.IGNORECASE)


class Situacao(Enum):
    PASSOU = auto()
    NAO_MONTA = auto()
    CAIU = auto()  # o sistema ou o vigia derrubou o programa
    NAO_CHEGOU = auto()  # terminou sem passar pelo rótulo fim
    VALOR_ERRADO = auto()  # um registrador, a memória ou um arquivo não ficou como devia
    SAIDA_DIFERENTE = auto()
    CODIGO_DIFERENTE = auto()
    NAO_TERMINA = auto()


@dataclass
class Erro:
    """Um problema em um ponto do exercício. A linha é 0 quando não é de nenhuma específica."""

    mensagem: str
    linha: int = 0
    trecho: str = ""
    codigo: str = ""  # o nome do aviso do NASM ou o tipo de queda


@dataclass
class Resultado:
    situacao: Situacao
    saida: str = ""
    esperada: str = ""
    erros: list = field(default_factory=list)
    valores: list = field(default_factory=list)  # o que foi conferido no fim
    codigo: int = 0
    codigo_esperado: int = 0

    @property
    def passou(self):
        return self.situacao is Situacao.PASSOU

    @property
    def erro(self):
        """O primeiro. Os seguintes, em geral, são consequência dele."""
        return self.erros[0] if self.erros else None


@dataclass
class Montado:
    """O programa pronto, e onde está cada coisa dentro dele."""

    programa: Path
    texto: list  # as faixas de endereços do código do aluno
    simbolos: dict  # nome: endereço
    linhas: dict  # endereço de cada instrução: linha do arquivo
    fonte: list  # as linhas do arquivo

    def linha_de(self, endereco):
        """A linha da instrução que começa aqui, ou que tem este endereço no meio."""
        antes = [e for e in self.linhas if e <= endereco]
        return self.linhas[max(antes)] if antes and self.no_texto(endereco) else 0

    def no_texto(self, endereco):
        return any(inicio <= endereco < fim for inicio, fim in self.texto)

    def trecho(self, linha):
        return self.fonte[linha - 1] if 1 <= linha <= len(self.fonte) else ""


@dataclass
class Passo:
    linha: int
    trecho: str
    mudou: dict | None  # registrador e valor, ou None se foi a última, e não se sabe
    flags: int
    saltou: bool


def avaliar(exercicio, fonte):
    """A fonte é o arquivo do aluno, o original ou a solução do exercício."""
    with tempfile.TemporaryDirectory(prefix="asmlings-") as pasta:
        montado = _montar(exercicio, fonte, Path(pasta))
        if isinstance(montado, list):
            return Resultado(Situacao.NAO_MONTA, erros=montado)
        saida, relatorio, trabalho = _rodar(exercicio, montado, Path(pasta), "rodar")
        saida = _normalizar(saida)

        if "tempo" in relatorio:
            linha = montado.linha_de(relatorio["registradores"]["rip"]) if "registradores" in relatorio else 0
            erros = [Erro("era aqui que ele estava quando o tempo acabou", linha, montado.trecho(linha))] if linha else []
            return Resultado(Situacao.NAO_TERMINA, saida, erros=erros)
        if caiu := queda.ler(relatorio, montado):
            codigo, mensagem, linha = caiu
            if not linha:
                linha = _ultima_linha(exercicio, montado, Path(pasta))
            return Resultado(Situacao.CAIU, saida, erros=[Erro(mensagem, linha, montado.trecho(linha), codigo)])

        conferidos = valores.conferir(exercicio, relatorio, montado.simbolos)
        for nome, texto in exercicio.arquivos_esperados.items():
            achado = trabalho / nome
            obtido = achado.read_text(encoding="utf-8", errors="replace") if achado.exists() else None
            conferidos.append(valores.conferir_arquivo(nome, texto, obtido))

    pronto = Resultado(Situacao.PASSOU, saida, valores=conferidos, codigo=relatorio.get("codigo", 0))
    pronto.codigo_esperado = exercicio.codigo_esperado
    if (exercicio.registradores_esperados or exercicio.memoria_esperada) and "chegou" not in relatorio:
        pronto.situacao = Situacao.NAO_CHEGOU
    elif not all(valor.certo for valor in conferidos):
        pronto.situacao = Situacao.VALOR_ERRADO
    elif exercicio.saida_esperada is not None and _normalizar(exercicio.saida_esperada) != saida:
        pronto.situacao = Situacao.SAIDA_DIFERENTE
        pronto.esperada = _normalizar(exercicio.saida_esperada)
    elif pronto.codigo != pronto.codigo_esperado:
        pronto.situacao = Situacao.CODIGO_DIFERENTE
    return pronto


def passo_a_passo(exercicio, fonte):
    """Cada instrução executada e o que ela mudou, os nomes dos endereços e se o vigia desistiu antes do
    fim. Sem nenhuma instrução se o arquivo não monta."""
    with tempfile.TemporaryDirectory(prefix="asmlings-") as pasta:
        montado = _montar(exercicio, fonte, Path(pasta))
        if isinstance(montado, list):
            return [], {}, False
        _, relatorio, _ = _rodar(exercicio, montado, Path(pasta), "passos")
    seguinte = dict(zip(sorted(montado.linhas), sorted(montado.linhas)[1:]))
    passos = []
    for antes, depois in zip(relatorio["passos"], relatorio["passos"][1:] + [None]):
        if antes["rip"] not in montado.linhas:
            continue  # estava em uma função do C
        linha = montado.linhas[antes["rip"]]
        mudou = {nome: valor for nome, valor in depois.items() if nome not in ("rip", "eflags")} if depois else None
        saltou = depois is not None and depois["rip"] != seguinte.get(antes["rip"], depois["rip"])
        flags = depois["eflags"] if depois else 0
        passos.append(Passo(linha, montado.trecho(linha), mudou, flags, saltou))
    return passos, montado.simbolos, "muitos" in relatorio


def bytes_das_linhas(fonte):
    """[(bytes, linha do arquivo), ...] para tudo o que virou byte, ou vazio se o arquivo não monta."""
    comando = [*MONTAR, "-l", "/dev/stdout", "-o", "/dev/null", fonte]
    feito = subprocess.run(comando, capture_output=True, text=True, errors="replace", timeout=LIMITE_FERRAMENTAS)
    if feito.returncode != 0:
        return []
    linhas = fonte.read_text(encoding="utf-8", errors="replace").splitlines()
    achados = {}
    for linha in feito.stdout.splitlines():
        if m := re.match(r"^\s*(\d+) [0-9A-F]{8} ([0-9A-F()\[\]<>]+)", linha):
            achados[int(m[1])] = achados.get(int(m[1]), "") + re.sub(r"[^0-9A-F]", "", m[2])
    return [(texto, linhas[numero - 1]) for numero, texto in achados.items() if numero <= len(linhas)]


def fazer_programa(exercicio, destino):
    """Deixa em destino o programa do aluno pronto para usar, fora do vigia."""
    with tempfile.TemporaryDirectory(prefix="asmlings-") as pasta:
        montado = _montar(exercicio, exercicio.arquivo, Path(pasta))
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.unlink(missing_ok=True)
        destino.write_bytes(montado.programa.read_bytes())
        destino.chmod(0o755)


def _montar(exercicio, fonte, pasta):
    """O programa montado, ou a lista de erros."""
    linhas = fonte.read_text(encoding="utf-8", errors="replace").splitlines()
    objeto, programa, mapa = pasta / "exercicio.o", pasta / "programa", pasta / "mapa"
    feito = _ferramenta([*MONTAR, fonte, "-o", objeto])
    if feito.returncode != 0:
        return _ler_erros(feito.stderr, linhas)
    if erros := _aceitos_demais(linhas):
        return erros

    objetos = [objeto]
    if exercicio.codigo_c:
        teste = pasta / "teste.c"
        teste.write_text(exercicio.codigo_c, encoding="utf-8")
        objetos.append(pasta / "teste.o")
        _ferramenta([*COMPILAR_C, teste, "-o", objetos[-1]])
    com_c = exercicio.codigo_c or any(re.match(r"\s*global\s+main\b", linha) for linha in linhas)
    ligar = [*LIGAR_COM_C, f"-Wl,-Map={mapa}"] if com_c else [*LIGAR_SOZINHO, f"-Map={mapa}"]
    feito = _ferramenta([*ligar, *objetos, "-o", programa])
    if feito.returncode != 0 or "cannot find entry symbol" in feito.stderr:
        return _ler_erros_do_ligador(feito.stderr, linhas)

    texto = [(int(i, 16), int(i, 16) + int(t, 16)) for i, t in SECAO_DO_ALUNO.findall(mapa.read_text(errors="replace"))]
    simbolos = {}
    for linha in _ferramenta(["nm", programa]).stdout.splitlines():
        partes = linha.split()
        if len(partes) == 3:
            simbolos[partes[2]] = int(partes[0], 16)
    enderecos = {}
    for linha in _ferramenta(["objdump", "--dwarf=decodedline", programa]).stdout.splitlines():
        if m := LINHA_DO_DWARF.match(linha):
            endereco = int(m[2], 16)
            if any(inicio <= endereco < fim for inicio, fim in texto):
                enderecos.setdefault(endereco, int(m[1]))
    return Montado(programa, texto, simbolos, enderecos, linhas)


def _ferramenta(comando):
    # Mensagens em inglês, para o explicador reconhecê-las.
    ambiente = {**os.environ, "LC_ALL": "C.UTF-8", "LANGUAGE": ""}
    return subprocess.run(
        comando, capture_output=True, text=True, errors="replace", env=ambiente, timeout=LIMITE_FERRAMENTAS
    )


def _ler_erros(saida, linhas):
    erros = []
    for linha in saida.splitlines():
        if m := DIAGNOSTICO.match(linha):
            numero = int(m[1])
            trecho = linhas[numero - 1] if numero <= len(linhas) else ""
            erros.append(Erro(m[2], numero, trecho, m[3] or ""))
    return erros or [Erro(saida.strip())]


def _ler_erros_do_ligador(saida, linhas):
    if "cannot find entry symbol" in saida:
        return [Erro("cannot find entry symbol _start")]
    erros = []
    for linha in saida.splitlines():
        if m := NAO_DEFINIDO.search(linha):
            # Sem o número da linha, vale a primeira que usa o nome.
            onde = LINHA_DO_LIGADOR.search(linha)
            uso = re.compile(rf"\b{re.escape(m[1])}\b")
            usos = (n for n, texto in enumerate(linhas, 1) if uso.search(_sem_comentario(texto)) and "extern" not in texto)
            numero = int(onde[1]) if onde else next(usos, 0)
            erros.append(Erro(f"undefined reference to '{m[1]}'", numero, linhas[numero - 1] if numero else ""))
    return erros or [Erro(saida.strip())]


def _aceitos_demais(linhas):
    """O que o NASM 3 aceita sem avisar e o 2 recusa. Aqui também não passa: "mov [x], 5" grava um byte
    só, e "mul rbx, rcx" vira um imul escondido."""
    erros = []
    for numero, linha in enumerate(linhas, 1):
        codigo = _sem_comentario(linha).strip()
        if MUL_COM_DOIS.match(codigo):
            erros.append(Erro("invalid combination of opcode and operands", numero, linha))
        m = SEM_REGISTRADOR.match(codigo)
        if m and not (m[3] and (REGISTRADOR.match(m[3].strip()) and m[1].lower() not in ("shl", "shr", "sar"))):
            erros.append(Erro("operation size not specified", numero, linha))
    return erros


def _sem_comentario(linha):
    return re.sub(r"""("[^"]*"|'[^']*')|;.*""", lambda m: m[1] or "", linha)


def _rodar(exercicio, montado, pasta, modo):
    """Devolve a saída, o que o vigia viu e a pasta em que o programa rodou."""
    trabalho = pasta / modo / "trabalho"  # o nome aparece no convite do mini shell
    trabalho.mkdir(parents=True)
    for nome, texto in exercicio.arquivos.items():
        (trabalho / nome).write_text(texto, encoding="utf-8")

    relatorio = pasta / f"relatorio-{modo}"
    faixas = ",".join(f"{inicio:x}-{fim:x}" for inicio, fim in montado.texto) or "-"
    entradas = [e for nome, e in montado.simbolos.items() if montado.no_texto(e) and _e_global(nome, montado)]
    memoria = valores.lugares(exercicio, montado.simbolos)
    comando = [
        exercicio.raiz / ".cache" / "vigia", relatorio, modo, str(LIMITE_PROGRAMA), faixas,
        f"{montado.simbolos.get('fim', 0):x}", ",".join(f"{e:x}" for e in entradas) or "-",
        ",".join(f"{endereco:x}:{tamanho:x}" for endereco, tamanho in memoria) or "-",
        montado.programa, *exercicio.argumentos,
    ]  # fmt: skip
    processo = subprocess.Popen(
        comando,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        cwd=trabalho,
        env={**os.environ, "LC_ALL": "C.UTF-8", "LANGUAGE": ""},
    )
    with processo:
        saida = _conversar(processo, exercicio.entrada)
    return saida, _ler_relatorio(relatorio), trabalho


def _conversar(processo, entrada):
    try:
        processo.stdin.write(entrada.encode())
        processo.stdin.close()
    except BrokenPipeError:
        pass  # terminou sem ler o que tinha para ler, e tudo bem

    saida = b""
    prazo = time.monotonic() + LIMITE_PROGRAMA + 3  # o vigia tem o limite dele, e este é só por garantia
    try:
        while True:
            pronto, _, _ = select.select([processo.stdout], [], [], max(0, prazo - time.monotonic()))
            pedaco = os.read(processo.stdout.fileno(), 65536) if pronto else b""
            if not pedaco:
                break
            if len(saida) <= LIMITE_SAIDA:
                saida += pedaco
                if len(saida) > LIMITE_SAIDA:
                    processo.send_signal(signal.SIGALRM)  # para o vigia, é como se o tempo acabasse
        processo.wait(max(0.5, prazo - time.monotonic()))
    except subprocess.TimeoutExpired:
        pass
    finally:
        processo.kill()  # não faz nada se já terminou
    return saida.decode(errors="replace")


def _e_global(nome, montado):
    return any(re.match(rf"\s*global\s+(?:.*,\s*)?{re.escape(nome)}\b", linha) for linha in montado.fonte)


def _ler_relatorio(arquivo):
    lido = {"passos": [], "memoria": {}}
    if not arquivo.exists():
        return lido
    for linha in arquivo.read_text().splitlines():
        nome, _, resto = linha.partition(" ")
        match nome:
            case "registradores":
                lido[nome] = _pares(resto)
            case "passo":
                rip, _, mudou = resto.partition(" ")
                lido["passos"].append({"rip": int(rip, 16), **_pares(mudou)})
            case "memoria":
                endereco, _, conteudo = resto.partition(" ")
                lido["memoria"][int(endereco, 16)] = bytes.fromhex(conteudo)
            case "pilha":
                lido["pilha"] = [int(valor, 16) for valor in resto.split()]
            case "codigo":
                lido["codigo"] = int(resto)
            case _:
                lido[nome] = resto
    return lido


def _pares(texto):
    return {nome: int(valor, 16) for nome, valor in (par.split("=") for par in texto.split())}


def _ultima_linha(exercicio, montado, pasta):
    """Quando o programa salta para longe do código, a instrução culpada é a última que rodou dentro dele."""
    _, relatorio, _ = _rodar(exercicio, montado, pasta, "passos")
    dentro = [passo["rip"] for passo in relatorio["passos"] if passo["rip"] in montado.linhas]
    return montado.linhas[dentro[-1]] if dentro else 0


def _normalizar(texto):
    """Ignora espaços no fim das linhas e linhas em branco no fim do texto."""
    return "\n".join(linha.rstrip() for linha in texto.split("\n")).rstrip()
