; Exercício 17: Com sinal ou sem
;
; Fez -5 graus em um dia e 3 no outro. O rbx deveria ficar com a menor
; temperatura, mas está ficando com 3.
;
; Há duas famílias de saltos. O jb e o ja leem os números sem sinal, e para
; eles o -5 é um número gigante. O jl e o jg leem com sinal. Use a família
; certa.
;
; Registradores esperados no fim:
;   rbx = -5

global _start

section .text
_start:
    mov rdi, -5
    mov rsi, 3

    mov rbx, rdi
    cmp rbx, rsi
    jb .pronto
    mov rbx, rsi
.pronto:

fim:
    mov rax, 60
    mov rdi, 0
    syscall
