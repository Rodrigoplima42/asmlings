; Exercício 18: Se e senão
;
; Quem tem 18 anos ou mais paga 40, e os outros pagam 20. Aqui a idade é 25,
; mas o preço, no rbx, está saindo 20.
;
; O processador não sabe que as duas partes são alternativas. Depois de
; fazer a primeira, ele segue para a linha de baixo e faz a segunda também.
; Falta um salto no fim da primeira parte.
;
; Registradores esperados no fim:
;   rbx = 40

global _start

section .text
_start:
    mov rdi, 25         ; a idade

    cmp rdi, 18
    jl .crianca
    mov rbx, 40
    ; TODO: pule a outra parte
.crianca:
    mov rbx, 20
.pronto:

fim:
    mov rax, 60
    mov rdi, 0
    syscall
