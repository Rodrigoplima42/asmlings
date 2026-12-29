; Exercício 53: Mini shell, rodar um programa
;
; Agora o filho se transforma no programa pedido. É a chamada 59, o execve,
; que recebe:
;
;   rdi: o endereço do nome do programa
;   rsi: o endereço da lista de palavras
;   rdx: o endereço das variáveis de ambiente, que está guardado em ambiente
;
; A lista está no rbx, e a primeira palavra dela é o nome. Preencha os três
; registradores. Por enquanto, o nome precisa ser completo, com a pasta.
;
; Quando este passar, a tecla u abre o seu shell no terminal, para você
; usar.
;
; Entrada do programa:
;   /bin/echo oi, mundo
;   /bin/nada
;   /bin/echo ainda aqui
;
; Saída esperada:
;   $ oi, mundo
;   $ /bin/nada: não encontrei
;   $ ainda aqui
;   $

global _start

LIMITE equ 1000                 ; quantos bytes cabem em uma linha
MAXIMO equ 50                   ; quantas palavras

section .data
    convite db "$ ", 0
    linha_nova db 10, 0
    palavra_sair db "sair", 0
    nao_achei db ": não encontrei", 10, 0

section .bss
    linha resb LIMITE + 1
    palavras resq MAXIMO + 1    ; o endereço de cada palavra, e um 0 no fim
    ambiente resq 1             ; onde começam HOME, PATH e as outras

section .text
_start:
    mov rax, [rsp]                  ; quantas palavras o shell recebeu
    lea rax, [rsp + rax*8 + 16]     ; o ambiente vem depois delas e de um 0
    mov [ambiente], rax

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
    call executar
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

; Devolve 1 se os dois textos são iguais, e 0 se não são.
iguais:
    mov al, [rdi]
    cmp al, [rsi]
    jne .nao
    cmp al, 0
    je .sim
    inc rdi
    inc rsi
    jmp iguais
.sim:
    mov rax, 1
    ret
.nao:
    mov rax, 0
    ret

; Cria um processo para o programa pedido e espera ele acabar.
executar:
    mov rax, 57                     ; fork
    syscall
    cmp rax, 0
    je .filho

    mov rdi, rax                    ; o número do filho
    mov rsi, 0
    mov rdx, 0
    mov r10, 0
    mov rax, 61                     ; wait4: espera o filho acabar
    syscall
    ret

.filho:
    mov rdi, palavras
    jmp virar_programa

; Troca este processo pelo programa que está na lista do rdi. Nunca volta.
virar_programa:
    mov rbx, rdi
    ; TODO: o nome do programa vai no rdi, a lista de palavras no rsi e o que
    ; está em [ambiente] no rdx
    mov rax, 59                     ; execve
    syscall

    ; Se deu certo, este código já não existe mais.
    mov rdi, [rbx]
    call mostrar
    mov rdi, nao_achei
    call mostrar
    mov rax, 60
    mov rdi, 127
    syscall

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
