# Sistema de Extração de Domínios para Bloqueio Regulatório

Sistema web avançado para extração automática de domínios a partir de ofícios em PDF, com geração de listas de bloqueio e relatórios técnicos para provedores de internet.

## Funcionalidades

### Extração e Processamento
- ✅ **Upload múltiplo de PDFs** (processamento em lote)
- ✅ Extração de texto de PDFs
- ✅ Detecção automática de domínios via regex
- ✅ Normalização de domínios (remove http, https, www, caminhos, portas)
- ✅ **Filtragem de domínios** (remove .gov, .edu, .mil, institucionais)
- ✅ Remoção de duplicatas

### Análise Avançada
- ✅ **Detecção de subdomínios** e classificação (root vs subdomain)
- ✅ **Identificação de domínios relacionados** (agrupamento por similaridade)
- ✅ **Múltiplos IPs por domínio** (listagem completa de registros A)
- ✅ Resolução DNS com timeout configurável

### Relatórios e Exportação
- ✅ Geração de arquivo `.txt` com lista de bloqueio
- ✅ **Relatório técnico em PDF** com análise completa
- ✅ Estatísticas detalhadas da análise

## Estrutura do Projeto

```
syscompliance/
├── app/
│   ├── main.py                     # Aplicação FastAPI (rotas e endpoints)
│   ├── pdf_parser.py               # Extração de texto de PDFs (pdfplumber)
│   ├── domain_extractor.py         # Detecção de domínios via regex
│   ├── domain_normalizer.py        # Normalização de domínios (urllib.parse)
│   ├── domain_filter.py            # Filtragem de domínios (.gov, .edu, etc.)
│   ├── domain_cluster.py           # NOVO: Agrupamento de domínios similares
│   ├── dns_resolver.py             # Resolução DNS com múltiplos IPs
│   ├── report_generator.py         # NOVO: Geração de relatórios PDF
│   └── blocking_list_generator.py  # Geração da lista de bloqueio
├── templates/
│   ├── index.html                  # Página de upload múltiplo
│   └── result.html                 # Resultados com estatísticas e clusters
├── requirements.txt                # Dependências Python
└── README.md                       # Este arquivo
```

## Pipeline de Processamento

```
Upload de PDFs
    ↓
Para cada PDF:
    ├── Extrair texto
    ├── Extrair domínios com regex
    └── Normalizar domínios
    ↓
Filtrar domínios ignorados (.gov, .edu, etc.)
    ↓
Remover duplicatas
    ↓
Classificar tipo (root/subdomain)
    ↓
Identificar domínios relacionados (clustering)
    ↓
Resolver IPs via DNS (todos os registros A)
    ↓
Exibir resultados com estatísticas
    ↓
Gerar lista de bloqueio (.txt) ou relatório (PDF)
```

## Módulos

### `pdf_parser.py`
Extrai texto de arquivos PDF usando `pdfplumber`.
- `extract_text_from_pdf(file_path)` - Extrai texto de arquivo em disco
- `extract_text_from_pdf_bytes(file_content)` - Extrai texto de bytes (upload)

### `domain_extractor.py`
Identifica domínios em texto usando expressões regulares.

**Regex utilizado:**
```python
DOMAIN_PATTERN = re.compile(
    r'\b(?:https?://)?'           # Protocolo opcional
    r'(?:www\.)?'                 # www opcional
    r'([a-zA-Z0-9]...'            # Domínio principal
    r'\.[a-zA-Z]{2,})'            # TLD
    r'(?::\d+)?'                  # Porta opcional
    r'(?:/[^\s]*)?'               # Caminho opcional
    r'\b',
    re.IGNORECASE
)
```

**Exemplos de detecção:**
| Entrada | Domínio Extraído |
|---------|-----------------|
| `https://sitepirata.com/player` | `sitepirata.com` |
| `http://www.sitepirata.com` | `sitepirata.com` |
| `sitepirata.com/login` | `sitepirata.com` |
| `sitepirata.com:8080` | `sitepirata.com` |

### `domain_normalizer.py`
Normaliza domínios removendo protocolos, prefixos www, portas e caminhos.
- Usa `urllib.parse.urlparse` para parsing
- Remove duplicatas usando `set`

### `domain_filter.py`
Filtra domínios que não devem ser considerados para bloqueio.

**Domínios ignorados:**
- Específicos: `anatel.gov.br`, `gov.br`
- Padrões TLD: `.gov`, `.gov.br`, `.mil`, `.edu`, `.edu.br`, `.jus.br`

**Exemplos:**
- `portal.anatel.gov.br` → ignorado
- `site.gov` → ignorado
- `universidade.edu` → ignorado
- `sitepirata.com` → mantido

### `domain_cluster.py` (NOVO)
Identifica domínios relacionados e classifica tipos.

**Funcionalidades:**
- `calculate_similarity(domain1, domain2)` - Calcula similaridade textual
- `find_similar_domains(domains)` - Encontra grupos de domínios similares
- `cluster_domains(domains)` - Agrupa domínios relacionados
- `get_domain_type(domain)` - Classifica como 'root' ou 'subdomain'
- `get_root_domain(domain)` - Extrai domínio raiz
- `generate_subdomain_variations(domain)` - Gera variações comuns (www, api, cdn, etc.)

