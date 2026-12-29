; Exercício 14: Deslocar bits
;
; Uma cor da tela é um número só, com dois algarismos hexadecimais para cada
; parte: vermelho, verde e azul. Em 0xFF8020, o verde é 0x80.
;
; Para pegar o verde, faltam dois passos: empurrar tudo 8 bits para a
; direita, para o verde chegar ao fim, e apagar o vermelho, que veio junto.
;
; O shr desloca para a direita, e o shl, para a esquerda. O código está indo
; para o lado errado.
;
; Registradores esperados no fim:
;   rbx = 0x80

global _start

section .text
_start:
    mov rbx, 0xFF8020
    shr rbx, 8
    and rbx, 0xFF

fim:
    mov rax, 60
    mov rdi, 0
    syscall
