import os
import struct  # Para converter inteiros em bytes de forma portável
import time

from huffman_tree import calcular_frequencias, construir_arvore, gerar_codigos


# FUNÇÃO: escrever_cabecalho
# Serializa a tabela de frequências no ficheiro comprimido.
# Esta tabela é necessária para reconstruir a árvore na descompressão.

def escrever_cabecalho(ficheiro_saida, frequencias):
    """
    Escreve o cabeçalho no ficheiro comprimido.
    O cabeçalho contém toda a informação necessária para descomprimir.

    Formato:
        - 4 bytes: número total de símbolos únicos (big-endian)
        - Para cada símbolo:
            - 1 byte : o código ASCII/UTF-8 do símbolo
            - 4 bytes: a frequência do símbolo (big-endian, unsigned int)

    Parâmetros:
        ficheiro_saida (file): Ficheiro aberto em modo binário ('wb').
        frequencias   (dict) : Dicionário { símbolo: frequência }.
    """
    # Número de símbolos únicos (4 bytes, big-endian)
    num_simbolos = len(frequencias)
    ficheiro_saida.write(struct.pack('>I', num_simbolos))
    # '>I' = big-endian, unsigned int de 4 bytes

    # Escreve cada par (símbolo, frequência)
    for simbolo, freq in frequencias.items():
        # Guarda o símbolo como o seu codepoint Unicode (4 bytes).
        # Isto suporta qualquer caractere, incluindo UTF-8 multi-byte
        # como letras acentuadas (é, ã, ç) e emojis.
        # ord('é') = 233, ord('ç') = 231, etc.
        codepoint = ord(simbolo)
        ficheiro_saida.write(struct.pack('>I', codepoint))  # 4 bytes (codepoint Unicode)
        ficheiro_saida.write(struct.pack('>I', freq))        # 4 bytes (frequência)


# FUNÇÃO: texto_para_bits
# Converte o texto de entrada na sequência de bits de Huffman.

def texto_para_bits(texto, codigos):
    """
    Substitui cada caractere do texto pelo seu código de Huffman,
    gerando uma longa string de '0's e '1's.

    Exemplo:
        texto   = "ABC"
        codigos = {'A': '0', 'B': '10', 'C': '11'}
        resultado = "01011"   (concatenação dos códigos)

    Parâmetros:
        texto   (str) : O texto original a codificar.
        codigos (dict): Tabela { símbolo: código_binário }.

    Retorna:
        str: String com a sequência de bits (ex: "01001101...").
    """
    # Usa join para eficiência – evita concatenação de strings em loop
    return ''.join(codigos[caractere] for caractere in texto)


# FUNÇÃO: bits_para_bytes
# Converte a string de bits em bytes reais para escrita em disco.

def bits_para_bytes(string_bits):
    """
    Agrupa a string de bits em grupos de 8 e converte cada grupo
    num byte inteiro. Se o total de bits não for múltiplo de 8,
    adiciona '0's no final (padding) para completar o último byte.

    Parâmetros:
        string_bits (str): String de '0's e '1's.

    Retorna:
        tuple: (bytearray com os dados, int com o número de bits de padding)
    
    Exemplo:
        string_bits = "1011001"  (7 bits)
        padding = 1              (falta 1 bit para completar 8)
        string_bits preenchida = "10110010"
        byte resultante = 0b10110010 = 178
    """
    # Calcula quantos bits de padding são necessários para completar o último byte
    resto = len(string_bits) % 8
    padding = (8 - resto) % 8  # 0 se já for múltiplo de 8

    # Adiciona zeros de padding no final da string de bits
    string_bits_preenchida = string_bits + '0' * padding

    # Converte cada grupo de 8 bits num byte inteiro
    dados_bytes = bytearray()
    for i in range(0, len(string_bits_preenchida), 8):
        grupo = string_bits_preenchida[i:i + 8]  # 8 bits
        byte_valor = int(grupo, 2)                # converte binário para inteiro
        dados_bytes.append(byte_valor)

    return dados_bytes, padding


# FUNÇÃO: comprimir
# Função principal de compressão. Orquestra todo o processo.

