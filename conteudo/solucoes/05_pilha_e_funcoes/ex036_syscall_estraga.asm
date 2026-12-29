; Exercício 36: O contador que some
;
; O programa deveria escrever oi três vezes, mas não para mais. O contador
; está no rcx, e o syscall tem um efeito que pouca gente conhece: ele
; estraga o rcx e o r11.
;
; Ponha o contador em um registrador que o syscall não estraga.
;
; Saída esperada:
;   oi
;   oi
;   oi

global _start

section .data
    texto db "oi", 10

section .text
_start:
    mov rbx, 3
.volta:
    mov rax, 1
    mov rdi, 1
    mov rsi, texto
    mov rdx, 3
    syscall
    dec rbx
    jnz .volta

    mov rax, 60
    mov rdi, 0
    syscall
