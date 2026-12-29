"""Cores e leitura de teclas uma a uma, sem esperar o Enter."""

import os
import select
import signal
import subprocess
import sys
import termios
from collections import deque

FIM = ""
ESC = "\x1b"
ENTER = "\n"
APAGAR = ("\x7f", "\b")


class Terminal:
    """Com a entrada redirecionada, cai para o modo linha: a tecla vale depois do Enter."""

    def __init__(self):
        self.tecla_direta = sys.stdin.isatty()
        self._entrada = sys.stdin.fileno()
        self._teclas = deque()

    def __enter__(self):
        if self.tecla_direta:
            self._modo_original = termios.tcgetattr(self._entrada)
            modo = termios.tcgetattr(self._entrada)
            modo[3] &= ~(termios.ICANON | termios.ECHO)
            termios.tcsetattr(self._entrada, termios.TCSADRAIN, modo)
        return self

    def __exit__(self, *_):
        if self.tecla_direta:
            termios.tcsetattr(self._entrada, termios.TCSADRAIN, self._modo_original)

    def emprestar(self, programa):
        """Roda um programa no terminal, como se o aluno o tivesse chamado, e o pega de volta no fim."""
        self.__exit__()
        antigo = signal.signal(signal.SIGINT, signal.SIG_IGN)  # o Ctrl+C é para o programa
        try:
            subprocess.run([programa], preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
        finally:
            signal.signal(signal.SIGINT, antigo)
            self.__enter__()

    def tecla(self, espera=None):
        """A próxima tecla, ou None se nada for apertado nesse tempo, em segundos."""
        while not self._teclas:
            pronto, _, _ = select.select([self._entrada], [], [], espera)
            if not pronto:
                return None
            lido = os.read(self._entrada, 1024).decode(errors="ignore").replace("\r", ENTER)
            if not lido:
                return FIM
            # Setas e afins chegam como Esc seguido de outros caracteres, e não valem como comando.
            if lido == ESC or not lido.startswith(ESC):
                self._teclas.extend(lido)
        return self._teclas.popleft()


def limpar():
    if sys.stdout.isatty():
        print("\x1b[H\x1b[2J\x1b[3J", end="")


def _cor(codigo):
    com_cor = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    return (lambda texto: f"\x1b[{codigo}m{texto}\x1b[0m") if com_cor else str


verde = _cor(32)
vermelho = _cor(31)
amarelo = _cor(33)
magenta = _cor(35)
ciano = _cor(36)
negrito = _cor(1)
apagado = _cor(2)
