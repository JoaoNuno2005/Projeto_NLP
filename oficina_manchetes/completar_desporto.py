import json
import random
import time
import unicodedata
from collections import Counter
from urllib.error import URLError
from urllib.parse import unquote, urlsplit

from extrair_textos import PASTA_DADOS, extrair_abertura
from recolher_noticias import obter_links


META_DESPORTO = 25

FONTE_RESGATE = (
    "https://pt.wikinews.org/wiki/"
    "Brasil_acompanha_tentativa_de_resgate_de_turista_brasileira_na_Indon%C3%A9sia"
)

TITULO_RESGATE = "Brasil acompanha tentativa de resgate de turista brasileira na Indonésia"


def normalizar_titulo(titulo):
    texto = unicodedata.normalize("NFC", titulo)
    return " ".join(texto.split()).casefold()


def normalizar_fonte(url):
    partes = urlsplit(url.strip())
    caminho = unquote(partes.path).replace(" ", "_")
    caminho = unicodedata.normalize("NFC", caminho).rstrip("/")
    return partes.netloc.lower() + caminho


def artigo_excluido(artigo):
    return (
        normalizar_fonte(artigo["fonte"]) == normalizar_fonte(FONTE_RESGATE)
        or normalizar_titulo(artigo["titulo_original"]) == normalizar_titulo(TITULO_RESGATE)
    )


def ler_json(caminho):
    return json.loads(caminho.read_text(encoding="utf-8"))


def guardar_noticias(noticias, destino):
    # Só substitui o ficheiro do jogo depois de escrever o JSON completo.
    temporario = destino.with_suffix(".tmp")
    temporario.write_text(
        json.dumps(noticias, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temporario.replace(destino)


def main():
    destino = PASTA_DADOS / "noticias_jogo.json"
    origem = destino if destino.exists() else PASTA_DADOS / "noticias_extraidas.json"

    print(f"Ficheiro lido: {origem.resolve()}")
    noticias_originais = ler_json(origem)

    noticias = []
    removidas = 0

    for noticia in noticias_originais:
        if artigo_excluido(noticia):
            print(f"Removida: {noticia['titulo_original']}")
            removidas += 1
        else:
            noticias.append(noticia)

    if removidas == 0:
        print("O artigo do resgate não foi encontrado no conjunto atual.")

    # Guarda a exclusão mesmo que a rede falhe durante a recolha da substituta.
    if removidas > 0 or not destino.exists():
        guardar_noticias(noticias, destino)

    quantidade_desporto = sum(n["tema"] == "Desporto" for n in noticias)
    faltam = max(0, META_DESPORTO - quantidade_desporto)
    print(f"Desporto após a revisão: {quantidade_desporto}. Faltam: {faltam}.")

    if faltam > 0:
        candidatos_originais = ler_json(PASTA_DADOS / "candidatos.json")

        # Evita repetir os candidatos iniciais, incluindo as fichas que falharam.
        fontes_usadas = {
            normalizar_fonte(item["fonte"]) for item in candidatos_originais
        }
        fontes_usadas.update(normalizar_fonte(n["fonte"]) for n in noticias)

        try:
            candidatos = obter_links("Esportes")
        except (URLError, TimeoutError) as erro:
            print(f"Não foi possível consultar a categoria de Desporto: {erro}")
            candidatos = []

        random.Random(42).shuffle(candidatos)

        for candidato in candidatos:
            fonte = normalizar_fonte(candidato["fonte"])

            if fonte in fontes_usadas or artigo_excluido(candidato):
                continue

            fontes_usadas.add(fonte)
            time.sleep(0.5)

            try:
                texto, data = extrair_abertura(candidato["fonte"])
            except (URLError, TimeoutError, ValueError) as erro:
                print(f"Ignorada: {candidato['titulo_original']} — {erro}")
                continue

            noticias.append({
                **candidato,
                "tema": "Desporto",
                "texto": texto,
                "data": data,
                "numero_palavras": len(texto.split()),
            })

            guardar_noticias(noticias, destino)
            faltam -= 1
            print(f"Adicionada: {candidato['titulo_original']} | Faltam: {faltam}")

            if faltam == 0:
                break

    print("\nNotícias por tema:")
    contagens = Counter(n["tema"] for n in noticias)

    for tema, quantidade in sorted(contagens.items()):
        print(f"  {tema}: {quantidade}")

    fontes_distintas = {normalizar_fonte(n["fonte"]) for n in noticias}
    print(f"\nTotal: {len(noticias)} notícias")
    print(f"Fontes distintas: {len(fontes_distintas)}")
    print(f"Ficheiro do jogo: {destino.resolve()}")

    if faltam > 0:
        print(f"Ainda faltam {faltam} notícias de Desporto.")


if __name__ == "__main__":
    main()