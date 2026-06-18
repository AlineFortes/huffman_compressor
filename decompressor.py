import os
import struct
import time

from huffman_tree import construir_arvore


# FUNÇÃO: ler_cabecalho
# Lê e interpreta o cabeçalho do ficheiro comprimido.

def ler_cabecalho(ficheiro_entrada):
    """
    Lê o cabeçalho do ficheiro comprimido e reconstrói
    o dicionário de frequências original.

    O cabeçalho foi escrito pelo compressor com este formato:
        - 4 bytes: número de símbolos únicos (N)
        - N × 5 bytes: (1 byte símbolo + 4 bytes frequência)

    Parâmetros:
        ficheiro_entrada (file): Ficheiro .huf aberto em modo binário ('rb').

    Retorna:
        dict: Dicionário { símbolo: frequência } idêntico ao original.
    
    Levanta:
        ValueError: Se o cabeçalho estiver corrompido ou truncado.
    """
    # Lê o número de símbolos únicos (4 bytes, big-endian)
    dados_num = ficheiro_entrada.read(4)
    if len(dados_num) < 4:
        raise ValueError("Ficheiro .huf inválido: cabeçalho truncado.")

    num_simbolos = struct.unpack('>I', dados_num)[0]
    # '>I' = big-endian unsigned int de 4 bytes

    if num_simbolos == 0:
        raise ValueError("Ficheiro .huf inválido: nenhum símbolo no cabeçalho.")

    frequencias = {}

    # Lê cada entrada da tabela de frequências
    for _ in range(num_simbolos):
        # 4 bytes para o codepoint Unicode do símbolo
        dados_simbolo = ficheiro_entrada.read(4)
        # 4 bytes para a frequência
        dados_freq = ficheiro_entrada.read(4)

        if len(dados_simbolo) < 4 or len(dados_freq) < 4:
            raise ValueError("Ficheiro .huf inválido: tabela de frequências corrompida.")

        # Desempacota o codepoint Unicode e converte de volta para caractere
        codepoint = struct.unpack('>I', dados_simbolo)[0]
        frequencia = struct.unpack('>I', dados_freq)[0]

        # chr() converte o codepoint Unicode de volta para o caractere original
        # chr(233) = 'é', chr(231) = 'ç', etc.
        simbolo = chr(codepoint)

        frequencias[simbolo] = frequencia

    return frequencias


# FUNÇÃO: bytes_para_bits
# Converte os bytes do ficheiro comprimido em string de bits.

def bytes_para_bits(dados_bytes, padding):
    """
    Converte um bytearray em string de '0's e '1's,
    removendo os bits de padding do final.

    Parâmetros:
        dados_bytes (bytes) : Os bytes do ficheiro comprimido.
        padding     (int)   : Quantos bits no final são padding (0-7).

    Retorna:
        str: String de bits correspondente aos dados reais (sem padding).
    
    Exemplo:
        dados_bytes = bytes([178])  → 0b10110010 → "10110010"
        padding = 1
        resultado = "1011001"  (remove 1 bit do fim)
    """
    # Converte cada byte numa string de 8 bits com zeros à esquerda
    # f'{byte:08b}' garante sempre 8 dígitos (ex: 5 → "00000101")
    todos_os_bits = ''.join(f'{byte:08b}' for byte in dados_bytes)

    # Remove os bits de padding do final
    if padding > 0:
        todos_os_bits = todos_os_bits[:-padding]

    return todos_os_bits


# FUNÇÃO: decodificar_bits
# Percorre a árvore de Huffman bit a bit para recuperar o texto.

def decodificar_bits(string_bits, raiz):
    """
    Decodifica a sequência de bits percorrendo a Árvore de Huffman.

    Algoritmo:
        - Começa sempre na raiz da árvore.
        - Para cada bit:
            - '0' → vai para o filho esquerdo
            - '1' → vai para o filho direito
        - Quando chega a um nó folha → encontrou um símbolo!
            - Adiciona o símbolo ao texto recuperado.
            - Volta à raiz para decodificar o próximo símbolo.
        - Repete até processar todos os bits.

    Parâmetros:
        string_bits (str)      : Sequência de bits a decodificar.
        raiz        (NoHuffman): Raiz da Árvore de Huffman reconstruída.

    Retorna:
        str: O texto original recuperado.
    
    Levanta:
        ValueError: Se os bits não corresponderem a uma codificação válida.
    """
    texto_recuperado = []  # Usamos lista para eficiência (append é O(1))
    no_atual = raiz        # Começamos sempre na raiz

    for i, bit in enumerate(string_bits):
        # Navega na árvore conforme o bit atual
        if bit == '0':
            no_atual = no_atual.esquerdo
        elif bit == '1':
            no_atual = no_atual.direito
        else:
            raise ValueError(f"Bit inválido '{bit}' na posição {i}.")

        # Verifica se chegou a um nó folha (símbolo encontrado)
        if no_atual.eh_folha():
            texto_recuperado.append(no_atual.simbolo)
            # Volta à raiz para começar a decodificar o próximo símbolo
            no_atual = raiz

    # Verifica se terminou exatamente num símbolo completo
    # (se no_atual != raiz aqui, significa que os bits estão incompletos)
    if no_atual != raiz and not no_atual.eh_folha():
        raise ValueError("Sequência de bits incompleta: ficheiro pode estar corrompido.")

    # Junta todos os símbolos numa única string
    return ''.join(texto_recuperado)


