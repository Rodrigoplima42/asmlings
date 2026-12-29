"""Explica em português, sem jargão, o que cada erro do NASM e cada queda querem dizer."""

import re

from executor import Situacao
from valores import PARTES


def explicar(resultado):
    """A explicação do erro, ou None se não houver uma."""
    match resultado.situacao:
        case Situacao.NAO_MONTA:
            return _explicar_erro(_causa_provavel(resultado.erros))
        case Situacao.CAIU:
            return QUEDAS.get(resultado.erro.codigo, "").strip() or None
        case Situacao.PASSOU:
            return None
    return OUTRAS[resultado.situacao].strip()


def _causa_provavel(erros):
    """É o primeiro erro, a não ser que outro da mesma linha diga mais do que ele."""
    primeiro = erros[0]
    da_linha = [erro for erro in erros if erro.linha == primeiro.linha]
    return next((erro for erro in da_linha if "comma, colon" in erro.mensagem or "string" in erro.mensagem), primeiro)


def _explicar_erro(erro):
    palavras = re.sub(r"""("[^"]*"|'[^']*')|;.*""", "", erro.trecho).replace(",", " ").split()
    instrucao = next((p.lower() for p in palavras if not p.endswith(":")), "")
    for padrao, explicacao in MENSAGENS:
        if achado := re.search(padrao, erro.mensagem):
            texto = explicacao(achado, erro, instrucao) if callable(explicacao) else explicacao
            if texto:
                return texto.strip()
    return None


def _nao_combinam(_, erro, instrucao):
    """O NASM diz a mesma frase para vários erros diferentes. Olhando a linha, dá para dizer mais."""
    linha = re.sub(r"""("[^"]*"|'[^']*')|;.*""", lambda m: m[1] or "", erro.trecho)
    operandos = [parte.strip() for parte in linha.strip().removeprefix(instrucao).split(",")] if instrucao else []
    operandos = [o for o in operandos if o]
    if sum("[" in operando for operando in operandos) == 2:
        return """
Uma instrução não mexe em dois lugares da memória ao mesmo tempo. Leve o valor primeiro para um
registrador, com um mov, e depois do registrador para o destino, com outro.
"""
    if instrucao in COM_DOIS and len(operandos) < 2:
        return f"""
O {instrucao} precisa de duas coisas, separadas por vírgula: o destino e a origem. Aqui só há uma.
"""
    if operandos and re.match(r"^-?\d", operandos[0]) and instrucao in COM_DOIS:
        return """
O primeiro lugar é o destino, onde o resultado fica, e um número não pode guardar nada. Ponha nele um
registrador ou um endereço entre colchetes.
"""
    destino = re.sub(r"^(?:byte|word|dword|qword)\s+", "", operandos[0], flags=re.IGNORECASE) if operandos else ""
    if instrucao in COM_DOIS and re.match(r"^[A-Za-z_.]", destino) and destino.lower() not in PARTES and not destino.startswith("xmm"):
        return f"""
O destino é {destino}, que sozinho é só um endereço, um número. Para mudar o que está guardado nele, ponha
colchetes em volta: [{destino}]
"""
    if instrucao == "mul" and len(operandos) > 1:
        return """
O mul leva um operando só: o outro é sempre o rax, e o resultado vai para o rdx e o rax. Para escolher os
dois, como no add, a instrução é o imul.
"""
    if instrucao in ("div", "idiv") and len(operandos) > 1:
        return f"""
O {instrucao} leva um operando só, que é o divisor. O número dividido é sempre o rdx junto com o rax.
"""
    if instrucao in ("div", "idiv", "mul"):
        return f"""
O {instrucao} não aceita um número direto. Ponha o número em um registrador antes e use o
registrador, como em {instrucao} rbx.
"""
    if instrucao in ("shl", "shr", "sar", "rol", "ror"):
        return f"""
A quantidade do {instrucao} é um número ou está no cl, e em nenhum outro registrador.
"""
    if instrucao == "syscall":
        return "O syscall vai sozinho na linha: o que ele precisa já está nos registradores."
    return """
O NASM conhece esta instrução, mas não com estes operandos. Quase sempre são tamanhos diferentes: rax
tem 64 bits, eax tem 32, ax tem 16 e al tem 8, e os dois lados precisam ser iguais.
"""