def comprimir(caminho_entrada, caminho_saida):
    """
    Comprime um ficheiro de texto usando o Algoritmo de Huffman.

    Processo completo:
        1. Lê o ficheiro de entrada.
        2. Calcula as frequências de cada símbolo.
        3. Constrói a Árvore de Huffman.
        4. Gera os códigos binários de Huffman.
        5. Codifica o texto usando esses códigos.
        6. Converte a sequência de bits em bytes.
        7. Escreve o ficheiro comprimido.

    Parâmetros:
        caminho_entrada (str): Caminho para o ficheiro .txt original.
        caminho_saida   (str): Caminho para o ficheiro .huf a criar.

    Retorna:
        dict: Dicionário com estatísticas da compressão.
    
    Levanta:
        FileNotFoundError: Se o ficheiro de entrada não existir.
        ValueError        : Se o ficheiro de entrada estiver vazio.
    """
    tempo_inicio = time.time()

    # PASSO 1: Ler o ficheiro de entrada 
    print(f"\n  A ler ficheiro: {caminho_entrada}")

    if not os.path.exists(caminho_entrada):
        raise FileNotFoundError(f"Ficheiro não encontrado: {caminho_entrada}")

    with open(caminho_entrada, 'r', encoding='utf-8') as f:
        texto = f.read()

    if not texto:
        raise ValueError("O ficheiro de entrada está vazio. Não é possível comprimir.")

    tamanho_original = os.path.getsize(caminho_entrada)  # tamanho em bytes
    print(f"  Tamanho original: {tamanho_original} bytes ({tamanho_original/1024:.2f} KB)")

    # PASSO 2: Calcular frequências 
    print("  A calcular frequências dos símbolos...")
    frequencias = calcular_frequencias(texto)
    print(f"  Símbolos únicos encontrados: {len(frequencias)}")

    # PASSO 3: Construir Árvore de Huffman 
    print("  A construir Árvore de Huffman...")
    raiz = construir_arvore(frequencias)

    # PASSO 4: Gerar códigos binários 
    print("  A gerar códigos de Huffman...")
    codigos = gerar_codigos(raiz)

    # Mostra alguns códigos no terminal para visualização
    print("\n  Tabela de Códigos de Huffman (primeiros 10 símbolos):")
    print(f"  {'Símbolo':<12} {'Freq':>6}   {'Código'}")
    print("  " + "-" * 40)
    for simbolo, codigo in sorted(codigos.items(), key=lambda x: len(x[1]))[:10]:
        simbolo_repr = repr(simbolo).ljust(10)
        print(f"  {simbolo_repr:<12} {frequencias[simbolo]:>6}   {codigo}")

    # PASSO 5: Codificar o texto 
    print("\n  A codificar texto em bits...")
    string_bits = texto_para_bits(texto, codigos)
    print(f"  Total de bits codificados: {len(string_bits)}")

    # PASSO 6: Converter bits em bytes 
    dados_bytes, padding = bits_para_bytes(string_bits)
    print(f"  Padding adicionado: {padding} bit(s)")

    # PASSO 7: Escrever ficheiro comprimido 
    print(f"  A escrever ficheiro comprimido: {caminho_saida}")

    with open(caminho_saida, 'wb') as f:
        # 7a. Cabeçalho com tabela de frequências (para poder descomprimir)
        escrever_cabecalho(f, frequencias)

        # 7b. Número de bits de padding (1 byte)
        #     Necessário para saber quantos bits ignorar no último byte
        f.write(struct.pack('>B', padding))

        # 7c. Os dados comprimidos em si
        f.write(dados_bytes)

    # Calcular e apresentar estatísticas 
    tamanho_comprimido = os.path.getsize(caminho_saida)
    tempo_total = time.time() - tempo_inicio

    # Taxa de compressão: quanto o ficheiro reduziu em percentagem
    taxa_reducao = (1 - tamanho_comprimido / tamanho_original) * 100
    # Rácio de compressão: quantas vezes o ficheiro comprimido é menor
    racio = tamanho_original / tamanho_comprimido if tamanho_comprimido > 0 else 0

    estatisticas = {
        'tamanho_original'   : tamanho_original,
        'tamanho_comprimido' : tamanho_comprimido,
        'taxa_reducao'       : taxa_reducao,
        'racio'              : racio,
        'num_simbolos'       : len(frequencias),
        'total_bits'         : len(string_bits),
        'padding'            : padding,
        'tempo'              : tempo_total,
        'codigos'            : codigos,
    }

    return estatisticas
