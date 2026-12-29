; Exercício 33: Ir e voltar
;
; Uma função é um pedaço de código que se chama pelo nome. O call salta para
; ela, e o ret volta para a linha seguinte à do call.
;
; A função dobro faz a conta certa, mas não volta: o processador passa da
; última linha dela e o programa cai. Complete-a.
;
; Registradores esperados no fim:
;   rbx = 42

global _start

section .text
_start:
    mov rax, 21
    call dobro
    mov rbx, rax

fim:
    mov rax, 60
    mov rdi, 0
    syscall

; Dobra o que estiver no rax.
dobro:
    add rax, rax
    ; TODO: volte para quem chamou