def _nao_definido(achado, erro, _):
    nome = achado[1]
    if nome.lower() in ("syscal", "syscalll", "sycall"):
        return "Falta uma letra: a instrução se chama syscall, com dois l no fim."
    if erro.trecho.find("//") >= 0:
        return "No NASM, um comentário começa com ponto e vírgula, e não com duas barras."
    if nome.startswith("."):
        return f"""
Não existe o rótulo {nome} nesta parte do código. Um rótulo que começa com ponto pertence ao rótulo sem
ponto que vem antes dele, e só dá para chegar lá de dentro dessa mesma parte.
"""
    return f"""
Nada neste arquivo se chama {nome}. Se era para ser um registrador ou uma instrução, confira as letras.
Se era o nome de um lugar, ele precisa estar escrito igual, com : ou com db, dq e afins na frente.
"""


def _desconhecida(achado, _, instrucao):
    # O NASM 3 cita a palavra, e o 2 só diz a linha.
    palavra = achado[1].split()[0] if achado[1] else instrucao
    if palavra.lower().startswith(("sec", "sek", "seg")):
        return "A palavra é section, seguida do nome da parte: .text para o código e .data para os dados."
    if not palavra:
        return """
Era para haver uma instrução aqui, e o NASM não reconheceu nenhuma. Confira as letras.
"""
    return f"O NASM não conhece a instrução {palavra}. Confira as letras."


def _nao_ligou(achado, *_):
    return f"""
O nome {achado[1]} foi pedido, mas ninguém o oferece. Se ele é deste arquivo, falta o global {achado[1]} no
começo ou o rótulo {achado[1]}: no lugar certo. Se é do C, confira as letras.
"""


COM_DOIS = ("mov", "add", "sub", "and", "or", "xor", "cmp", "test", "lea", "movzx", "movsx", "shl", "shr", "sar", "xchg")

