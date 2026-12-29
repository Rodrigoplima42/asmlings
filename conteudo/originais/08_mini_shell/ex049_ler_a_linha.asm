; Exercício 49: Mini shell, o convite e a linha
;
; O shell é o programa que mostra o $ no terminal, espera um comando e o
; executa. Vamos fazer um. Esta primeira peça mostra o convite, lê uma linha
; e a repete na tela, até não haver mais o que ler.
;
; A função ler_linha lê um byte de cada vez e deveria parar no Enter, que é
; o byte 10. Falta conferir se foi ele que chegou. O byte está em [linha +
; rbx].
;
; Entrada do programa:
;   oi
;   tudo bem
;
; Saída esperada:
;   $ oi
;   $ tudo bem
;   $

global _start

LIMITE equ 1000                 ; quantos bytes cabem em uma linha

section .data
    convite db "$ ", 0
    linha_nova db 10, 0

section .bss
    linha resb LIMITE + 1

section .text
_start:

.outra:
    mov rdi, convite
    call mostrar
    call ler_linha
    cmp rax, 0
    jl .acabou
    mov rdi, linha
    call mostrar
    mov rdi, linha_nova
    call mostrar
    jmp .outra

.acabou:
    mov rdi, linha_nova
    call mostrar
    mov rax, 60
    mov rdi, 0
    syscall

; Lê uma linha e põe um zero no lugar do Enter. Devolve o tamanho dela, ou -1
; se não há mais nada para ler.
ler_linha:
    push rbx
    mov rbx, 0
.mais:
    mov rax, 0
    mov rdi, 0
    lea rsi, [linha + rbx]
    mov rdx, 1                      ; um byte de cada vez
    syscall
    cmp rax, 1
    jne .acabou
    ; TODO: se o byte que chegou é o Enter, salte para .pronto
    inc rbx
    cmp rbx, LIMITE
    jl .mais
.pronto:
    mov byte [linha + rbx], 0
    mov rax, rbx
    pop rbx
    ret
.acabou:
    cmp rbx, 0                      ; a última linha pode vir sem o Enter
    jg .pronto
    mov rax, -1
    pop rbx
    ret

; Escreve na tela o texto que começa no rdi e acaba em um zero.
mostrar:
    mov rdx, 0
.volta:
    cmp byte [rdi + rdx], 0
    je .escrever
    inc rdx
    jmp .volta
.escrever:
    mov rsi, rdi
    mov rax, 1
    mov rdi, 1
    syscall
    ret
