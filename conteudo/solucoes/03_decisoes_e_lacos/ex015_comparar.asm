; Exercício 15: Comparar e saltar
;
; Não existe if em Assembly. O que existe é saltar uma parte do código, ou
; não. Vai em dois passos: o cmp compara dois valores, e a instrução
; seguinte salta ou segue em frente conforme o resultado.
;
; O programa confere duas senhas. A certa é 1234. O rbx deveria ficar com 1,
; porque a primeira senha está certa, e o rcx com 0, porque a segunda não
; está.
;
; O je salta se os dois são iguais. O jne salta se são diferentes. Um deles
; está no lugar do outro, nas duas vezes.
;
; Registradores esperados no fim:
;   rbx = 1
;   rcx = 0

global _start

section .text
_start:
    mov rdi, 1234       ; a primeira senha
    mov rsi, 4321       ; a segunda

    mov rbx, 0
    cmp rdi, 1234
    jne .errada1
    mov rbx, 1
.errada1:

    mov rcx, 0
    cmp rsi, 1234
    jne .errada2
    mov rcx, 1
.errada2:

fim:
    mov rax, 60
    mov rdi, 0
    syscall
