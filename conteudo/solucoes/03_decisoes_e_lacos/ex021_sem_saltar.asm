; Exercício 21: Decidir sem saltar
;
; O volume vai até 100. Se alguém pedir mais, fica em 100. O rbx tem 130 e
; deveria acabar com 100, e o rcx tem 40 e não deveria mudar.
;
; O cmov é um mov com condição: usa as mesmas letras dos saltos, e só copia
; se ela for verdadeira. A condição aqui está ao contrário.
;
; Registradores esperados no fim:
;   rbx = 100
;   rcx = 40

global _start

section .text
_start:
    mov rbx, 130
    mov rcx, 40
    mov rdx, 100        ; o limite

    cmp rbx, rdx
    cmovg rbx, rdx

    cmp rcx, rdx
    cmovg rcx, rdx

fim:
    mov rax, 60
    mov rdi, 0
    syscall
