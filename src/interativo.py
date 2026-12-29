"""Observa o arquivo do exercício atual, reavalia a cada vez que é salvo e responde às teclas."""

import time

import tela
from executor import avaliar, bytes_das_linhas, fazer_programa, passo_a_passo
from terminal import APAGAR, ENTER, ESC, FIM, amarelo, apagado, limpar, negrito

INTERVALO = 0.2
ESTABILIZAR = 0.04
VISTAS = {"e": "teoria", "x": "passos", "b": "bytes", "i": "introducao"}
NOMES = {"e": "teoria", "x": "passo a passo", "b": "bytes"}


class Interativo:
    def __init__(self, curso, terminal):
        self.curso = curso
        self.terminal = terminal
        self.aviso = ""
        self.confirmando_recomeco = False
        self.vista = "resultado"  # ou teoria, passos, bytes e introducao

    def rodar(self, inicial):
        self.ir_para(inicial)
        continuar = True
        while continuar:
            tecla = self.terminal.tecla(INTERVALO)
            if tecla is not None:
                continuar = self.tratar(tecla.lower())
            elif self.arquivo_mudou():
                self.avaliar()

    def tratar(self, tecla):
        """Devolve False quando é hora de sair."""
        if tecla in (ENTER, ESC) and self.vista == "introducao":
            self.vista = "resultado"
            self.desenhar()
            return True
        confirmou = self.confirmando_recomeco and tecla == "r"
        vista_anterior = self.vista
        if tecla != ENTER:
            self.confirmando_recomeco = False
            self.vista = "resultado"
            self.aviso = ""
        match tecla:
            case "d":
                if self.dicas_visiveis == len(self.atual.dicas):
                    self.aviso = "Essas são todas as dicas deste exercício."
                else:
                    self.dicas_visiveis += 1
                self.desenhar()
            case "e" | "x" | "b" | "i":
                pedida = VISTAS[tecla]
                self.vista = "resultado" if pedida == vista_anterior else pedida
                self.desenhar()
            case "u" if self.pode_usar:
                self.usar()
            case "n" if not self.resultado.passou:
                self.aviso = "Este ainda não passou. Para deixar para depois, aperte p."
                self.desenhar()
            case "n" | "p":
                return self.avancar()
            case "l":
                self.escolher_no_mapa()
            case "r" if confirmou:
                self.curso.recomecar(self.atual)
                self.ir_para(self.atual)
            case "r":
                self.confirmando_recomeco = True
                self.aviso = "Isso apaga o que você escreveu neste exercício. Aperte r de novo para confirmar."
                self.desenhar()
            case "t":
                self.confirmar_recomeco_de_tudo()
            case "s" | "q" | "":  # o vazio é o FIM da entrada
                return False
            case _:
                self.vista = vista_anterior  # a tela continua como está
        return True

    def avancar(self):
        proximo = self.curso.proximo_pendente(self.atual)
        if proximo is None:
            print()
            tela.fim()
            return False
        self.ir_para(proximo)
        return True

    def ir_para(self, exercicio):
        self.atual = exercicio
        self.dicas_visiveis = 0
        self.avaliar()
        if self.curso.estreia(exercicio):
            self.vista = "introducao"
            self.desenhar()

    def avaliar(self):
        self.aviso = ""
        self.confirmando_recomeco = False
        self.vista = "resultado"
        limpar()
        tela.cabecalho(self.curso, self.atual)
        print(apagado("Rodando..."))
        if not self.atual.arquivo.exists():
            self.atual.voltar_ao_original()
        self.conteudo = self.atual.arquivo.read_bytes()
        self.resultado = avaliar(self.atual, self.atual.arquivo)
        if self.resultado.passou:
            self.curso.marcar_feito(self.atual)
        self.desenhar()

    def desenhar(self):
        limpar()
        if self.vista == "introducao":
            tela.introducao(self.curso, self.atual)
            print(f"\n{negrito('[Enter]')} ir para o exercício {self.atual.numero}  {negrito('[s]')} sair", flush=True)
            return
        tela.cabecalho(self.curso, self.atual)
        match self.vista:
            case "teoria":
                tela.teoria(self.atual)
            case "passos":
                tela.passos(*passo_a_passo(self.atual, self.atual.arquivo))
            case "bytes":
                tela.bytes_das_linhas(bytes_das_linhas(self.atual.arquivo))
            case _:
                self.desenhar_resultado()
        if self.aviso:
            print("\n" + amarelo(self.aviso))
        print("\n" + self.botoes(), flush=True)

    def desenhar_resultado(self):
        tela.resultado(self.resultado)
        if self.resultado.passou:
            tela.solucao(self.atual)
        if self.dicas_visiveis:
            tela.dicas(self.atual, self.resultado, self.dicas_visiveis)

    def botoes(self):
        """Em duas linhas, para caber em 80 colunas: as do exercício e as do curso."""
        do_exercicio = {
            "d": "mais dica" if self.dicas_visiveis else "dica",
            **{tecla: "voltar" if self.vista == VISTAS[tecla] else nome for tecla, nome in NOMES.items()},
            **({"u": "usar o shell"} if self.pode_usar else {}),
            **({"n": "próximo"} if self.resultado.passou else {"p": "pular"}),
        }
        do_curso = {"l": "lista", "r": "recomeçar", "t": "resetar tudo", "i": "introdução", "s": "sair"}
        linhas = "\n".join(
            "  ".join(f"{negrito(f'[{tecla}]')} {nome}" for tecla, nome in opcoes.items())
            for opcoes in (do_exercicio, do_curso)
        )
        return linhas if self.terminal.tecla_direta else linhas + apagado("  (tecla + Enter)")

    @property
    def pode_usar(self):
        """Do exercício em que o mini shell já roda programas em diante, com ele pronto e em um terminal."""
        return self.resultado.passou and self.atual.tem_shell and self.terminal.tecla_direta

    def usar(self):
        programa = self.atual.arquivo.parent / "meushell"
        fazer_programa(self.atual, programa)
        limpar()
        print(apagado("Este é o seu programa rodando de verdade. Para voltar, digite sair.") + "\n", flush=True)
        self.terminal.emprestar(programa)
        self.desenhar()

    def escolher_no_mapa(self):
        limpar()
        tela.mapa(self.curso, self.atual)
        print("Número do exercício + Enter para ir, ou só Enter para voltar: ", end="", flush=True)

        numero = self.digitar(3, str.isdecimal)
        destino = self.curso.por_numero(int(numero)) if numero else None
        if destino:
            self.ir_para(destino)
            return
        if numero:
            self.aviso = f"Não existe o exercício {numero}."
        self.desenhar()

    def confirmar_recomeco_de_tudo(self):
        """Pede a palavra inteira, e não só uma tecla, porque apaga o trabalho do curso todo."""
        limpar()
        tela.mapa(self.curso, self.atual)
        print(amarelo("Isso apaga o que você escreveu em TODOS os exercícios e volta ao primeiro."))
        print(amarelo("Não dá para desfazer."))
        print("\nDigite sim + Enter para confirmar, ou só Enter para voltar: ", end="", flush=True)

        if self.digitar(3, str.isalpha).lower() == "sim":
            self.curso.recomecar_tudo()
            self.ir_para(self.curso.exercicios[0])
        else:
            self.desenhar()

    def digitar(self, limite, aceita):
        """O que foi digitado até o Enter, só com as teclas aceitas, ou "" se a pessoa desistiu com Esc."""
        if not self.terminal.tecla_direta:
            self.terminal.tecla()  # o Enter que veio junto com a tecla do menu
        digitado = ""
        while True:
            tecla = self.terminal.tecla()
            if tecla == ENTER:
                return digitado
            if tecla in (ESC, FIM):
                return ""
            if tecla in APAGAR:
                if digitado:
                    digitado = digitado[:-1]
                    self.ecoar("\b \b")
            elif len(digitado) < limite and aceita(tecla):
                digitado += tecla
                self.ecoar(tecla)

    def ecoar(self, texto):
        if self.terminal.tecla_direta:
            print(texto, end="", flush=True)

    def arquivo_mudou(self):
        """Compara o conteúdo, e não a data, para não reavaliar quando nada mudou de fato."""
        lido = self.ler_ou_none()
        if lido is None or lido == self.conteudo:
            return False
        # O editor pode estar no meio da gravação: espera o conteúdo parar de mudar.
        while True:
            time.sleep(ESTABILIZAR)
            de_novo = self.ler_ou_none()
            if lido is not None and lido == de_novo:
                return True
            lido = de_novo

    def ler_ou_none(self):
        """None se o arquivo sumiu por um instante, como quando o editor salva trocando o arquivo."""
        try:
            return self.atual.arquivo.read_bytes()
        except OSError:
            return None
