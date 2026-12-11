import json
from pathlib import Path

from avaliador import MODELO, avaliar_manchete


PASTA = Path(__file__).resolve().parent

CASOS = [
    ("Desporto", "Novo recorde olimpico"),
    ("Tecnologia", "Nova rede de telescópios do Brasil"),
    ("Ciência", "Novas imagens captadas pelo teslescópio no Chile"),
]


def testar(versao):
    with (PASTA / "dados" / "noticias.json").open(encoding="utf-8") as ficheiro:
        noticias = json.load(ficheiro)

    # Neste primeiro conjunto há exatamente uma notícia por tema.
    textos = {noticia["tema"]: noticia["texto"] for noticia in noticias}
    resultados = []

    for tema, manchete in CASOS:
        texto = textos[tema]
        avaliacao = avaliar_manchete(texto, manchete)

        print(f"\n{manchete}")
        print(f"Ideia: {avaliacao.ideia_principal}/2")
        print(f"Fidelidade: {avaliacao.fidelidade}/2")
        print(f"Comentário: {avaliacao.justificacao}")

        resultados.append({
            "versao": versao,
            "modelo": MODELO,
            "noticia": texto,
            "manchete": manchete,
            **avaliacao.model_dump(),
        })

    destino = PASTA / f"resultados_{versao}.json"
    with destino.open("w", encoding="utf-8") as ficheiro:
        json.dump(resultados, ficheiro, ensure_ascii=False, indent=2)

    print(f"\nResultados guardados em {destino.name}")


if __name__ == "__main__":
    versao = input("Versão das instruções (v1 ou v2): ").strip()
    if versao in {"v1", "v2"}:
        testar(versao)
    else:
        print("Escolhe v1 ou v2.")