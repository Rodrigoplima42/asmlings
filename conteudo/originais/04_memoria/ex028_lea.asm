; Exercício 28: Calcular um endereço
;
; O rsi deveria ficar com o endereço do terceiro número da lista, para o
; programa ler dali em diante. Mas o mov foi até lá e trouxe o número, e o
; programa cai na linha seguinte.
;
; O lea faz a mesma conta dos colchetes e para nela: devolve o endereço, sem
; ler nada.
;
; Registradores esperados no fim:
;   rbx = 30
;   rcx = 40

global _start

section .data
    lista dq 10, 20, 30, 40

section .text
_start:
    mov rsi, [lista + 2*8]
    mov rbx, [rsi]
    mov rcx, [rsi + 8]

fim:
    mov rax, 60
    mov rdi, 0
    syscall
