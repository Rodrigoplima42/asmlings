; Exercício 16: O maior dos dois
;
; O rbx deveria ficar com o maior entre o rdi e o rsi. A ideia é começar com
; o primeiro e só trocar pelo segundo se for preciso.
;
; Depois de cmp a, b, estes saltos leem a comparação na ordem em que está
; escrita:
;
;   jg   salta se a é maior que b
;   jl   salta se a é menor que b
;   jge e jle fazem o mesmo, e também saltam se forem iguais
;
; Registradores esperados no fim:
;   rbx = 42

global _start

section .text
_start:
    mov rdi, 15
    mov rsi, 42

    mov rbx, rdi
    cmp rbx, rsi
    jl .pronto
    mov rbx, rsi
.pronto:

fim:
    mov rax, 60
    mov rdi, 0
    syscall
