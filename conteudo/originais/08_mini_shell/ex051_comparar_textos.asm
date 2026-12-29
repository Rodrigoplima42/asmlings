; Exercício 51: Mini shell, comparar textos
;
; O shell precisa reconhecer a palavra sair. Só que o cmp compara dois
; valores, e não dois textos. É preciso ir byte por byte.
;
; A função iguais só olha o primeiro byte, e por isso confunde sabor com
; sair. Complete-a: se o byte é o zero do fim, os dois acabaram juntos e são
; iguais. Se não é, avance o rdi e o rsi e volte ao começo da função.
;
; Entrada do programa:
;   sabor
;   sai
;   sair
;   nunca chega aqui
;
; Saída esperada:
;   $ [sabor]
;   $ [sai]
;   $

global _start

LIMITE equ 1000                 ; quantos bytes cabem em uma linha
MAXIMO equ 50                   ; quantas palavras

section .data
    convite db "$ ", 0
    linha_nova db 10, 0
    abre db "[", 0
    fecha db "]", 10, 0
    palavra_sair db "sair", 0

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

    mov rdi, [palavras]
    mov rsi, palavra_sair
    call iguais
    cmp rax, 1
    je .sair
    call mostrar_palavras
    jmp .outra

.acabou:
    mov rdi, linha_nova
    call mostrar
.sair:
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
    mov [palavras + rcx*8], rsi
    inc rcx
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

; Devolve 1 se os dois textos são iguais, e 0 se não são.
iguais:
    mov al, [rdi]
    cmp al, [rsi]
    jne .nao
    ; TODO: se o byte é o zero do fim, salte para .sim; se não, avance os
    ; dois endereços e volte para iguais
.sim:
    mov rax, 1
    ret
.nao:
    mov rax, 0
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
