import csv
from pathlib import Path

from avaliador import INSTRUCOES, avaliar_manchete


DADOS = Path(__file__).resolve().parent / "dados"
REFERENCIA = DADOS / "avaliacao_referencia_24.csv"
MODELOS = ["qwen2.5:3b", "qwen2.5:7b"]


def comparar_modelo(modelo, casos):
    resultados = []

    for numero, caso in enumerate(casos, start=1):
        identificador = f"{caso['id_noticia']}-{caso['variante']}"
        print(f"[{numero:02d}/{len(casos)}] {modelo} | {identificador}", flush=True)

        avaliacao = avaliar_manchete(
            texto_noticia=caso["texto_noticia"],
            manchete=caso["manchete"],
            instrucoes=INSTRUCOES,
            modelo=modelo,
        )

        ideia_ref = int(caso["ideia_referencia"])
        fidelidade_ref = int(caso["fidelidade_referencia"])

        resultados.append({
            "id_noticia": caso["id_noticia"],
            "variante": caso["variante"],
            "tema": caso["tema"],
            "manchete": caso["manchete"],
            "origem_referencia": caso["origem_nota"],
            "modelo": modelo,
            "versao_instrucoes": "v2",
            "ideia_referencia": ideia_ref,
            "ideia_modelo": avaliacao.ideia_principal,
            "fidelidade_referencia": fidelidade_ref,
            "fidelidade_modelo": avaliacao.fidelidade,
            "justificacao_modelo": avaliacao.justificacao,
        })

    return resultados


def guardar_resultados(modelo, resultados):
    nome_modelo = modelo.replace(":", "-")
    destino = DADOS / f"resultados_{nome_modelo}_v2.csv"
    temporario = destino.with_suffix(".tmp")

    with temporario.open("w", encoding="utf-8-sig", newline="") as ficheiro:
        escritor = csv.DictWriter(
            ficheiro,
            fieldnames=resultados[0].keys(),
            delimiter=";",
        )
        escritor.writeheader()
        escritor.writerows(resultados)

    temporario.replace(destino)
    print(f"Resultados guardados em {destino.name}")


def mostrar_resumo(modelo, resultados):
    total = len(resultados)
    print(f"\nResultados de {modelo}")

    for criterio in ("ideia", "fidelidade"):
        diferencas = [
            abs(linha[f"{criterio}_modelo"] - linha[f"{criterio}_referencia"])
            for linha in resultados
        ]

        acordos = diferencas.count(0)
        erro_medio = sum(diferencas) / total

        print(
            f"  {criterio.capitalize()}: "
            f"{acordos}/{total} notas iguais ({100 * acordos / total:.1f}%)"
            f" | erro absoluto médio: {erro_medio:.2f}"
        )


def main():
    with REFERENCIA.open(encoding="utf-8-sig", newline="") as ficheiro:
        casos = list(csv.DictReader(ficheiro, delimiter=";"))

    if len(casos) != 24:
        raise ValueError(f"Esperava 24 manchetes, mas o ficheiro tem {len(casos)}.")

    for modelo in MODELOS:
        print(f"\nA iniciar a avaliação com {modelo}...")
        resultados = comparar_modelo(modelo, casos)
        guardar_resultados(modelo, resultados)
        mostrar_resumo(modelo, resultados)


if __name__ == "__main__":
    main()