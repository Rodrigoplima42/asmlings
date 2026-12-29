; Exercício 10: Dividir um negativo
;
; Para números com sinal, a divisão é o idiv. Aqui, -17 dividido por 5
; deveria dar -3, com resto -2, mas sai um número enorme.
;
; O problema é o rdx. Com um negativo, preenchê-lo com zeros muda o número.
; O cqo é uma instrução sem operandos que preenche o rdx do jeito certo,
; olhando o sinal do rax.
;
; Registradores esperados no fim:
;   rbx = -3
;   rcx = -2

global _start

section .text
_start:
    mov rax, -17
    mov rdx, 0
    mov rbx, 5
    idiv rbx
    mov rbx, rax        ; o resultado
    mov rcx, rdx        ; o resto

fim:
    mov rax, 60
    mov rdi, 0
    syscall
