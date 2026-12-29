; Exercício 7: Somar e subtrair
;
; O add e o sub guardam o resultado no primeiro operando: sub rax, rbx quer
; dizer rax = rax - rbx.
;
; Uma compra de 35 reais foi paga com 50. O troco deveria ficar no rbx, mas
; está saindo negativo. Conserte a conta.
;
; Registradores esperados no fim:
;   rbx = 15

global _start

section .text
_start:
    mov rax, 50         ; o que foi pago
    mov rbx, 35         ; o preço
    sub rax, rbx        ; o troco
    mov rbx, rax

fim:
    mov rax, 60
    mov rdi, 0
    syscall
