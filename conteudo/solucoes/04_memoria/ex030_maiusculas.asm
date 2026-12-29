; Exercício 30: Letras maiúsculas
;
; Uma letra minúscula é a maiúscula mais 32. O programa percorre o nome e
; tira 32 de cada byte. As letras ficam certas, mas o espaço também é um
; byte, e estraga.
;
; Só mude o que estiver entre 'a' e 'z'. Se o byte for menor que 'a' ou
; maior que 'z', salte para .proxima.
;
; Memória esperada no fim:
;   nome db "ANA PAULA", 0

global _start

section .data
    nome db "ana paula", 0

section .text
_start:
    mov rsi, nome
.volta:
    mov al, [rsi]
    cmp al, 0
    je fim
    cmp al, 'a'
    jb .proxima
    cmp al, 'z'
    ja .proxima
    sub al, 32
    mov [rsi], al
.proxima:
    inc rsi
    jmp .volta

fim:
    mov rax, 60
    mov rdi, 0
    syscall
