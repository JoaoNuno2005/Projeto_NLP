# Oficina de Manchetes

Extrai o conteúdo do ZIP na raiz de Projeto_NLP. O ficheiro oficina_manchetes/interface.py deve ficar ao lado do teu avaliador.py. A aplicação lê os artigos de oficina_manchetes/dados/noticias_jogo.json.

Com o ambiente virtual ativo e o Ollama aberto, executa estes comandos a partir de Projeto_NLP:

    python -m pip install -r requirements-interface.txt
    python -m streamlit run oficina_manchetes/interface.py

Abre o endereço local indicado no terminal, habitualmente http://localhost:8501.

Escolhe o modelo antes da primeira avaliação. Se estiver em falta, usa ollama pull qwen2.5:3b ou ollama pull qwen2.5:7b. O jogo usa as instruções v2 do teu avaliador.

Cada partida sorteia até cinco notícias. Escreve uma manchete com 1 a 10 palavras. Podes premir Enter para atualizar a contagem ou clicar diretamente em Avaliar manchete. No fim, as cinco rondas ficam disponíveis para revisão e o resultado fica guardado em dados/partidas, no formato lido por preparar_avaliacao.py. Mantém o separador aberto durante a partida para preservar o progresso da sessão.
