; Exercício 23: O endereço e o que há nele
;
; Os registradores são só 16. O resto dos dados fica na memória, que é uma
; fila enorme de bytes, cada um com um número: o endereço.
;
; Na parte .data, o nome idade é o endereço de um valor. O rbx deveria
; receber o valor, mas está recebendo o endereço. Os colchetes querem dizer
; "o que está neste endereço".
;
; Registradores esperados no fim:
;   rbx = 30

global _start

section .data
    idade dq 30

section .text
_start:
    mov rbx, [idade]

fim:
    mov rax, 60
    mov rdi, 0
    syscall
