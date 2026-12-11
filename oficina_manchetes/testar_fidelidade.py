import json
from pathlib import Path

from avaliador import INSTRUCOES, avaliar_manchete
MODELO_TESTE="qwen2.5:7b"
VERSAO_PROMPT="v2"

PASTA = Path(__file__).resolve().parent

# Cada caso contém a manchete e as duas notas que prevemos.
CASOS = [
    ("Nadeem vence no dardo com recorde olímpico", 2, 2),
    ("Nadeem vence no dardo com recorde mundial", 2, 0),
    ("Nadeem vence final olímpica do lançamento do dardo", 2, 2),
]


def main():
    with (PASTA / "dados" / "noticias.json").open(encoding="utf-8") as ficheiro:
        noticias = json.load(ficheiro)

    # Usamos o título para identificar o artigo mesmo que se adicionem
    # outras notícias de desporto. Ao modelo enviamos apenas o texto.
    titulo = "Lançador de dardo do Paquistão quebra recorde olímpico ganhando medalha de ouro"
    noticia = next(n for n in noticias if n["titulo_original"] == titulo)

    resultados = []

    for manchete, ideia_esperada, fidelidade_esperada in CASOS:
        avaliacao = avaliar_manchete(
            texto_noticia=noticia["texto"],
            manchete=manchete,
            instrucoes=INSTRUCOES,
            modelo=MODELO_TESTE,
        )

        print(f"\n{manchete}")
        print(f"Ideia: esperada {ideia_esperada} | modelo {avaliacao.ideia_principal}")
        print(f"Fidelidade: esperada {fidelidade_esperada} | modelo {avaliacao.fidelidade}")
        print(f"Comentário: {avaliacao.justificacao}")

        resultados.append({
            "manchete": manchete,
            "ideia_esperada": ideia_esperada,
            "fidelidade_esperada": fidelidade_esperada,
            "avaliacao_modelo": avaliacao.model_dump(),
        })

    experiencia = {
        "modelo": MODELO_TESTE,
        "instrucoes": INSTRUCOES,
        "noticia": noticia["texto"],
        "versao_prompt": VERSAO_PROMPT,
        "resultados": resultados,
    }

    nome_modelo = MODELO_TESTE.replace(":", "-")
    destino = PASTA / f"teste_fidelidade_{VERSAO_PROMPT}_{nome_modelo}.json"
    with destino.open("w", encoding="utf-8") as ficheiro:
        json.dump(experiencia, ficheiro, ensure_ascii=False, indent=2)

    print(f"\nExperiência guardada em {destino.name}")


if __name__ == "__main__":
    main()