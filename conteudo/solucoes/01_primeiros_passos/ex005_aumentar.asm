; Exercício 5: De pequeno para grande
;
; O bl guarda um byte, e o rcx deveria receber o mesmo valor. Mas o mov só
; copia entre lugares do mesmo tamanho, e o NASM recusa a linha.
;
; Para passar de um tamanho menor para um maior existe o movzx, que copia o
; valor e preenche o resto com zeros. Use-o.
;
; Registradores esperados no fim:
;   rcx = 200

global _start

section .text
_start:
    mov rcx, -1         ; tinha outra coisa aqui
    mov bl, 200
    movzx rcx, bl

fim:
    mov rax, 60
    mov rdi, 0
    syscall
