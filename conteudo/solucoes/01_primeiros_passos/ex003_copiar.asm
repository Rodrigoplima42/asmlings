; Exercício 3: Quem recebe vem primeiro
;
; O mov também copia de um registrador para outro. A ordem é sempre a mesma:
; o destino vem primeiro, e a origem depois, como em uma conta: rbx = rcx.
;
; O rcx tem o valor 42, e o rbx deveria ficar com uma cópia dele. Mas os
; dois terminam com 0. Conserte.
;
; Registradores esperados no fim:
;   rbx = 42
;   rcx = 42

global _start

section .text
_start:
    mov rbx, 0
    mov rcx, 42
    mov rbx, rcx

fim:
    mov rax, 60
    mov rdi, 0
    syscall
