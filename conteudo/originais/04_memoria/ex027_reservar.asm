; Exercício 27: Reservar lugar
;
; Para dados que o programa ainda vai calcular, existe a parte .bss. O resq
; 5 reserva lugar para 5 números de 8 bytes, todos começando em zero.
;
; O laço calcula os quadrados de 1 a 5, mas não guarda nenhum. Guarde o rax
; na posição rcx da lista.
;
; Memória esperada no fim:
;   quadrados dq 1, 4, 9, 16, 25

global _start

section .bss
    quadrados resq 5

section .text
_start:
    mov rcx, 0
.volta:
    lea rax, [rcx + 1]  ; rax = rcx + 1
    imul rax, rax
    ; TODO: guarde o rax na lista
    inc rcx
    cmp rcx, 5
    jl .volta

fim:
    mov rax, 60
    mov rdi, 0
    syscall