# O trecho da mensagem e a explicação. Vale a primeira linha que combinar.
MENSAGENS = [
    (
        r"unterminated string",
        "Um texto foi aberto com aspas e a linha acabou sem fechá-las.",
    ),
    (
        r"comma, colon, decorator|comma, colon, or end of line|comma expected",
        """
Há algo a mais ou a menos entre as partes da linha. Costuma ser a vírgula que falta entre o destino e a
origem, como em mov rax, 5. Um comentário precisa de ponto e vírgula antes.
""",
    ),
    (r"alone on a line without a colon", lambda _, erro, __: f"""
O NASM não conhece {erro.trecho.split()[0]} e achou que fosse o nome de um lugar do código. Se era uma
instrução, confira as letras. Se é mesmo um rótulo, ponha : no fim.
"""),
    (r"symbol [`'](.+?)' not defined", _nao_definido),
    (r"(?:instruction expected, found|label or instruction expected|instruction expected)(?: [`'](.*)')?", _desconhecida),
    (r"instruction or prefix expected at start of line", "Esta linha não começa com um rótulo nem com uma instrução."),
    (
        r"operation size not specified",
        """
Quantos bytes da memória usar? Um endereço sozinho não diz, e aqui nenhum registrador do mesmo tamanho
diz por ele. Escreva o tamanho antes dos colchetes: byte (1), word (2), dword (4) ou qword (8).
""",
    ),
    (
        r"displacement size ignored",
        """
O tamanho está dentro dos colchetes. Ali só vai o endereço: a palavra byte, word, dword ou qword vem antes
deles.
""",
    ),
    (
        r"invalid operand type",
        """
Uma das partes não é algo que esta instrução aceite. Entre o destino e a origem vai uma vírgula, e as
contas com registradores só funcionam dentro de colchetes.
""",
    ),
    (
        r"high byte register",
        """
O ah, o bh, o ch e o dh não podem aparecer junto de um registrador de 64 bits, nem de r8 em diante. Use um
de 32 bits do outro lado: a metade de cima é zerada do mesmo jeito.
""",
    ),
    (r"no instruction for this cpu level", _nao_combinam),
    (r"invalid combination of opcode and operands", _nao_combinam),
    (
        r"mismatch in operand sizes|invalid operand sizes",
        """
Os tamanhos não combinam, ou faltou dizer quantos bytes ler da memória. Escreva byte, word, dword ou
qword antes dos colchetes.
""",
    ),
    (
        r"not (?:valid with 32-bit operand size|supported in 64-bit mode)",
        """
Esta instrução não aceita um registrador de 32 bits. Na pilha, só entram e saem os de 64, que começam
com r: rax no lugar de eax.
""",
    ),
    (r"expecting \] |expecting \]|expecting `?\]", "Falta o ] que fecha o endereço."),
    (r"expecting [`']?\)", "Falta o ) que fecha a conta."),
    (
        r"invalid effective address|invalid (?:64|32)-bit effective address",
        """
Este endereço não cabe em uma instrução. Entre colchetes, pode ir no máximo um nome ou número, mais um
registrador, mais outro registrador vezes 1, 2, 4 ou 8.
""",
    ),
    (
        r"exceeds bounds",
        """
O número não cabe no destino. Em 1 byte cabe até 255, em 2 até 65535 e em 4 até uns 4 bilhões. Só um mov
para um registrador de 64 bits aceita um número maior que isso.
""",
    ),
    (r"character constant too long", "Em um registrador de 64 bits cabem só 8 letras."),
    (
        r"(?:label|symbol) [`'](.+?)' (?:inconsistently )?(?:re|al)",
        lambda achado, *_: f"O nome {achado[1]} foi usado em dois lugares. Troque um deles.",
    ),
    (
        r"cannot find entry symbol",
        """
O Linux procura o rótulo _start para saber por onde começar, e não achou. Ele precisa existir no código,
como _start: e ser anunciado no começo do arquivo, com global _start.
""",
    ),
    (r"undefined reference to '(.+)'", _nao_ligou),
    (
        r"expression syntax error|expecting expression|not a (?:constant|simple)|invalid numeric",
        "O NASM esperava aqui um número, um registrador ou um nome, e não entendeu o que achou.",
    ),
    (r"no operand for data", "Faltou dizer o que guardar, depois do db, dw, dd ou dq."),
    (r"attempt to (?:initialize|define)|initialized .*nobits|in (?:the )?BSS", """
A parte .bss só reserva lugar, sem dizer o que há nele. Use resb, resd ou resq, ou passe a linha para a
parte .data.
"""),
    (r".", "O NASM não entendeu esta linha. Compare-a com as outras do arquivo que usam a mesma instrução."),
]

