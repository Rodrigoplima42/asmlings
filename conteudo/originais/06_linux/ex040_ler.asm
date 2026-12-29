; Exercício 40: Ler o que foi digitado
;
; Ler é a chamada 0. Ela recebe de onde ler (0 é o teclado), onde pôr o que
; for lido e quantos bytes cabem. E devolve no rax quantos bytes vieram de
; verdade.
;
; Este programa repete o que a pessoa digita. Ele tem lugar para 50 bytes, e
; na hora de escrever manda os 50, inclusive os que não foram usados.
; Escreva só a quantidade que foi lida.
;
; Entrada do programa:
;   Ana Clara
;
; Saída esperada:
;   Você digitou: Ana Clara

global _start

section .data
    aviso db "Você digitou: "
    tamanho_aviso equ $ - aviso

section .bss
    texto resb 50

section .text
_start:
    mov rax, 0                  ; ler
    mov rdi, 0                  ; do teclado
    mov rsi, texto
    mov rdx, 50
    syscall
    mov rbx, 50                 ; TODO: a quantidade que foi lida

    mov rax, 1
    mov rdi, 1
    mov rsi, aviso
    mov rdx, tamanho_aviso
    syscall

    mov rax, 1
    mov rdi, 1
    mov rsi, texto
    mov rdx, rbx
    syscall

    mov rax, 60
    mov rdi, 0
    syscall
