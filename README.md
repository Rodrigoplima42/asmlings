<p align="center">
  <img src="logo.svg" alt="asmlings" width="520">
</p>

60 exercícios para aprender **Assembly x64**, em português, para quem nunca viu.
Você conserta um arquivo, salva e vê o resultado na hora.

> [!IMPORTANT]
> - **Tudo aqui foi gerado por IA:** o código, os exercícios, as soluções, as
>   dicas, a teoria, a logo e este texto, com o Claude Code, da Anthropic. Pode
>   haver erros.
> - **Só funciona em Linux, em um processador x64** (os da Intel e da AMD).
> - **Inspirado no [rustlings](https://github.com/rust-lang/rustlings)**, os
>   exercícios de Rust que deram origem à ideia. Este projeto não é oficial nem
>   tem ligação com ele.

Assembly é o que o processador executa, escrito em palavras: uma linha para cada
instrução. Cada tipo de processador tem o seu, e o deste curso é o x64, também
chamado de x86-64 ou AMD64: o de 64 bits da Intel e da AMD.

O curso usa o NASM e começa do zero, sem pedir que você conheça outra linguagem.
No fim há um projeto: um mini shell que roda programas de verdade, feito sem
nenhuma biblioteca.

| Exercícios | Assunto |
|---|---|
| 1 a 6 | Registradores, tamanhos e o primeiro texto na tela |
| 7 a 14 | Contas e bits |
| 15 a 22 | Decisões e laços |
| 23 a 31 | Memória, listas e textos |
| 32 a 39 | Pilha, funções e recursão |
| 40 a 44 | Pedir coisas ao Linux: ler, gravar arquivos e receber argumentos |
| 45 a 48 | Assembly e C no mesmo programa |
| 49 a 60 | **Projeto: um mini shell**, montado peça por peça |

**Para ler ou imprimir:** a teoria deste curso também está em uma [apostila em PDF](https://github.com/Rodrigoplima42/buglings-curse/blob/main/pdf/apostila-assembly-x64.pdf), com desenhos. A numeração é a mesma dos exercícios.

## O que instalar

- NASM 2.16 ou mais novo, que transforma o Assembly em programa
- GCC, que também traz o ligador
- Python 3.12 ou mais novo, que faz o próprio asmlings funcionar

```sh
sudo dnf install nasm gcc python3              # Fedora
sudo apt install nasm gcc libc6-dev python3    # Debian e Ubuntu
```

## Como usar

```sh
git clone https://github.com/Rodrigoplima42/asmlings.git
cd asmlings
./asmlings
```

Na primeira vez, ele abre contando o que é Assembly. Depois, abra no editor o
arquivo que aparece na tela, dentro de `exercicios/`, e salve: a tela se atualiza
sozinha.

A pasta `exercicios/` é criada na primeira vez que você roda. Ela e o seu
progresso ficam só no seu computador: o git ignora os dois.

| Tecla | O que faz |
|---|---|
| `d` | mostra uma dica e explica o erro |
| `e` | explica a teoria do exercício |
| `x` | mostra o programa em câmera lenta: cada instrução e o que ela mudou |
| `b` | mostra os bytes que cada linha virou |
| `u` | do 53 em diante, com o exercício pronto, abre o seu shell |
| `n` / `p` | vai para o próximo / pula |
| `l` | mostra a lista e vai para o exercício que você escolher |
| `r` / `t` | recomeça o exercício / o curso todo |
| `i` | mostra de novo a introdução desta parte |
| `s` | sai |

`./asmlings ajuda` mostra os comandos que não precisam da tela, como
`./asmlings passos 12`.

## O que ele faz além de montar e rodar

- **Avisos reprovam.** O NASM só avisa sobre alguns enganos, como escrever
  `syscal` no lugar de `syscall`. Aqui eles contam como erro.
- **As quedas têm explicação.** Em vez de só "falha de segmentação", ele mostra a
  linha em que o programa caiu e o que costuma causar aquilo.
- **Um laço sem fim é interrompido** depois de 2 segundos.
- **Um número errado no `rax` não faz estrago.** Se o seu código pede ao Linux
  algo que o curso não usa, o programa é parado antes.

Isso não é uma proteção completa. A tecla `u` roda o seu shell sem nada disso, e
os comandos digitados nele mexem nos seus arquivos de verdade.

## Como mexer no conteúdo

- `conteudo/originais`, `solucoes`, `dicas` e `teoria`: um arquivo por exercício.
- `conteudo/introducoes`: a tela que abre uma parte do curso, com o nome da pasta.
- `lib/vigia.c`: roda o programa do aluno passo a passo, como um depurador. É
  compilado na primeira vez e sempre que muda.
- `src/executor.py`: monta, liga e roda o exercício.
- `src/explicador.py` e `src/queda.py`: a explicação de cada erro e de cada queda.

No cabeçalho de cada exercício, estes blocos valem de verdade:

- `Saída esperada` e `Código de saída esperado`: o que o programa mostra e o
  número com que ele termina, que é 0 se nada for dito.
- `Registradores esperados no fim` e `Memória esperada no fim`: os valores quando
  o programa chega ao rótulo `fim`.
- `Entrada do programa` e `Argumentos do programa`: o que ele recebe.
- `O arquivo X` e `O arquivo X no fim`: um arquivo que já existe, e como ele
  precisa ficar.
- `O C que usa este arquivo`: o programa em C que chama as funções do exercício.

Depois de mudar algo, rode `./asmlings validar`, ou `./asmlings validar 12 13`
para conferir só alguns.

`logo.svg` e `icone.svg` são a logo, com e sem o nome.

## Licença

[MIT](LICENSE). Você pode usar, modificar e distribuir à vontade, mantendo o aviso
da licença. O projeto é entregue como está, sem nenhuma garantia, e o autor não
se responsabiliza por problemas causados pelo uso.