QUEDAS = {
    "passou_do_fim": """
O processador não sabe onde o seu programa acaba: ele só vai para a próxima instrução. Aqui ele passou
da última e tentou executar o que havia depois. Todo programa precisa pedir ao Linux para sair, e toda
função precisa de um ret.
""",
    "salto_perdido": """
O programa foi parar em um lugar que não tem código. Em geral foi um ret: ele tira da pilha o endereço
para onde voltar, e no topo havia outra coisa. Isso acontece quando falta ou sobra um pop antes dele, ou
quando se usa ret onde ninguém deu call, como no _start.
""",
    "divisao": """
O div parou o programa. Ou o divisor era zero, ou o resultado não cabia no rax. O número dividido é o rdx
junto com o rax, então, com lixo no rdx, ele fica enorme. Zere o rdx antes de um div, e use cqo antes de
um idiv.
""",
    "instrucao": """
O processador encontrou bytes que não são uma instrução dele. Costuma acontecer quando o programa vai
parar no meio dos dados.
""",
    "parada": "O int3 é a instrução que um depurador usa para parar o programa. Fora de um, ela o derruba.",
    "endereco_pequeno": """
Entre colchetes vai um endereço, e o que havia ali era um número pequeno demais para ser um. Em geral, o
registrador estava com um valor, e não com o endereço dele, ou foi zerado antes da hora.
""",
    "endereco_errado": """
Este pedaço da memória não pertence ao programa. Confira a conta que chega ao endereço: um laço que não
para na hora certa, um registrador que mudou no caminho, ou a multiplicação pelo tamanho errado.
""",
    "endereco_impossivel": """
O que havia no registrador nem sequer é um endereço possível. Ele deve ter ficado com um valor de outra
coisa, como letras ou o resultado de uma conta.
""",
    "escreveu_no_codigo": """
O destino do mov era o endereço de uma instrução. O Linux não deixa um programa mudar o próprio código. Os
dados que mudam ficam na parte .data ou na .bss.
""",
    "so_leitura": """
Este lugar pode ser lido, mas não mudado. Os dados que mudam ficam na parte .data ou na .bss, e não na
.rodata.
""",
    "pilha_acabou": """
A pilha tem um tamanho, uns 8 MB, e ele acabou. Quase sempre é uma função que chama a si mesma sem nunca
chegar ao caso em que para, ou um push dentro de um laço, sem o pop.
""",
    "desalinhada": """
As funções do C contam com o rsp múltiplo de 16 na hora do call. Cada push e cada call mudam o rsp em 8,
então, dentro de uma função, ele começa fora do lugar. Um push a mais, ou um sub rsp, 8, resolve.
""",
    "dentro_do_c": """
A queda foi dentro de uma função do C, mas a causa costuma ser o que ela recebeu. Confira os registradores
antes do call: rdi, rsi, rdx, rcx, r8 e r9, nesta ordem. Um texto vai como endereço.
""",
    "chamada": """
O número da chamada vai no rax, e o que estava lá não era o de nenhuma que o curso usa. Lembre que o
syscall devolve a resposta no próprio rax, então o número precisa ser posto de novo a cada vez.
""",
    "int80": """
O int 0x80 aparece em muito material antigo. Ele é de quando os programas eram de 32 bits: os números das
chamadas e os registradores são outros. Em 64 bits, use syscall.
""",
    "processos": """
O fork cria um processo novo, e os dois continuam do mesmo ponto. Se o filho não sair depois de fazer o
que devia, ele volta ao laço e cria outros, que criam outros. O vigia parou tudo antes que travasse a
máquina.
""",
    "sinal": "O Linux encerrou o programa por causa de algo que ele não podia fazer.",
}

OUTRAS = {
    Situacao.NAO_CHEGOU: """
Os valores são conferidos quando o programa passa pelo rótulo fim:, e desta vez ele terminou por outro
caminho. Confira para onde vão os saltos e se o fim: ainda está no arquivo.
""",
    Situacao.VALOR_ERRADO: """
O programa terminou sem cair, mas algum valor não ficou como o cabeçalho pede. A tecla x mostra o que cada
instrução mudou, na ordem: procure a primeira em que o valor não é o que você esperava.
""",
    Situacao.SAIDA_DIFERENTE: """
O que o programa escreveu não é o que o cabeçalho pede. Confira o endereço e a quantidade de bytes do que
foi escrito. A tecla x mostra o que cada instrução mudou.
""",
    Situacao.CODIGO_DIFERENTE: """
O código de saída é o que está no rdi na hora da chamada 60, e diz a quem chamou se deu tudo certo. Zero
quer dizer que sim.
""",
    Situacao.NAO_TERMINA: """
O programa não parou sozinho e precisei encerrá-lo. Procure um laço que nunca sai: o contador não muda, a
comparação nunca dá o que o salto espera, ou algo dentro do laço estraga o registrador do contador.
""",
}
