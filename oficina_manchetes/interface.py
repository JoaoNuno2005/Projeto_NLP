"""Executar na raiz do projeto: python -m streamlit run oficina_manchetes/interface.py"""
import json
import random
from datetime import datetime
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

import streamlit as st
from ollama import ResponseError
from pydantic import ValidationError

from avaliador import INSTRUCOES, avaliar_manchete

DADOS = Path(__file__).resolve().parent / "dados"
MODELOS = ["qwen2.5:3b", "qwen2.5:7b"]
LIMITE = 10
st.set_page_config(page_title="Oficina de Manchetes", page_icon="📰", layout="wide")

ESTILO = """
<style>
:root {--ink:#20241f; --paper:#fffcf5; --rule:#cbc7bb; --blue:#243f94;}
.stApp {background:#f5f2eb;}
.block-container {max-width:1180px; padding:2.9rem clamp(1.1rem,4vw,4rem) 4rem;}
header[data-testid="stHeader"] {background:transparent;}
.om-top {border-top:5px solid var(--ink);display:flex;justify-content:space-between;
 padding:.65rem 0;border-bottom:1px solid var(--ink);gap:1rem;}
.om-meta,.om-label {font:700 .73rem/1.45 ui-monospace,Menlo,Consolas,monospace;
 text-transform:uppercase;letter-spacing:.11em;}
.om-top,.om-brand,.om-page,.om-result {color:var(--ink);}
.om-brand {margin:.8rem 0 1.15rem;font:700 clamp(2.5rem,6.6vw,5.1rem)/1 Georgia,serif;
 letter-spacing:-.065em;}
.om-brand em {font-weight:normal;color:var(--blue);}
.om-page {background:var(--paper);border:1px solid var(--rule);border-top:4px solid var(--ink);
 padding:clamp(1.1rem,3vw,2.1rem);margin-bottom:.4rem;}
.om-line {display:flex;justify-content:space-between;align-items:baseline;gap:1rem;flex-wrap:wrap;}
.om-topic {color:var(--blue);}
.om-date {font:normal .85rem/1.4 Georgia,serif;color:#535950;}
.om-lead {font:normal clamp(1.14rem,2.0vw,1.52rem)/1.52 Georgia,serif;margin:1.15rem 0 .1rem;
 overflow-wrap:anywhere;white-space:pre-line;}
.om-lead::first-letter {font-weight:bold;}
.om-board {background:var(--blue);color:#fff;padding:1.35rem 1.5rem 1.25rem;}
.om-score {font:normal 3.65rem/1.1 Georgia,serif;letter-spacing:-.05em;margin:.42rem 0 .6rem;}
.om-score small {font:normal 1.4rem Georgia,serif;color:#dce4ff;}
.om-track {display:flex;gap:.32rem;margin:1rem 0 .45rem;}
.om-track span {height:4px;flex:1;background:#7287be;}
.om-track span.done {background:white;}
.om-board-note {font-size:.85rem;color:#eff2ff;margin:0;}
.om-section {font:700 1.45rem/1.2 Georgia,serif;color:var(--ink);margin:1rem 0 .3rem;}
.om-result {border-left:4px solid var(--blue);background:var(--paper);padding:1rem 1.25rem;}
.om-result p {margin:.45rem 0;overflow-wrap:anywhere;}
.om-result h3 {font:700 1.45rem Georgia,serif;margin:.45rem 0;}
.om-grades {display:flex;gap:.55rem 1.2rem;flex-wrap:wrap;color:var(--blue);font-size:.92rem;}
.om-result a {color:var(--blue);}
div[data-testid="stTextInput"] input {font-size:1.08rem;}
div[data-testid="stButton"] button {min-height:2.7rem;border-radius:.28rem;font-weight:650;}
@media (max-width:700px){.block-container{padding-top:2.6rem;}.om-top{letter-spacing:.045em;}
.om-board{padding:1rem 1.2rem;}.om-score{font-size:2.4rem;}}
</style>
"""
st.html(ESTILO)


