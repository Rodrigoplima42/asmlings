"""Descobre, pelo que o vigia viu, o que derrubou o programa e em que linha."""

import signal

SEM_ENDERECO = 128  # o processador recusou, mas não disse qual era o endereço
PROIBIDO = 2  # o endereço existe, mas não para isto
PAGINA = 4096


def ler(relatorio, montado):
    """(tipo, mensagem, linha), ou None se o programa não caiu. A linha é 0 se não dá para saber."""
    registradores = relatorio.get("registradores", {})
    aqui = registradores.get("rip", 0)
    if "chamada" in relatorio:
        numero = int(relatorio["chamada"])
        return "chamada", f"o rax tinha {numero}, e o syscall pediu ao Linux algo que este curso não usa", montado.linha_de(aqui)
    if "int80" in relatorio:
        return "int80", "o int 0x80 é o jeito antigo, de 32 bits, de chamar o Linux", montado.linha_de(aqui)
    if "processos" in relatorio:
        return "processos", "o programa criou processos demais", _linha_do(montado, "syscall")
    if "sinal" not in relatorio:
        return None

    numero, detalhe, endereco = relatorio["sinal"].split()
    numero, detalhe, endereco = int(numero), int(detalhe), int(endereco, 16)
    if not registradores:
        return "sinal", f"o programa foi encerrado pelo sinal {numero}", 0
    if not montado.no_texto(aqui):
        return _fora_do_codigo(aqui, detalhe, registradores, relatorio.get("pilha", []), montado)

    linha = montado.linha_de(aqui)
    match numero:
        case signal.SIGFPE:
            return "divisao", f"a divisão não deu certo, com rdx = {registradores['rdx']} e rax = {registradores['rax']}", linha
        case signal.SIGILL:
            return "instrucao", "o processador não conhece esta instrução", linha
        case signal.SIGTRAP:
            return "parada", "o programa parou em um int3", linha
    return *_acesso(endereco, detalhe, registradores, montado), linha


def _fora_do_codigo(aqui, detalhe, registradores, pilha, montado):
    fim = max((fim for _, fim in montado.texto), default=0)
    if fim <= aqui < fim + PAGINA:
        ultima = max(montado.linhas.values(), default=0) if len(montado.texto) == 1 else 0
        return "passou_do_fim", "o programa passou da última instrução e continuou andando", ultima
    # Em uma função do C, a linha é a da chamada que levou a ela.
    if pilha and aqui > fim:
        linha = montado.linha_de(pilha[0] - 1)
        if detalhe == SEM_ENDERECO:
            return "desalinhada", "a função do C caiu porque a pilha não estava alinhada", linha
        return "dentro_do_c", "a função do C caiu com o que recebeu", linha
    return "salto_perdido", f"o programa saltou para 0x{aqui:x}, onde não há código", 0


def _acesso(endereco, detalhe, registradores, montado):
    if detalhe == SEM_ENDERECO:
        return "endereco_impossivel", "o endereço usado nesta linha não pode existir"
    if detalhe == PROIBIDO:
        if montado.no_texto(endereco):
            return "escreveu_no_codigo", "o programa tentou escrever em cima do próprio código"
        return "so_leitura", f"o endereço 0x{endereco:x} é só para leitura"
    if abs(endereco - registradores["rsp"]) <= PAGINA:
        return "pilha_acabou", "a pilha acabou"
    if endereco < PAGINA:
        return "endereco_pequeno", f"o programa tentou usar o endereço {endereco}, que não existe"
    return "endereco_errado", f"o programa tentou usar o endereço 0x{endereco:x}, que não é dele"


def _linha_do(montado, instrucao):
    usos = [linha for linha in montado.linhas.values() if instrucao in montado.trecho(linha)]
    return usos[0] if usos else 0
