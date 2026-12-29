"""Tudo o que é impresso na tela."""

import re
import textwrap
from itertools import zip_longest
from pathlib import Path

from executor import Situacao
from explicador import explicar
from realce import colorir
from terminal import amarelo, apagado, ciano, negrito, verde, vermelho
from valores import com_sinal, nome_do_endereco

MAX_LINHAS_SEM_FIM = 8
LARGURA_BARRA = 30
LARGURA_TEXTO = 76
MAX_PASSOS_ANTES, MAX_PASSOS_DEPOIS = 40, 15
MAX_LINHAS_DE_BYTES = 70
FLAGS = {"ZF (zero)": 6, "SF (sinal)": 7, "CF (vai um)": 0, "OF (estouro)": 11}
BYTES_POR_LINHA = 10

TITULOS = {
    Situacao.NAO_MONTA: "O código ainda não virou programa",
    Situacao.CAIU: "Um erro derrubou o programa",
    Situacao.NAO_CHEGOU: "O programa terminou sem passar pelo fim:",
    Situacao.VALOR_ERRADO: "Roda, mas o resultado não é o esperado",
    Situacao.SAIDA_DIFERENTE: "Roda, mas a saída não é a esperada",
    Situacao.CODIGO_DIFERENTE: "Roda, mas não terminou como deveria",
    Situacao.NAO_TERMINA: "O programa não termina",
}


def cabecalho(curso, exercicio):
    feitos, total = curso.total_feitos, len(curso.exercicios)
    cheio = feitos * LARGURA_BARRA // total
    barra = verde("█" * cheio) + apagado("░" * (LARGURA_BARRA - cheio))
    print(f"{negrito('ASMLINGS')}  {barra}  {feitos}/{total}\n")
    print(negrito(f"Exercício {exercicio.numero}: {exercicio.titulo}"))
    print(ciano(caminho(exercicio.arquivo)) + "\n")


def resultado(r):
    saida = r.saida
    if r.situacao is Situacao.NAO_TERMINA:
        saida = "\n".join(saida.split("\n")[:MAX_LINHAS_SEM_FIM])
    _saida(saida)
    _valores(r.valores)

    if r.passou:
        print(verde(negrito("✓ Passou!")))
        return
    print(vermelho(negrito(f"✗ {TITULOS[r.situacao]}")))
    if r.erro:
        _erro(r.erro)
        if len(r.erros) > 1:
            resto = f"e mais {len(r.erros) - 1} erro(s) depois deste, que podem ser consequência dele"
            print(apagado(resto) + "\n")
    if r.situacao is Situacao.SAIDA_DIFERENTE:
        _primeira_diferenca(r.esperada, r.saida)
    if r.situacao is Situacao.CODIGO_DIFERENTE:
        print(f"  Ele terminou com o código {r.codigo}, e deveria ser {r.codigo_esperado}.")


def _erro(erro):
    print()
    if not erro.linha:
        print(erro.mensagem + "\n")
        return
    print(vermelho(f"linha {erro.linha}: ") + erro.mensagem)
    print(apagado(f"{erro.linha:5} | ") + erro.trecho.replace("\t", "    ") + "\n")


def _valores(valores):
    if not valores:
        return
    print(apagado("No fim do programa:"))
    largura = max(len(valor.nome) for valor in valores)
    for valor in valores:
        if valor.certo:
            print(verde(f"  ✓ {valor.nome:<{largura}} = {valor.obtido}"))
        else:
            print(vermelho(f"  ✗ {valor.nome:<{largura}} = {valor.obtido}") + f", e deveria ser {valor.esperado}")
    print()


def _saida(texto):
    if not texto.strip():
        return
    print(apagado("Saída do programa:"))
    for linha in texto.split("\n"):
        # Um programa com defeito pode escrever qualquer byte, até os que mudam a cor do terminal.
        print("  " + _visivel(linha))
    print()


def _visivel(linha):
    return "".join(letra if letra.isprintable() else "·" for letra in linha)


def _primeira_diferenca(esperada, obtida):
    pares = zip_longest(esperada.split("\n"), obtida.split("\n") if obtida else [])
    for numero, (a, b) in enumerate(pares, start=1):
        if a != b:
            print(f"  A primeira diferença está na linha {numero} da saída:")
            print("    esperado:", "(nada)" if a is None else f'"{a}"')
            print("    obtido:  ", "(nada)" if b is None else f'"{_visivel(b)}"')
            return


def dicas(exercicio, r, quantas):
    """O botão de dica: explica o erro atual e mostra as primeiras dicas do exercício."""
    print()
    if explicacao := explicar(r):
        print(amarelo(negrito("O que esse erro quer dizer")))
        _recuado("\n\n".join(textwrap.fill(" ".join(parte.split()), LARGURA_TEXTO) for parte in explicacao.split("\n\n")))
    total = len(exercicio.dicas)
    for numero, dica in enumerate(exercicio.dicas[: max(quantas, 0)], start=1):
        print(amarelo(negrito(f"Dica {numero} de {total}")))
        _recuado(dica)


def teoria(exercicio):
    """O botão de teoria: o que está por trás do exercício, sem entregar a resposta."""
    _com_titulo("Teoria: " + exercicio.teoria)


def introducao(curso, exercicio):
    """O começo de uma parte do curso. Aparece sozinha na primeira vez que o aluno chega lá."""
    _com_titulo(curso.introducao(exercicio))


def _com_titulo(texto):
    titulo, _, texto = texto.partition("\n")
    print(amarelo(negrito(titulo)) + "\n")
    for linha in texto.strip("\n").split("\n"):
        # Os exemplos de código são as linhas recuadas.
        print("  " + (colorir(linha) if linha.startswith("    ") else linha) if linha else "")


