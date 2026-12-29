; Exercício 39: Ordenar uma lista
;
; A função recebe o endereço de uma lista, no rdi, e a quantidade de
; números, no rsi. Ela passa pela lista várias vezes. Em cada passada,
; compara os vizinhos, e troca os dois de lugar se estiverem fora de ordem.
;
; A comparação está pronta: o rax tem o número da posição rcx, e o rdx, o da
; seguinte. Falta a troca. Guarde cada um no lugar do outro.
;
; Memória esperada no fim:
;   lista dq -3, 0, 5, 7, 12

global _start

section .data
    lista dq 7, -3, 12, 0, 5

section .text
_start:
    mov rdi, lista
    mov rsi, 5
    call ordenar

fim:
    mov rax, 60
    mov rdi, 0
    syscall

; Põe em ordem crescente os rsi números que começam no endereço rdi.
ordenar:
    dec rsi                     ; quantos pares de vizinhos conferir
    jle .pronto
    mov rcx, 0
.par:
    mov rax, [rdi + rcx*8]
    mov rdx, [rdi + rcx*8 + 8]
    cmp rax, rdx
    jle .em_ordem
    mov [rdi + rcx*8], rdx
    mov [rdi + rcx*8 + 8], rax
.em_ordem:
    inc rcx
    cmp rcx, rsi
    jl .par
    jmp ordenar                 ; o maior já está no fim: repete sem ele
.pronto:
    ret
