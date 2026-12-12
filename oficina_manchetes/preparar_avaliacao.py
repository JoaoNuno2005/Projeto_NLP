import csv
import json
import random
from collections import Counter
from pathlib import Path
from urllib.parse import unquote


DADOS = Path(__file__).resolve().parent / "dados"
DESTINO = DADOS / "avaliacao_humana.csv"

TEMAS = ["Cinema", "Ciência", "Desporto", "Tecnologia"]
NOTICIAS_POR_TEMA = 5
SEMENTE = 42

# Esta partida aconteceu antes de o jogo começar a guardar o histórico.
TITULOS_PRIMEIRA_PARTIDA = {
    "Pessoas brancas deixam de dublar personagens negros de Os Simpsons",
    "COVID-19: Putin diz que a Rússia já tem sua vacina",
    "Brasil conquista o título da Copa das Confederações de 2009",
    "Covid-19: Anvisa autoriza vacina da Pfizer para crianças com mais de 12 anos",
    "COVID-19: Empresa paulista desenvolve tecido capaz de eliminar o novo coronavírus por contato",
}


def ler_json(caminho):
    return json.loads(caminho.read_text(encoding="utf-8"))


def obter_fontes_ja_vistas():
    # As três notícias originais foram usadas para desenvolver o avaliador.
    noticias_iniciais = ler_json(DADOS / "noticias.json")
    fontes = {unquote(n["fonte"]) for n in noticias_iniciais}

    # As partidas mais recentes já têm um ficheiro com as rondas jogadas.
    for ficheiro in sorted((DADOS / "partidas").glob("partida_*.json")):
        partida = ler_json(ficheiro)
        for ronda in partida["rondas"]:
            fontes.add(unquote(ronda["fonte"]))

    return fontes


def main():
    if DESTINO.exists():
        print(f"A folha de avaliação já existe: {DESTINO}")
        print("Podes continuar a preencher a mesma folha.")
        return

    noticias = ler_json(DADOS / "noticias_jogo.json")
    fontes_vistas = obter_fontes_ja_vistas()
    sorteio = random.Random(SEMENTE)
    selecionadas = []

    for tema in TEMAS:
        disponiveis = [
            noticia for noticia in noticias
            if noticia["tema"] == tema
            and unquote(noticia["fonte"]) not in fontes_vistas
            and noticia["titulo_original"] not in TITULOS_PRIMEIRA_PARTIDA
        ]

        if len(disponiveis) < NOTICIAS_POR_TEMA:
            raise ValueError(
                f"Há apenas {len(disponiveis)} notícias disponíveis em {tema}."
            )

        selecionadas.extend(sorteio.sample(disponiveis, NOTICIAS_POR_TEMA))

    campos = [
        "id_noticia", "variante", "tema", "fonte", "texto_noticia",
        "manchete", "ideia_humana", "fidelidade_humana",
    ]

    # UTF-8 com BOM e ponto e vírgula facilitam a abertura no Excel em português.
    with DESTINO.open("x", encoding="utf-8-sig", newline="") as ficheiro:
        escritor = csv.DictWriter(ficheiro, fieldnames=campos, delimiter=";")
        escritor.writeheader()

        for numero, noticia in enumerate(selecionadas, start=1):
            for variante in ["A", "B", "C"]:
                escritor.writerow({
                    "id_noticia": f"N{numero:02d}",
                    "variante": variante,
                    "tema": noticia["tema"],
                    "fonte": noticia["fonte"],
                    "texto_noticia": noticia["texto"],
                    "manchete": "",
                    "ideia_humana": "",
                    "fidelidade_humana": "",
                })

    contagens = Counter(n["tema"] for n in selecionadas)
    for tema in TEMAS:
        print(f"{tema}: {contagens[tema]} notícias")

    print(f"\n{len(selecionadas)} notícias × 3 manchetes = {len(selecionadas) * 3} casos")
    print(f"Folha criada: {DESTINO}")


if __name__ == "__main__":
    main()