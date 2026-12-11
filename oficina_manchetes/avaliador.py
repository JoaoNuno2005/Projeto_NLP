import json

from ollama import chat
from pydantic import BaseModel, Field


MODELO = "qwen2.5:3b"



class Avaliacao(BaseModel):
    ideia_principal: int = Field(ge=0, le=2)
    fidelidade: int = Field(ge=0, le=2)
    justificacao: str = Field(min_length=1)


INSTRUCOES = """
És um avaliador de manchetes jornalísticas em português europeu.
Lê a notícia e a manchete do jogador. Usa apenas os factos da notícia.

Avalia os dois critérios de forma independente.

Ideia principal:
2 = a manchete comunica claramente o acontecimento principal.
1 = identifica o assunto, mas deixa o acontecimento vago ou incompleto.
0 = omite o acontecimento ou destaca apenas um pormenor secundário.

Fidelidade:
2 = todas as afirmações da manchete são sustentadas pela notícia.
1 = a formulação é ambígua e admite uma interpretação sem apoio no texto.
0 = a manchete contradiz a notícia ou apresenta como facto algo inventado.

Uma manchete curta pode omitir detalhes e continuar a ser fiel.
Aceita sinónimos. Ignora erros ortográficos quando o sentido é claro.
Para avaliar a ideia principal, considera o que um leitor conseguiria saber
lendo apenas a manchete. Se esta for tão genérica que serviria para muitas
notícias diferentes, atribui no máximo 1 neste critério.

Para avaliar a fidelidade, verifica cada afirmação que a manchete realmente
faz. Omitir um detalhe pode reduzir a nota da ideia principal. Por si só,
essa omissão não torna falsa uma afirmação. Reserva 0 em fidelidade para
uma afirmação concreta que contradiga a notícia ou acrescente um facto
sem apoio no texto.

Escreve duas frases completas e curtas em português europeu. Na primeira,
explica o que a manchete comunica sobre o acontecimento. Na segunda,
identifica a afirmação que sustenta a nota de fidelidade. Distingue sempre
as palavras do jogador dos detalhes que aparecem apenas na notícia.
"""
INSTRUCOES_V3 = INSTRUCOES + """

Para atribuir a nota de fidelidade, segue esta ordem:
1. Identifica as afirmações concretas feitas na manchete.
2. Se alguma delas contradisser a notícia ou acrescentar um facto específico
   sem apoio no texto, atribui 0, mesmo que as outras estejam corretas.
3. Atribui 1 quando a própria formulação admitir duas interpretações
   plausíveis e a notícia só sustentar uma delas.
4. Atribui 2 quando todas as afirmações tiverem apoio na notícia.
   A manchete pode omitir detalhes e continuar a receber 2.

Na justificação, cita a expressão da manchete que determinou a nota
de fidelidade e indica que informação da notícia permite avaliá-la.
"""

def avaliar_manchete(texto_noticia, manchete, instrucoes=INSTRUCOES, modelo=MODELO):
    dados = {
        "noticia": texto_noticia,
        "manchete": manchete,
    }

    resposta = chat(
        model=modelo,
        messages=[
            {"role": "system", "content": instrucoes},
            {"role": "user", "content": json.dumps(dados, ensure_ascii=False)},
        ],
        format=Avaliacao.model_json_schema(),
        options={"temperature": 0},
    )

    return Avaliacao.model_validate_json(resposta.message.content)