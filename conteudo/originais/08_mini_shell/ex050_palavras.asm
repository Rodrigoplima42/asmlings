; Exercício 50: Mini shell, separar as palavras
;
; Um comando é uma lista de palavras. O Linux espera receber essa lista
; assim: um endereço para cada palavra, em sequência, e um 0 depois do
; último. Cada palavra termina com um byte zero.
;
; A função separar anda pela linha e troca os espaços por zeros. Falta
; anotar onde cada palavra começa. O endereço está no rsi, a lista se chama
; palavras, e o rcx diz quantas já foram.
;
; Entrada do programa:
;   ls -l /tmp
;      echo     oi
;
; Saída esperada:
;   $ [ls]
;   [-l]
;   [/tmp]
;   $ [echo]
;   [oi]
;   $

global _start

LIMITE equ 1000                 ; quantos bytes cabem em uma linha
MAXIMO equ 50                   ; quantas palavras

section .data
    convite db "$ ", 0
    linha_nova db 10, 0
    abre db "[", 0
    fecha db "]", 10, 0

section .bss
    linha resb LIMITE + 1
    palavras resq MAXIMO + 1    ; o endereço de cada palavra, e um 0 no fim

section .text
_start:

.outra:
    mov rdi, convite
    call mostrar
    call ler_linha
    cmp rax, 0
    jl .acabou
    call separar
    cmp qword [palavras], 0         ; uma linha vazia
    je .outra
    call mostrar_palavras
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
    cmp byte [linha + rbx], 10
    je .pronto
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

; Põe um zero no fim de cada palavra da linha, e o endereço delas em palavras.
separar:
    mov rsi, linha
    mov rcx, 0                      ; quantas já foram
.espacos:
    cmp byte [rsi], ' '
    jne .palavra
    inc rsi
    jmp .espacos
.palavra:
    cmp byte [rsi], 0
    je .pronto
    cmp rcx, MAXIMO
    je .pronto
    ; TODO: a palavra começa no rsi: guarde esse endereço e conte mais uma
.letras:
    inc rsi
    cmp byte [rsi], 0
    je .pronto
    cmp byte [rsi], ' '
    jne .letras
    mov byte [rsi], 0
    inc rsi
    jmp .espacos
.pronto:
    mov qword [palavras + rcx*8], 0
    ret

; Mostra cada palavra entre colchetes.
mostrar_palavras:
    push rbx
    mov rbx, palavras
.volta:
    cmp qword [rbx], 0
    je .pronto
    mov rdi, abre
    call mostrar
    mov rdi, [rbx]
    call mostrar
    mov rdi, fecha
    call mostrar
    add rbx, 8
    jmp .volta
.pronto:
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
