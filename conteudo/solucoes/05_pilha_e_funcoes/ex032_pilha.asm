; Exercício 32: A pilha
;
; A pilha é um lugar para guardar valores por um instante. O push põe um em
; cima, e o pop tira o que está em cima. Como em uma pilha de pratos, o
; último a entrar é o primeiro a sair.
;
; O programa quer trocar o rbx e o rcx um pelo outro. Mas está tirando na
; ordem que devolve cada um ao seu lugar. Conserte.
;
; Registradores esperados no fim:
;   rbx = 2
;   rcx = 1

global _start

section .text
_start:
    mov rbx, 1
    mov rcx, 2

    push rbx
    push rcx
    pop rbx
    pop rcx

fim:
    mov rax, 60
    mov rdi, 0
    syscall
