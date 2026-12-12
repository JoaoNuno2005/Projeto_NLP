import json
import random
from pathlib import Path
from avaliador import avaliar_manchete
from datetime import datetime
from uuid import uuid4

FICHEIRO_NOTICIAS = Path(__file__).parent / "dados" / "noticias_jogo.json"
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
    historico = []

    for numero, noticia in enumerate(partida, start=1):
        print(f"\n--- Ronda {numero}/{total_rondas} · {noticia['tema']} ---")
        print(noticia["texto"])

        manchete = pedir_manchete()
        print("\nA avaliar a tua manchete...")

        avaliacao = avaliar_manchete(noticia["texto"], manchete)
        total = avaliacao.ideia_principal + avaliacao.fidelidade
        historico.append({
            "ronda": numero,
            "tema": noticia["tema"],
            "fonte": noticia["fonte"],
            "texto_noticia": noticia["texto"],
            "manchete_jogador": manchete,
            "ideia_principal": avaliacao.ideia_principal,
            "fidelidade": avaliacao.fidelidade,
            "justificacao": avaliacao.justificacao,
            "pontos": total,
        })

        print(f"\nA tua manchete: {manchete}")
        print(f"Ideia principal: {avaliacao.ideia_principal}/2")
        print(f"Fidelidade aos factos: {avaliacao.fidelidade}/2")
        print(f"Pontuação da ronda: {total}/4")
        print(f"Comentário: {avaliacao.justificacao}")

        print(f"\nTítulo publicado: {noticia['titulo_original']}")
        print(f"Fonte: {noticia['fonte']}")

        pontos_obtidos = sum(ronda["pontos"] for ronda in historico)
    pontos_possiveis = 4 * len(historico)

    print(f"\nFim da partida! Pontuação final: {pontos_obtidos}/{pontos_possiveis}")

    agora = datetime.now().astimezone()
    partida = {
        "data": agora.isoformat(timespec="seconds"),
        "pontos_obtidos": pontos_obtidos,
        "pontos_possiveis": pontos_possiveis,
        "rondas": historico,
    }

    pasta_partidas = Path(__file__).parent / "dados" / "partidas"
    pasta_partidas.mkdir(parents=True, exist_ok=True)

    nome = f"partida_{agora:%Y%m%d_%H%M%S}_{uuid4().hex[:8]}.json"
    destino = pasta_partidas / nome
    destino.write_text(
        json.dumps(partida, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Partida guardada em: {destino}")


if __name__ == "__main__":
    jogar()