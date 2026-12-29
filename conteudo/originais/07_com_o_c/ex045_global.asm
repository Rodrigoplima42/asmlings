; Exercício 45: Uma função para o C
;
; Hoje quase ninguém escreve um programa inteiro em Assembly. O comum é
; escrever só uma função, e chamá-la de um programa em C.
;
; A função desconto está certa, e segue o combinado do exercício 34. Mas o C
; não a acha: um nome só é visto de fora do arquivo quando é anunciado com
; global, como você fazia com o _start.
;
; O C que usa este arquivo:
;   #include <stdio.h>
;   long desconto(long preco, long porcento);
;   int main(void) {
;       printf("%ld\n", desconto(200, 10));
;       printf("%ld\n", desconto(80, 25));
;   }
;
; Saída esperada:
;   180
;   60

; TODO: anuncie a função

section .text

; Devolve o preço menos a porcentagem.
desconto:
    mov rax, 100
    sub rax, rsi
    imul rax, rdi
    mov rdx, 0
    mov rcx, 100
    div rcx
    ret
