; Exercício 41: Quando dá errado
;
; Abrir um arquivo é a chamada 2. Ela recebe o endereço do nome, que termina
; com um zero, e o modo: 0 é só para ler. Se deu certo, devolve um número
; que representa o arquivo aberto. Se não, devolve um número negativo.
;
; O arquivo notas.txt não existe, e o programa segue como se nada fosse.
; Logo depois do syscall, confira o rax: se for negativo, salte para erro.
;
; Saída esperada:
;   Não achei o arquivo.
;
; Código de saída esperado: 1

global _start

section .data
    nome db "notas.txt", 0
    aviso db "Não achei o arquivo.", 10
    tamanho_aviso equ $ - aviso

section .text
_start:
    mov rax, 2                  ; abrir
    mov rdi, nome
    mov rsi, 0                  ; só para ler
    syscall
    ; TODO: se deu errado, salte para erro

    mov rax, 60
    mov rdi, 0
    syscall

erro:
    mov rax, 1
    mov rdi, 1
    mov rsi, aviso
    mov rdx, tamanho_aviso
    syscall

    mov rax, 60
    mov rdi, 1                  ; algo deu errado
    syscall
