; Exercício 38: Uma função que chama a si mesma
;
; O fatorial de 5 é 5 * 4 * 3 * 2 * 1. Também é 5 vezes o fatorial de 4, e é
; assim que a função faz: ela chama a si mesma com um número menor, até
; chegar a 1.
;
; O problema é o rdi. Cada chamada precisa do seu número depois da volta,
; para multiplicar, mas todas usam o mesmo registrador. Guarde o rdi na
; pilha antes de diminuí-lo, e recupere-o depois do call.
;
; Registradores esperados no fim:
;   rbx = 120

global _start

section .text
_start:
    mov rdi, 5
    call fatorial
    mov rbx, rax

fim:
    mov rax, 60
    mov rdi, 0
    syscall

; Devolve o fatorial do número recebido.
fatorial:
    mov rax, 1
    cmp rdi, 1
    jle .pronto
    push rdi
    dec rdi
    call fatorial
    pop rdi
    imul rax, rdi
.pronto:
    ret
