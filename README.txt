================================================================
  COMPRESSOR DE ARQUIVOS – ALGORITMO DE HUFFMAN
  Sistemas Multimédia | Universidade do Mindelo – 2.º Ano LEI
================================================================

DESCRIÇÃO
─────────
Aplicação de compressão e descompressão de ficheiros de texto
implementada em Python, utilizando o Algoritmo de Huffman
(codificação de entropia sem perdas).

ESTRUTURA DO PROJETO
────────────────────
huffman_project/
│
├── main.py           → Ponto de entrada (interface CLI)
├── huffman_tree.py   → Árvore de Huffman e geração de códigos
├── compressor.py     → Módulo de compressão
├── decompressor.py   → Módulo de descompressão
└── README.txt        → Este ficheiro

REQUISITOS
──────────
• Python 3.7 ou superior
• Sem bibliotecas externas (apenas módulos da stdlib: heapq, struct, os, sys)

COMO UTILIZAR
─────────────

1. DEMONSTRAÇÃO (sem ficheiros externos):
   python main.py demo

2. COMPRIMIR um ficheiro de texto:
   python main.py comprimir meu_texto.txt meu_texto.huf

3. DESCOMPRIMIR um ficheiro:
   python main.py descomprimir meu_texto.huf recuperado.txt

4. VER INFORMAÇÕES de um ficheiro comprimido:
   python main.py info meu_texto.huf

5. AJUDA:
   python main.py --ajuda

EXEMPLO DE SESSÃO COMPLETA
───────────────────────────
  $ python main.py comprimir artigo.txt artigo.huf
  Tamanho original  :      25600 bytes  (25.00 KB)
  Tamanho comprimido:      14643 bytes  (14.30 KB)
  Redução           :       42.8 %
  Rácio             :       1.75 x

  $ python main.py descomprimir artigo.huf artigo_rec.txt
  ✅ INTEGRIDADE CONFIRMADA: ficheiro recuperado é idêntico ao original!

COMO FUNCIONA (resumo)
──────────────────────
1. Conta a frequência de cada caractere no texto.
2. Constrói uma Árvore Binária de Huffman:
   • Símbolos mais frequentes → ramos mais curtos (códigos menores)
   • Símbolos menos frequentes → ramos mais longos (códigos maiores)
3. Gera uma tabela de códigos binários (prefixo livre).
4. Substitui cada caractere pelo seu código Huffman.
5. Guarda a tabela de frequências no cabeçalho do ficheiro .huf
   (necessária para descomprimir).

FORMATO DO FICHEIRO .HUF
─────────────────────────
┌─────────────────────────────────────────────────────┐
│ 4 bytes   │ Número de símbolos únicos (N)           │
│ N×5 bytes │ Tabela: (1 byte símbolo + 4 bytes freq) │
│ 1 byte    │ Bits de padding no último byte           │
│ Variável  │ Dados comprimidos em Huffman             │
└─────────────────────────────────────────────────────┘

================================================================
