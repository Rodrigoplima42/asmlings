; Exercício 24: Quantos bytes ler
;
; O dd guarda números de 4 bytes. Mas o mov para um registrador de 64 bits
; lê 8, e pega junto o que vier depois na memória. Por isso a população está
; saindo errada.
;
; O tamanho do registrador decide quantos bytes são lidos. Use o que tem 4
; bytes. O resto dele é preenchido com zeros.
;
; Registradores esperados no fim:
;   rbx = 1500000

global _start

section .data
    populacao dd 1500000
    ano       dd 2026

section .text
_start:
    mov ebx, [populacao]

fim:
    mov rax, 60
    mov rdi, 0
    syscall
