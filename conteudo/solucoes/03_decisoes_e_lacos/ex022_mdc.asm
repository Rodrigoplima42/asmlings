; Exercício 22: O algoritmo mais antigo
;
; Há mais de 2300 anos, Euclides descreveu um jeito de achar o maior número
; que divide outros dois sem deixar resto. Para 48 e 36, é 12.
;
; Enquanto o rbx não for zero, repita:
;
;   divida o rax pelo rbx
;   o rax recebe o rbx
;   o rbx recebe o resto da divisão
;
; O laço já está montado. Falta o que ele faz em cada volta. Lembre do que o
; div espera achar no rdx.
;
; Registradores esperados no fim:
;   rax = 12
;   rbx = 0

global _start

section .text
_start:
    mov rax, 48
    mov rbx, 36
.volta:
    cmp rbx, 0
    je fim
    mov rdx, 0
    div rbx
    mov rax, rbx
    mov rbx, rdx
    jmp .volta

fim:
    mov rax, 60
    mov rdi, 0
    syscall
