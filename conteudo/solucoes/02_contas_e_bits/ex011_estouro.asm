; Exercício 11: Não coube
;
; A soma de 200 com 100 está dando 44. O motivo é o tamanho: o bl e o cl têm
; 8 bits, e neles o maior número é 255.
;
; Faça a conta em registradores maiores.
;
; Registradores esperados no fim:
;   rbx = 300

global _start

section .text
_start:
    mov rbx, 200
    mov rcx, 100
    add rbx, rcx

fim:
    mov rax, 60
    mov rdi, 0
    syscall