# FUNÇÃO: descomprimir
# Função principal de descompressão. Orquestra todo o processo.

def descomprimir(caminho_entrada, caminho_saida):
    """
    Descomprime um ficheiro .huf e recupera o conteúdo original.

    Processo:
        1. Abre o ficheiro .huf em modo binário.
        2. Lê o cabeçalho → recria a tabela de frequências.
        3. Reconstrói a Árvore de Huffman (idêntica à da compressão).
        4. Lê o byte de padding.
        5. Lê os dados comprimidos e converte em string de bits.
        6. Percorre a árvore bit a bit → recupera o texto.
        7. Escreve o texto recuperado no ficheiro de saída.

    Parâmetros:
        caminho_entrada (str): Caminho para o ficheiro .huf comprimido.
        caminho_saida   (str): Caminho para o ficheiro de texto a recuperar.

    Retorna:
        dict: Dicionário com estatísticas da descompressão.
    
    Levanta:
        FileNotFoundError: Se o ficheiro .huf não existir.
        ValueError        : Se o ficheiro estiver corrompido.
    """
    tempo_inicio = time.time()

    print(f"\n  A ler ficheiro comprimido: {caminho_entrada}")

    if not os.path.exists(caminho_entrada):
        raise FileNotFoundError(f"Ficheiro não encontrado: {caminho_entrada}")

    with open(caminho_entrada, 'rb') as f:

        # PASSO 1: Ler cabeçalho 
        print("  A ler cabeçalho e tabela de frequências...")
        frequencias = ler_cabecalho(f)
        print(f"  Símbolos únicos encontrados no cabeçalho: {len(frequencias)}")

        # PASSO 2: Reconstruir a Árvore de Huffman 
        # A árvore reconstruída será IDÊNTICA à original, pois as frequências
        # são as mesmas → os códigos gerados serão os mesmos → descompressão correta
        print("  A reconstruir Árvore de Huffman...")
        raiz = construir_arvore(frequencias)

        # PASSO 3: Ler padding 
        # O compressor guardou quantos bits extra foram adicionados no fim
        dados_padding = f.read(1)
        if len(dados_padding) < 1:
            raise ValueError("Ficheiro .huf inválido: byte de padding em falta.")
        padding = struct.unpack('>B', dados_padding)[0]
        print(f"  Padding a remover: {padding} bit(s)")

        # PASSO 4: Ler dados comprimidos 
        print("  A ler dados comprimidos...")
        dados_bytes = f.read()  # Lê o resto do ficheiro

    if not dados_bytes:
        raise ValueError("Ficheiro .huf inválido: sem dados comprimidos.")

    print(f"  Bytes de dados lidos: {len(dados_bytes)}")

    # PASSO 5: Converter bytes em bits 
    print("  A converter bytes em bits...")
    string_bits = bytes_para_bits(dados_bytes, padding)
    print(f"  Total de bits (sem padding): {len(string_bits)}")

    # PASSO 6: Decodificar bits → texto 
    print("  A decodificar bits com a Árvore de Huffman...")
    texto_recuperado = decodificar_bits(string_bits, raiz)

    # PASSO 7: Escrever ficheiro de saída 
    print(f"  A escrever ficheiro recuperado: {caminho_saida}")
    with open(caminho_saida, 'w', encoding='utf-8') as f:
        f.write(texto_recuperado)

    # Calcular estatísticas 
    tempo_total = time.time() - tempo_inicio
    tamanho_comprimido = os.path.getsize(caminho_entrada)
    tamanho_recuperado = os.path.getsize(caminho_saida)

    estatisticas = {
        'tamanho_comprimido' : tamanho_comprimido,
        'tamanho_recuperado' : tamanho_recuperado,
        'num_simbolos'       : len(frequencias),
        'total_bits'         : len(string_bits),
        'caracteres'         : len(texto_recuperado),
        'tempo'              : tempo_total,
    }

    return estatisticas
