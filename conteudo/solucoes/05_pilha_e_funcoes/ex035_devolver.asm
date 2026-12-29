; Exercício 35: Devolva como encontrou
;
; Os registradores são os mesmos para todo mundo. O programa guardou 100 no
; rbx, chamou a função quadrado, e quando voltou o 100 tinha sumido: a
; função usou o rbx como rascunho.
;
; Pelo combinado, quem usa o rbx dentro de uma função precisa devolvê-lo
; como estava. Guarde-o na pilha no começo e recupere-o antes do ret.
;
; Registradores esperados no fim:
;   rbx = 100
;   rcx = 49

global _start

section .text
_start:
    mov rbx, 100        ; ainda vai ser usado depois
    mov rdi, 7
    call quadrado
    mov rcx, rax

fim:
    mov rax, 60
    mov rdi, 0
    syscall

; Devolve o número recebido vezes ele mesmo.
quadrado:
    push rbx
    mov rbx, rdi
    imul rbx, rdi
    mov rax, rbx
    pop rbx
    ret
