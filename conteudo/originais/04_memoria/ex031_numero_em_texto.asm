; Exercício 31: Mostrar um número
;
; A tela só mostra letras. Para escrever 2026, é preciso separar os
; algarismos e transformar cada um na letra dele.
;
; Dividir por 10 dá o último algarismo, no resto. O programa repete isso, e
; vai escrevendo de trás para a frente. Só que o resto é o número 6, e não a
; letra '6'. As letras dos algarismos estão em ordem a partir de '0'.
;
; Transforme o resto, que está no dl, na letra dele.
;
; Saída esperada:
;   2026

global _start

section .bss
    texto resb 20

section .text
_start:
    mov rax, 2026
    mov rbx, 10
    lea rsi, [texto + 20]       ; logo depois do fim do lugar reservado
.volta:
    mov rdx, 0
    div rbx                     ; rax = o que falta, rdx = o algarismo
    ; TODO: transforme o dl em letra
    dec rsi
    mov [rsi], dl
    cmp rax, 0
    jne .volta

    lea rdx, [texto + 20]
    sub rdx, rsi                ; quantos algarismos foram escritos
    mov rax, 1
    mov rdi, 1
    syscall

    mov rax, 60
    mov rdi, 0
    syscall
