; Exercício 12: Ficar só com alguns bits
;
; O and compara dois números bit a bit, e só deixa ligado o que estiver
; ligado nos dois. Com isso dá para apagar o que não interessa: onde o
; segundo tem 1, o bit passa; onde tem 0, ele some.
;
; Deixe no rbx só os 4 últimos bits. O 0b diz que o número está em binário.
;
; Registradores esperados no fim:
;   rbx = 0b0110

global _start

section .text
_start:
    mov rbx, 0b10110110
    ; TODO: apague os outros bits

fim:
    mov rax, 60
    mov rdi, 0
    syscall
