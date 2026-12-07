"""Constantes de domínio compartilhadas entre rotas e serviços."""

STATUS_VALIDOS = {"novo", "contatado", "respondeu", "qualificado", "fechado", "ignorado"}
STATUS_QUE_ENCERRAM_FOLLOWUP = {"fechado", "ignorado"}

DIAS_PARA_LEAD_DIFICIL = 5

# Estágios da negociação que a IA do agente pode devolver
ESTAGIOS_NEGOCIACAO = [
    "primeiro_contato",
    "descoberta",
    "interesse",
    "objecao",
    "negociacao",
    "fechamento",
    "esfriou",
    "desistencia",
]
ESTAGIO_NEGOCIACAO_PADRAO = "descoberta"

MAX_CARACTERES_OBSERVACOES = 5000
MAX_CARACTERES_TAGS = 500
MAX_CARACTERES_TITULO_TEMPLATE = 100
MAX_CARACTERES_TEXTO_TEMPLATE = 3000

# Análise de conversa (WhatsApp Bot)
MAX_MENSAGENS_NO_PROMPT = 40
MAX_CARACTERES_LEITURA_ANALISE = 600
MAX_CARACTERES_OBJETIVO_ANALISE = 300
MAX_CARACTERES_RESPOSTA_SUGERIDA = 2000
MAX_ITENS_EVITAR = 5
MAX_CARACTERES_ITEM_EVITAR = 200
