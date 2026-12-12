import argparse
import json
import re
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

from lxml import html


PASTA_DADOS = Path(__file__).resolve().parent / "dados"
PADRAO_DATA = re.compile(r"\d{1,2} de \w+ de \d{4}", re.IGNORECASE)


def extrair_abertura(url):
    pedido = Request(
        url,
        headers={"User-Agent": "OficinaDeManchetes/0.1 (projeto educativo UBI)"},
    )

    with urlopen(pedido, timeout=30) as resposta:
        pagina = html.fromstring(resposta.read().decode("utf-8"))

    corpos = pagina.xpath(
        '//*[@id="mw-content-text"]'
        '//*[contains(concat(" ", normalize-space(@class), " "), " mw-parser-output ")]'
    )
    if not corpos:
        raise ValueError("Não foi possível localizar o corpo do artigo.")

    paragrafos = corpos[0].xpath("./p | ./section/p")
    data = ""

    for paragrafo in paragrafos:
        texto = " ".join(paragrafo.text_content().split())

        if PADRAO_DATA.fullmatch(texto):
            data = texto
            continue

        if len(texto.split()) >= 8:
            return texto, data

    raise ValueError("Não foi encontrado um parágrafo de abertura.")



def main(amostra):
    ficheiro = PASTA_DADOS / "candidatos.json"
    candidatos = json.loads(ficheiro.read_text(encoding="utf-8"))

    if amostra:
        # Os candidatos estão agrupados por tema.
        # Selecionamos a primeira notícia de cada tema.
        primeira_por_tema = {}
        for candidato in candidatos:
            primeira_por_tema.setdefault(candidato["tema"], candidato)
        candidatos = list(primeira_por_tema.values())

    noticias = []
    falhas = []

    for numero, candidato in enumerate(candidatos, start=1):
        try:
            texto, data = extrair_abertura(candidato["fonte"])
        except (URLError, TimeoutError, ValueError) as erro:
            falhas.append({"fonte": candidato["fonte"], "erro": str(erro)})
            print(f"[{numero}/{len(candidatos)}] Falhou: {erro}")
        else:
            numero_palavras = len(texto.split())
            noticias.append({
                **candidato,
                "texto": texto,
                "data": data,
                "numero_palavras": numero_palavras,
            })

            print(f"[{numero}/{len(candidatos)}] {candidato['tema']} · {numero_palavras} palavras")
            if amostra:
                print(f"{texto}\n")

        time.sleep(0.5)

    nome = "amostra_textos.json" if amostra else "noticias_extraidas.json"
    destino = PASTA_DADOS / nome
    destino.write_text(
        json.dumps(noticias, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"\nExtraídas: {len(noticias)} de {len(candidatos)}")
    print(f"Ficheiro: {destino.name}")

    for falha in falhas:
        print(f"Por rever: {falha['fonte']} — {falha['erro']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--amostra", action="store_true")
    argumentos = parser.parse_args()
    main(argumentos.amostra)