def iniciar_partida():
    caminho = DADOS / "noticias_jogo.json"
    try:
        noticias = json.loads(caminho.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as erro:
        st.error(f"Não foi possível ler {caminho.name}. Confirma a pasta dados. {erro}")
        st.stop()

    campos = ("tema", "texto", "fonte", "titulo_original")
    if not isinstance(noticias, list) or not noticias:
        st.error("O ficheiro de notícias precisa de conter uma lista com pelo menos um artigo.")
        st.stop()
    unicas = {}
    for noticia in noticias:
        if not isinstance(noticia, dict) or not all(
            isinstance(noticia.get(c), str) and noticia[c].strip() for c in campos
        ):
            st.error("Uma notícia tem campos em falta. Verifica tema, texto, fonte e titulo_original.")
            st.stop()
        unicas.setdefault(noticia["fonte"], noticia)

    st.session_state.jogo = {
        "id": uuid4().hex,
        "inicio": datetime.now().astimezone().isoformat(timespec="seconds"),
        "noticias": random.sample(list(unicas.values()), min(5, len(unicas))),
        "indice": 0,
        "rondas": [],
        "guardado": False,
    }


def guardar_partida(jogo):
    rondas = jogo["rondas"]
    conteudo = {
        "data": jogo["inicio"],
        "id_partida": jogo["id"],
        "modelo": jogo["modelo"],
        "versao_instrucoes": "v2",
        "pontos_obtidos": sum(r["pontos"] for r in rondas),
        "pontos_possiveis": 4 * len(rondas),
        "rondas": rondas,
    }
    pasta = DADOS / "partidas"
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / f"partida_{jogo['id']}.json"
    temporario = destino.with_suffix(".tmp")
    temporario.write_text(json.dumps(conteudo, ensure_ascii=False, indent=2), encoding="utf-8")
    temporario.replace(destino)
    jogo["guardado"] = True


def mostrar_noticia(noticia):
    data = escape(str(noticia.get("data") or ""))
    st.html(f"""<article class="om-page"><div class="om-line">
    <span class="om-label om-topic">{escape(noticia['tema'])}</span>
    <span class="om-date">{data}</span></div>
    <p class="om-lead">{escape(noticia['texto'])}</p></article>""")


def mostrar_avaliacao(ronda):
    fonte = ronda["fonte"]
    titulo = escape(ronda["titulo_original"])
    if urlsplit(fonte).scheme in {"http", "https"}:
        titulo = f'<a href="{escape(fonte, quote=True)}" target="_blank" rel="noopener noreferrer">{titulo}</a>'
    st.html(f"""<section class="om-result"><div class="om-label">A tua manchete</div>
    <h3>{escape(ronda['manchete_jogador'])}</h3>
    <div class="om-grades"><b>Ideia principal · {ronda['ideia_principal']}/2</b>
    <b>Fidelidade · {ronda['fidelidade']}/2</b></div>
    <p>{escape(ronda['justificacao'])}</p><p><strong>Título publicado</strong> · {titulo}</p></section>""")


def submeter(jogo, noticia, manchete, modelo):
    try:
        with st.spinner("O modelo está a comparar a manchete com a notícia…"):
            nota = avaliar_manchete(noticia["texto"], manchete, instrucoes=INSTRUCOES, modelo=modelo)
    except ResponseError as erro:
        if erro.status_code == 404:
            st.error(f"O modelo está indisponível. Executa «ollama pull {modelo}» e tenta novamente.")
        else:
            st.error(f"O Ollama não conseguiu avaliar a manchete. {erro}")
        return
    except (ConnectionError, OSError):
        st.error("Não foi possível contactar o Ollama. Abre a aplicação e volta a avaliar.")
        return
    except ValidationError:
        st.error("A resposta do modelo ficou fora do formato esperado. Podes tentar novamente.")
        return

    jogo["modelo"] = modelo
    jogo["rondas"].append({
        "ronda": jogo["indice"] + 1,
        "tema": noticia["tema"],
        "fonte": noticia["fonte"],
        "titulo_original": noticia["titulo_original"],
        "texto_noticia": noticia["texto"],
        "manchete_jogador": manchete,
        "ideia_principal": nota.ideia_principal,
        "fidelidade": nota.fidelidade,
        "justificacao": nota.justificacao,
        "pontos": nota.ideia_principal + nota.fidelidade,
    })
    st.rerun()


def mostrar_marcador(pontos, total, concluidas):
    segmentos = "".join(
        '<span class="done"></span>' if i < concluidas else '<span></span>' for i in range(total)
    )
    st.html(f"""<aside class="om-board"><div class="om-label">Pontuação da partida</div>
    <div class="om-score">{pontos}<small> / {4 * total}</small></div>
    <div class="om-track" aria-hidden="true">{segmentos}</div>
    <p class="om-board-note">{concluidas} de {total} rondas avaliadas</p></aside>""")


def mostrar_final(jogo):
    rondas = jogo["rondas"]
    st.html('<h2 class="om-section">A tua edição final</h2>')
    mostrar_marcador(sum(r["pontos"] for r in rondas), len(rondas), len(rondas))
    for ronda in rondas:
        with st.expander(f"{ronda['ronda']:02d} · {ronda['manchete_jogador']} · {ronda['pontos']}/4"):
            st.write(ronda["texto_noticia"])
            mostrar_avaliacao(ronda)
    if jogo["guardado"]:
        st.caption("Partida guardada em dados/partidas.")
        if st.button("Jogar nova partida", type="primary"):
            iniciar_partida()
            st.rerun()
    else:
        if st.button("Voltar a tentar guardar"):
            st.rerun()


def main():
    if "jogo" not in st.session_state:
        iniciar_partida()
    jogo = st.session_state.jogo
    indice = jogo["indice"]
    total = len(jogo["noticias"])
    concluidas = len(jogo["rondas"])
    st.html(f"""<div class="om-top om-meta"><span>PLN · Universidade da Beira Interior</span>
    <span>{datetime.fromisoformat(jogo['inicio']):%d.%m.%Y}</span></div>
    <h1 class="om-brand">Oficina <em>de</em> Manchetes</h1>""")

    if concluidas == total and not jogo["guardado"]:
        try:
            guardar_partida(jogo)
        except OSError as erro:
            st.error(f"A partida está nesta sessão, mas a gravação falhou. {erro}")
    if indice == total:
        mostrar_final(jogo)
        return

    noticia = jogo["noticias"][indice]
    artigo, painel = st.columns([2.35, 1], gap="large")
    with painel:
        mostrar_marcador(sum(r["pontos"] for r in jogo["rondas"]), total, concluidas)
        modelo = st.selectbox("Modelo de avaliação", MODELOS, disabled=concluidas > 0,
                              key=f"modelo_{jogo['id']}")
        with st.expander("Como se joga"):
            st.write("Lê a notícia e escreve uma manchete com 1 a 10 palavras. "
                     "A ideia principal e a fidelidade aos factos valem até 2 pontos cada. "
                     "Depois da avaliação, podes consultar o título publicado.")
    with artigo:
        st.html(f'<div class="om-label">Ronda {indice + 1:02d} de {total:02d}</div>')
        mostrar_noticia(noticia)
        if indice < concluidas:
            mostrar_avaliacao(jogo["rondas"][indice])
            rotulo = "Ver resultado final" if indice + 1 == total else "Próxima notícia"
            if st.button(rotulo, type="primary"):
                jogo["indice"] += 1
                st.rerun()
            return

        st.html('<h2 class="om-section">Escreve a tua manchete</h2>')
        texto = st.text_input("A tua manchete", key=f"texto_{jogo['id']}_{indice}",
                              placeholder="Que título darias a esta notícia?",
                              label_visibility="collapsed")
        quantidade = len(texto.split())
        st.caption(f"{quantidade} / {LIMITE} palavras")
        if st.button("Avaliar manchete", type="primary"):
            if not 1 <= quantidade <= LIMITE:
                st.warning(f"Escreve entre 1 e {LIMITE} palavras para avaliar esta ronda.")
            else:
                submeter(jogo, noticia, texto.strip(), modelo)


main()
