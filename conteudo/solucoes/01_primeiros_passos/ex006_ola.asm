; Exercício 6: Escrever na tela
;
; Para escrever, o Linux precisa de quatro informações:
;
;   rax: 1, o número de "escrever"
;   rdi: 1, que é a tela
;   rsi: o endereço do texto
;   rdx: quantos bytes escrever
;
; O texto está pronto, na parte .data, e o 10 no fim dele é a quebra de
; linha. Só que a quantidade de bytes foi contada errado. Em vez de contar
; no dedo, use o nome tamanho, que o NASM já calculou.
;
; Saída esperada:
;   Olá, Assembly!

global _start

section .data
    texto db "Olá, Assembly!", 10
    tamanho equ $ - texto

section .text
_start:
    mov rax, 1
    mov rdi, 1
    mov rsi, texto
    mov rdx, tamanho
    syscall

    mov rax, 60
    mov rdi, 0
    syscall
