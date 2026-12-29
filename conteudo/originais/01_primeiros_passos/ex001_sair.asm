; Exercício 1: O menor programa
;
; Este programa faz uma coisa só: sair. Em Assembly, até para isso é preciso
; pedir ao Linux.
;
; O pedido tem três partes: pôr 60 no rax, que é o número de "sair"; pôr 0
; no rdi, que diz que deu tudo certo; e chamar o Linux, com a instrução
; syscall.
;
; As duas primeiras já estão prontas. Escreva a última no lugar do TODO.
;
; O que vem depois de um ponto e vírgula é um comentário, como este texto.

global _start

section .text
_start:
    mov rax, 60
    mov rdi, 0
    ; TODO: chame o Linux
