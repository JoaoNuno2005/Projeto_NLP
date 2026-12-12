import json
import random
from pathlib import Path
from urllib.parse import quote, urljoin
from urllib.request import Request, urlopen

from lxml import html


SITE = "https://pt.wikinews.org"
PASTA_DADOS = Path(__file__).resolve().parent / "dados"

# À esquerda está o tema mostrado no jogo.
# À direita está o nome da categoria no Wikinotícias.
CATEGORIAS = {
    "Ciência": "Ciência",
    "Tecnologia": "Tecnologia",
    "Desporto": "Esportes",
    "Cinema": "Cinema",
}


def obter_links(categoria):
    url = f"{SITE}/wiki/Categoria:{quote(categoria)}"
    pedido = Request(
        url,
        headers={"User-Agent": "OficinaDeManchetes/0.1 (projeto educativo UBI)"},
    )

    with urlopen(pedido, timeout=30) as resposta:
        pagina = html.fromstring(resposta.read().decode("utf-8"))

    links = pagina.xpath(
        '//*[@id="mw-pages"]//div[contains(@class, "mw-category-group")]//li/a[@href]'
    )

    return [
        {
            "titulo_original": link.text_content().strip(),
            "fonte": urljoin(SITE, link.get("href")),
        }
        for link in links
    ]


def main():
    sorteio = random.Random(42)
    candidatos = []
    fontes_usadas = set()

    for tema, categoria in CATEGORIAS.items():
        entradas = obter_links(categoria)
        sorteio.shuffle(entradas)

        recolhidas = 0

        for entrada in entradas:
            if entrada["fonte"] in fontes_usadas:
                continue

            candidatos.append({"tema": tema, **entrada})
            fontes_usadas.add(entrada["fonte"])
            recolhidas += 1

            if recolhidas == 25:
                break

        print(f"{tema}: {recolhidas} notícias selecionadas")

    PASTA_DADOS.mkdir(exist_ok=True)
    destino = PASTA_DADOS / "candidatos.json"
    destino.write_text(
        json.dumps(candidatos, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"\nTotal: {len(candidatos)} notícias candidatas")
    print(f"Ficheiro: {destino}")


if __name__ == "__main__":
    main()