def passos(todos, simbolos, desistiu):
    """O programa em câmera lenta: cada instrução e o que ela mudou."""
    if not todos:
        print("O código ainda não virou programa, então não há passos para mostrar.")
        return
    print(amarelo(negrito(f"Passo a passo: {_quantos(len(todos))}")) + "\n")
    escondidos = len(todos) - MAX_PASSOS_ANTES - MAX_PASSOS_DEPOIS
    largura = min(38, max(len(_codigo(passo.trecho)) for passo in todos))
    for numero, passo in enumerate(todos):
        if escondidos > 0 and numero == MAX_PASSOS_ANTES:
            print(apagado(f"         ... e mais {_quantos(escondidos)} ..."))
        if escondidos <= 0 or numero < MAX_PASSOS_ANTES or numero >= len(todos) - MAX_PASSOS_DEPOIS:
            codigo = _codigo(passo.trecho)
            print(f"{apagado(f'{passo.linha:5} |')} {codigo:<{largura}}  {ciano(_mudanca(passo, codigo, simbolos))}".rstrip())
    if desistiu:
        print(amarelo("\nParei de acompanhar aqui. Se o número de voltas parece grande demais, há um laço que não termina."))
    print(apagado("\nÀ esquerda, a linha do arquivo. À direita, o que a instrução mudou."))


def _quantos(passos):
    return "1 instrução" if passos == 1 else f"{passos} instruções"


def _codigo(trecho):
    sem_comentario = re.sub(r"""("[^"]*"|'[^']*')|;.*""", lambda m: m[1] or "", trecho)
    return " ".join(re.sub(r"^\s*[\w.]+:", "", sem_comentario).split())


def _mudanca(passo, codigo, simbolos):
    instrucao = codigo.split()[0].lower() if codigo else ""
    if instrucao in ("cmp", "test"):
        ligadas = [nome for nome, bit in FLAGS.items() if passo.flags >> bit & 1]
        return "ligou " + ", ".join(ligadas) if ligadas else "nenhuma flag ligada"
    if instrucao.startswith("j") and instrucao != "jmp":
        return "saltou" if passo.saltou else "não saltou"
    if passo.mudou is None:
        return ""
    if not passo.mudou:
        return "nenhum registrador mudou" if "[" in codigo else "saltou" if instrucao == "jmp" else "nada mudou"
    return ", ".join(f"{nome} = {_valor(valor, simbolos, '0x' in codigo)}" for nome, valor in passo.mudou.items())


def _valor(valor, simbolos, em_hexadecimal=False):
    if nome := nome_do_endereco(valor, simbolos):
        return f"endereço de {nome}"
    assinado = com_sinal(valor, 64)
    return str(assinado) if abs(assinado) < 0x400000 and not em_hexadecimal else f"0x{valor:x}"


def bytes_das_linhas(linhas):
    """O que o processador recebe no lugar de cada linha."""
    if not linhas:
        print("O código ainda não virou programa, então não há bytes para mostrar.")
        return
    total = sum(len(texto) // 2 for texto, _ in linhas)
    print(amarelo(negrito(f"O que cada linha virou: {total} bytes")) + "\n")
    for texto, trecho in linhas[:MAX_LINHAS_DE_BYTES]:
        pares = [texto[i : i + 2].lower() for i in range(0, len(texto), 2)]
        mostrar = " ".join(pares[:BYTES_POR_LINHA]) + (" ..." if len(pares) > BYTES_POR_LINHA else "")
        print(f"  {apagado(f'{mostrar:<{BYTES_POR_LINHA * 3 + 3}}')} {' '.join(_sem_rotulo(trecho).split())}")
    if len(linhas) > MAX_LINHAS_DE_BYTES:
        print(apagado(f"  e mais {len(linhas) - MAX_LINHAS_DE_BYTES} linhas"))
    print(apagado("\nUm endereço ainda aparece como 00 00 00 00. Quem o preenche é o ld, no passo seguinte."))


def _sem_rotulo(trecho):
    return re.sub(r"""("[^"]*"|'[^']*')|;.*""", lambda m: m[1] or "", trecho)


def _recuado(texto):
    for linha in texto.split("\n"):
        print("  " + linha)
    print()


def solucao(exercicio):
    print(apagado(f"Compare com uma solução possível: {caminho(exercicio.solucao)}"))


def mapa(curso, atual):
    """Uma linha por tópico, para caber na tela."""
    print(negrito(f"Progresso: {curso.total_feitos}/{len(curso.exercicios)}") + "\n")
    for topico, grupo in curso.por_topico:
        marcas = "".join(amarelo("▶") if e == atual else _marca(curso, e) for e in grupo)
        print(f"  {topico:<24} {grupo[0].numero:3} a {grupo[-1].numero:<3}  {marcas}")
    print()


def lista(curso):
    for topico, grupo in curso.por_topico:
        print(negrito(topico))
        for e in grupo:
            print(f"  {_marca(curso, e)} {e.numero:3}  {e.titulo}")
    print(f"\nFeitos: {curso.total_feitos}/{len(curso.exercicios)}")


def _marca(curso, exercicio):
    return verde("✓") if curso.feito(exercicio) else apagado("·")


def fim():
    print(verde(negrito("Você terminou todos os exercícios. Parabéns!")))


def caminho(arquivo):
    """Relativo à pasta atual, se estiver dentro dela."""
    atual = Path.cwd()
    return str(arquivo.relative_to(atual) if arquivo.is_relative_to(atual) else arquivo)
