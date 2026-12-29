; Exercício 44: O que vem depois do nome
;
; Em ls -l, o -l chega ao programa pela pilha. Quando o _start começa, ela
; está assim:
;
;   [rsp]         quantas palavras há, contando o nome do programa
;   [rsp + 8]     o endereço do nome do programa
;   [rsp + 16]    o endereço da primeira palavra depois dele
;   [rsp + 24]    o da segunda, e assim por diante
;
; Este programa deveria dizer oi para quem foi escrito depois do nome dele.
; Mas está pegando o endereço errado.
;
; Argumentos do programa:
;   Maria
;
; Saída esperada:
;   Oi, Maria

global _start

section .data
    oi db "Oi, ", 0
    linha db 10, 0

section .text
_start:
    mov rbx, [rsp + 16]

    mov rdi, oi
    call mostrar
    mov rdi, rbx
    call mostrar
    mov rdi, linha
    call mostrar

    mov rax, 60
    mov rdi, 0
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
