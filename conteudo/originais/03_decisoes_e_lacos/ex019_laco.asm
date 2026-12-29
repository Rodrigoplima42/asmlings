; Exercício 19: Repetir
;
; Um laço é um salto para trás. Este deveria somar 10 + 9 + 8 e assim por
; diante, até 1, e deixar o total no rbx. Mas ele passa uma vez só.
;
; Complete com duas linhas: diminuir o rcx em 1 e, se ele ainda não chegou a
; zero, saltar de volta para .volta.
;
; O jnz salta se a última conta não deu zero.
;
; Registradores esperados no fim:
;   rbx = 55

global _start

section .text
_start:
    mov rbx, 0
    mov rcx, 10
.volta:
    add rbx, rcx
    ; TODO: diminua o rcx e volte

fim:
    mov rax, 60
    mov rdi, 0
    syscall
