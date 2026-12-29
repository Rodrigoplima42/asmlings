; Exercício 47: Por dentro de uma struct
;
; Uma struct do C junta vários dados em um lugar só. A função recebe no rdi
; o endereço dela, e cada dado fica a uma certa distância desse começo.
;
; O tipo é um char, de 1 byte. Então o preco deveria estar em rdi + 1, e o
; estoque, em rdi + 5. Mas não é o que o C faz: ele deixa cada número em um
; endereço múltiplo do próprio tamanho, e pula bytes para isso.
;
; Corrija as duas distâncias. O int tem 4 bytes, e o long, 8.
;
; O C que usa este arquivo:
;   #include <stdio.h>
;   struct produto { char tipo; int preco; long estoque; };
;   long total(const struct produto *p);
;   int main(void) {
;       struct produto caderno = {'c', 15, 40}, lapis = {'l', 2, 1000};
;       printf("%ld\n%ld\n", total(&caderno), total(&lapis));
;   }
;
; Saída esperada:
;   600
;   2000

global total

section .text

; Devolve o preço vezes o estoque.
total:
    movsxd rax, dword [rdi + 4]
    imul rax, [rdi + 8]
    ret
