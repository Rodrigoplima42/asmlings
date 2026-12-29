"""Os exercícios, na ordem do curso, e o progresso do aluno."""

import re
from dataclasses import dataclass
from functools import cached_property
from itertools import groupby
from pathlib import Path

CODIGO = re.compile(r"; Código de saída esperado: (\d+)$")
ARQUIVO = re.compile(r"; O arquivo (\S+):$")
ARQUIVO_NO_FIM = re.compile(r"; O arquivo (\S+) no fim:$")


@dataclass(frozen=True)
class Exercicio:
    """O original, a solução, as dicas e a teoria ficam em conteudo/ e nunca mudam; o aluno edita a
    cópia que está em exercicios/."""

    raiz: Path
    topico: str  # 04_memoria
    nome: str  # ex025_guardar

    @property
    def numero(self):
        return int(self.nome[2:5])

    @property
    def arquivo(self):
        return self.raiz / "exercicios" / self.topico / f"{self.nome}.asm"

    @property
    def original(self):
        return self.raiz / "conteudo" / "originais" / self.topico / f"{self.nome}.asm"

    @property
    def solucao(self):
        return self.raiz / "conteudo" / "solucoes" / self.topico / f"{self.nome}.asm"

    @cached_property
    def _linhas(self):
        return self.original.read_text(encoding="utf-8").splitlines()

    @property
    def titulo(self):
        """A primeira linha do arquivo é sempre "; Exercício 25: Título"."""
        return self._linhas[0].partition(":")[2].strip()

    @cached_property
    def dicas(self):
        """Da mais leve para a mais direta. No arquivo, são separadas por uma linha com "~"."""
        arquivo = self.raiz / "conteudo" / "dicas" / self.topico / f"{self.nome}.txt"
        return arquivo.read_text(encoding="utf-8").strip().split("\n~\n")

    @cached_property
    def teoria(self):
        """O que está por trás do exercício. A primeira linha é o título. Vazio se não houver."""
        arquivo = self.raiz / "conteudo" / "teoria" / self.topico / f"{self.nome}.txt"
        return arquivo.read_text(encoding="utf-8").strip() if arquivo.exists() else ""

    # O cabeçalho do original diz como testar o programa, para o aluno também poder ver.

    @property
    def entrada(self):
        """O que o programa recebe como se fosse digitado."""
        return self._bloco("Entrada do programa:") or ""

    @property
    def argumentos(self):
        """O que vem depois do nome do programa na linha de comando."""
        return (self._bloco("Argumentos do programa:") or "").split()

    @property
    def codigo_c(self):
        """O programa em C que chama as funções do exercício."""
        return self._bloco("O C que usa este arquivo:")

    @property
    def saida_esperada(self):
        return self._bloco("Saída esperada:")

    @property
    def codigo_esperado(self):
        achado = next((m for m in map(CODIGO.match, self._linhas) if m), None)
        return int(achado[1]) if achado else 0

    @property
    def registradores_esperados(self):
        """[("rax", "12"), ...]"""
        linhas = (self._bloco("Registradores esperados no fim:") or "").splitlines()
        return [tuple(parte.strip() for parte in linha.split("=")) for linha in linhas]

    @property
    def memoria_esperada(self):
        """[("lista", "dd", "1, 2, 3"), ...], escrito como no próprio NASM."""
        return [tuple(linha.split(None, 2)) for linha in (self._bloco("Memória esperada no fim:") or "").splitlines()]

    @property
    def arquivos(self):
        """Os que já existem quando o programa começa."""
        return self._arquivos(ARQUIVO)

    @property
    def arquivos_esperados(self):
        return self._arquivos(ARQUIVO_NO_FIM)

    def _arquivos(self, marca):
        achados = filter(None, map(marca.match, self._linhas))
        return {m[1]: self._bloco(m[0].removeprefix("; ")) for m in achados}

    def _bloco(self, marca):
        """As linhas recuadas embaixo da marca, ou None se ela não estiver lá."""
        if f"; {marca}" not in self._linhas:
            return None
        texto = ""
        for linha in self._linhas[self._linhas.index(f"; {marca}") + 1 :]:
            if not linha.startswith(";   "):
                break
            texto += linha[4:] + "\n"
        return texto

    @cached_property
    def introducao(self):
        """O que abre uma parte do curso. Só o primeiro exercício de algumas delas tem uma."""
        arquivo = self.raiz / "conteudo" / "introducoes" / f"{self.topico}.txt"
        primeiro = min(self.original.parent.glob("ex*.asm"))
        return arquivo.read_text(encoding="utf-8").strip() if arquivo.exists() and primeiro == self.original else ""

    @property
    def tem_shell(self):
        """O mini shell começa a rodar programas no exercício em que aparece o execve."""
        return self.topico.endswith("_mini_shell") and any("execve" in linha for linha in self._linhas)

    def voltar_ao_original(self):
        self.arquivo.parent.mkdir(parents=True, exist_ok=True)
        self.arquivo.write_bytes(self.original.read_bytes())


class Curso:
    def __init__(self, raiz):
        originais = sorted((raiz / "conteudo" / "originais").glob("*/ex*.asm"))
        self.exercicios = [Exercicio(raiz, a.parent.name, a.stem) for a in originais]
        self._progresso = raiz / ".progresso"
        self._feitos = set()
        if self._progresso.exists():
            self._feitos.update(self._progresso.read_text(encoding="utf-8").split())

    @property
    def total_feitos(self):
        return sum(map(self.feito, self.exercicios))

    @property
    def por_topico(self):
        return [(topico, list(grupo)) for topico, grupo in groupby(self.exercicios, lambda e: e.topico)]

    def feito(self, exercicio):
        return exercicio.nome in self._feitos

    def por_numero(self, numero):
        return next((e for e in self.exercicios if e.numero == numero), None)

    def primeiro_pendente(self):
        return next((e for e in self.exercicios if not self.feito(e)), None)

    def proximo_pendente(self, atual):
        """O próximo depois do atual; se não houver, volta aos que foram pulados."""
        depois = (e for e in self.exercicios if e.numero > atual.numero and not self.feito(e))
        return next(depois, None) or self.primeiro_pendente()

    def preparar_exercicios(self):
        """Cria em exercicios/ as cópias que ainda não existem, sem tocar nas que o aluno já editou."""
        for exercicio in self.exercicios:
            if not exercicio.arquivo.exists():
                exercicio.voltar_ao_original()

    def marcar_feito(self, exercicio):
        if not self.feito(exercicio):
            self._feitos.add(exercicio.nome)
            self._salvar()

    def estreia(self, exercicio):
        """Se é a primeira vez que o aluno chega a um exercício que abre uma parte do curso."""
        marca = f"visto_{exercicio.topico}"
        if not exercicio.introducao or marca in self._feitos:
            return False
        self._feitos.add(marca)
        self._salvar()
        return True

    def introducao(self, exercicio):
        """A da parte em que o exercício está, que pode ter começado alguns tópicos antes."""
        ate_aqui = [e.introducao for e in self.exercicios if e.numero <= exercicio.numero]
        return next(texto for texto in reversed(ate_aqui) if texto)

    def recomecar(self, exercicio):
        exercicio.voltar_ao_original()
        self._feitos.discard(exercicio.nome)
        self._salvar()

    def recomecar_tudo(self):
        for exercicio in self.exercicios:
            exercicio.voltar_ao_original()
        self._feitos.clear()
        self._salvar()

    def _salvar(self):
        self._progresso.write_text("".join(f"{n}\n" for n in sorted(self._feitos)), encoding="utf-8")
