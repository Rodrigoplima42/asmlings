; Exercício 26: Uma lista
;
; Quatro preços, um depois do outro na memória. O endereço de cada um é o do
; primeiro mais uma conta, e o NASM deixa fazer a conta dentro dos
; colchetes.
;
; O rcx vai de 0 a 3. Mas cada número ocupa 8 bytes, então o segundo não
; está em precos + 1, e sim em precos + 8. Conserte a conta para que o rbx
; fique com a soma.
;
; Registradores esperados no fim:
;   rbx = 80

global _start

section .data
    precos dq 10, 25, 5, 40

section .text
_start:
    mov rbx, 0
    mov rcx, 0
.volta:
    add rbx, [precos + rcx*8]
    inc rcx
    cmp rcx, 4
    jl .volta

fim:
    mov rax, 60
    mov rdi, 0
    syscall
