import json
import random
from pathlib import Path
from avaliador import avaliar_manchete

FICHEIRO_NOTICIAS = Path(__file__).parent / "dados" / "noticias.json"
MAX_PALAVRAS = 10
MAX_RONDAS = 5


def carregar_noticias():
    with FICHEIRO_NOTICIAS.open(encoding="utf-8") as ficheiro:
        return json.load(ficheiro)


def pedir_manchete():
    while True:
        manchete = input(f"\nEscreve a tua manchete (até {MAX_PALAVRAS} palavras): ").strip()
        numero_palavras = len(manchete.split())

        if numero_palavras == 0:
            print("Escreve pelo menos uma palavra.")
        elif numero_palavras > MAX_PALAVRAS:
            print(f"Usaste {numero_palavras} palavras. O limite é {MAX_PALAVRAS}.")
        else:
            return manchete


def jogar():
    noticias = carregar_noticias()
    total_rondas = min(MAX_RONDAS, len(noticias))
    partida = random.sample(noticias, k=total_rondas)

    print("OFICINA DE MANCHETES")
    print(f"Esta partida tem {total_rondas} rondas.")

    for numero, noticia in enumerate(partida, start=1):
        print(f"\n--- Ronda {numero}/{total_rondas} · {noticia['tema']} ---")
        print(noticia["texto"])

        manchete = pedir_manchete()
        print("\nA avaliar a tua manchete...")

        avaliacao = avaliar_manchete(noticia["texto"], manchete)
        total = avaliacao.ideia_principal + avaliacao.fidelidade

        print(f"\nA tua manchete: {manchete}")
        print(f"Ideia principal: {avaliacao.ideia_principal}/2")
        print(f"Fidelidade aos factos: {avaliacao.fidelidade}/2")
        print(f"Pontuação da ronda: {total}/4")
        print(f"Comentário: {avaliacao.justificacao}")

        print(f"\nTítulo publicado: {noticia['titulo_original']}")
        print(f"Fonte: {noticia['fonte']}")

    print("\nFim da partida!")


if __name__ == "__main__":
    jogar()