**Exemplo de clustering:**
```
Entrada: ["filmesgratis1.com", "filmesgratis2.com", "filmesgratis3.com"]
Saída: Grupo com 3 domínios similares
```

### `dns_resolver.py`
Resolve domínios para endereços IP usando DNS.
- Timeout: 2s por query, 3s lifetime
- `resolve_domain(domain)` - Retorna primeiro IP
- `resolve_domain_all_ips(domain)` - Retorna **todos os IPs**
- `resolve_domains_with_source(domains_with_source)` - Preserva origem

**Exemplo de múltiplos IPs:**
```
site.com → 104.21.12.3, 172.67.11.5
```

### `report_generator.py` (NOVO)
Gera relatórios técnicos em PDF.

**Conteúdo do relatório:**
- Data da análise
- Número de documentos analisados
- Estatísticas (domínios raiz, subdomínios, ignorados)
- Grupos de domínios relacionados
- Tabela completa com domínios, IPs e tipo
- Lista de bloqueio formatada

### `blocking_list_generator.py`
Gera arquivos de lista de bloqueio no formato `.txt`.
- Um domínio por linha

### `main.py`
Aplicação FastAPI com endpoints:
- `GET /` - Página inicial com upload múltiplo
- `POST /process` - Processa PDFs com análise completa
- `POST /download-blocking-list` - Gera `.txt` para download
- `POST /download-report` - Gera relatório PDF

## Instalação e Execução

### Pré-requisitos
- Python 3.11+
- pip

### Passos

1. **Ative o ambiente virtual:**
```bash
# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Windows (CMD)
.\venv\Scripts\activate
```

2. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

3. **Execute o servidor:**
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. **Acesse no navegador:**
```
http://localhost:8000
```

## Exemplo de Uso

1. Acesse `http://localhost:8000`
2. Selecione **múltiplos PDFs** (Ctrl + clique)
3. Clique em "Processar Documentos"
4. Visualize:
   - **Estatísticas** no topo (domínios únicos, PDFs, raiz, subdomínios, ignorados)
   - **Tabela** com domínio, IP(s), tipo e origem
   - **Clusters** de domínios relacionados
5. Clique em:
   - **"🚀 Preparar Bloqueio"** → Baixa `lista_bloqueio.txt`
   - **"📄 Gerar Relatório"** → Baixa `relatorio_tecnico.pdf`

## Interface de Resultados

### Estatísticas Exibidas
| Métrica | Descrição |
|---------|-----------|
| Domínios Únicos | Total após deduplicação e filtragem |
| PDFs Analisados | Quantidade de documentos processados |
| Domínios Raiz | Domínios principais (sem subdomínios) |
| Subdomínios | Domínios com prefixos (api., cdn., etc.) |
| Ignorados | Domínios .gov/.edu/.mil filtrados |

### Classificação de Domínios
- **Root**: Domínio principal (ex: `sitepirata.com`)
- **Subdomain**: Subdomínio (ex: `player.sitepirata.com`)

### Detecção de Relacionados
O sistema identifica padrões como:
- `filmesgratis1.com`, `filmesgratis2.com`, `filmesgratis3.com`
- `site-hd.com`, `site-fullhd.com`, `site-4k.com`

## Formato da Lista de Bloqueio

```
sitepirata.com
blocked-site.org
another-domain.net
streaming-illegal.tv
player.sitepirata.com
cdn.sitepirata.com
```

## Formato do Relatório PDF

O relatório técnico inclui:
1. **Cabeçalho** com título e data
2. **Estatísticas** da análise
3. **Grupos de domínios relacionados**
4. **Tabela completa** com domínios, IPs, tipo e origem
5. **Lista de bloqueio** formatada

## Observações Importantes

⚠️ **Este sistema NÃO executa bloqueios de rede.** Ele apenas gera listas e relatórios.

⚠️ A resolução DNS pode falhar para domínios inexistentes ou indisponíveis.

⚠️ Domínios com múltiplos IPs listam todos os registros encontrados.

## Tecnologias

| Componente | Tecnologia |
|------------|-----------|
| Framework web | FastAPI |
| Template engine | Jinja2 |
| PDF parsing | pdfplumber |
| DNS resolution | dnspython |
| Relatório PDF | fpdf2 |
| Servidor | Uvicorn (ASGI) |
| Similaridade | difflib (stdlib) |

## Próximos Passos (Sugestões)

- [ ] Autenticação de usuários e histórico por cliente
- [ ] Exportação CSV/JSON além de TXT e PDF
- [ ] Validação whois para domínios
- [ ] Integração com APIs de blacklist (VirusTotal, etc.)
- [ ] Agendamento de re-validação periódica
- [ ] Dashboard com estatísticas históricas
- [ ] API REST para integração com sistemas externos
- [ ] Suporte a OCR para PDFs escaneados
