; Exercício 2: Registradores
;
; Um registrador é um lugar dentro do próprio processador que guarda um
; número. Eles são poucos e têm nomes fixos, como rax, rbx e rcx.
;
; O mov põe um valor em um deles: mov rax, 7 quer dizer "rax recebe 7". Uma
; das linhas abaixo está escrita errado. Conserte-a.
;
; O rótulo fim: marca o lugar em que os registradores são conferidos.
;
; Registradores esperados no fim:
;   rbx = 7
;   rcx = 42

global _start

section .text
_start:
    mov rbx, 7
    mov rcx, 42

fim:
    mov rax, 60
    mov rdi, 0
    syscall
