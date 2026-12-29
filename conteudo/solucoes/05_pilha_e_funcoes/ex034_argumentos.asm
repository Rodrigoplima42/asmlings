; Exercício 34: O que a função recebe
;
; Uma função não sabe quem a chamou, então os dois lados precisam combinar
; onde ficam as coisas. No Linux, o combinado é este:
;
;   rdi, rsi, rdx, rcx, r8, r9: o que a função recebe, nesta ordem
;   rax: o que ela devolve
;
; A função media segue o combinado. Quem chama, não. Conserte as duas linhas
; antes do call.
;
; Registradores esperados no fim:
;   rbx = 15

global _start

section .text
_start:
    mov rdi, 10
    mov rsi, 20
    call media
    mov rbx, rax

fim:
    mov rax, 60
    mov rdi, 0
    syscall

; Devolve a média de dois números.
media:
    lea rax, [rdi + rsi]
    shr rax, 1
    ret
