; Exercício 20: Zero vezes
;
; Cada convidado leva 5 doces, e o rbx deveria ficar com o total. Mas hoje
; não veio ninguém: o rcx começa com 0.
;
; O laço só confere a quantidade depois da primeira volta. Aí o rcx já
; passou do zero e foi para -1, e o programa não termina mais. Confira antes
; de entrar: se não há convidados, vá direto para o fim.
;
; Registradores esperados no fim:
;   rbx = 0

global _start

section .text
_start:
    mov rbx, 0
    mov rcx, 0          ; os convidados
    ; TODO: se não há convidados, pule o laço
.volta:
    add rbx, 5
    dec rcx
    jnz .volta
.pronto:

fim:
    mov rax, 60
    mov rdi, 0
    syscall
