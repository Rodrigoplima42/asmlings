; Exercício 9: Dividir
;
; O div divide o rax pelo registrador que você indicar. O resultado fica no
; rax, e o resto, no rdx. Aqui, 17 dividido por 5 dá 3, e sobram 2.
;
; Mas o número dividido não é só o rax: o div junta o rdx na frente dele,
; como se os dois fossem um número só, de 128 bits. E no rdx sobrou o valor
; de outra conta. Limpe-o antes de dividir.
;
; Registradores esperados no fim:
;   rbx = 3
;   rcx = 2

global _start

section .text
_start:
    mov rdx, 8          ; sobrou de outra conta
    mov rax, 17
    mov rbx, 5
    ; TODO: limpe o rdx
    div rbx
    mov rbx, rax        ; o resultado
    mov rcx, rdx        ; o resto

fim:
    mov rax, 60
    mov rdi, 0
    syscall
