# 🍪 Mister — Agente RAG para RH (Mr Cookies)

Assistente de IA com **RAG (Retrieval-Augmented Generation)** que responde perguntas
com base em uma vault de conhecimento de RH escrita em Markdown (Obsidian).
Construído para a Mr Cookies, como central inteligente de consulta a políticas,
processos e documentação de RH.

## ✨ Funcionalidades

- Interface de chat em **Streamlit**, com histórico de conversa por sessão
- Indexação de notas `.md` do Obsidian (com limpeza de wikilinks e frontmatter)
- Busca semântica via **FAISS** + embeddings **HuggingFace** (`all-MiniLM-L6-v2`)
- Geração de respostas com **LLaMA 3.3 70B** via **Groq**
- Memória de conversa por sessão (`RunnableWithMessageHistory`)
- Cache do índice vetorial em disco (evita reprocessar os documentos a cada execução)

## 🛠️ Stack

`Python` · `Streamlit` · `LangChain` · `Groq` · `FAISS` · `HuggingFace Embeddings`

## 📂 Estrutura

```
.
├── app.py                  # Interface Streamlit (chat)
├── main_cookiemanHR.py      # Pipeline de RAG (ingestão, chunking, cadeia LLM)
├── config.example.py        # Modelo de configuração (copie para config.py)
├── requirements.txt
└── data/vectorstore/        # Índice FAISS (gerado localmente, fora do git)
```

## 🚀 Como rodar

1. Clone o repositório e instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
2. Copie `config.example.py` para `config.py` e preencha sua chave da Groq,
   ou defina a variável de ambiente `GROQ_API_KEY`.
3. Defina a variável de ambiente `MR_COOKIES_DIR` apontando para a pasta de
   notas Markdown (vault do Obsidian), ex.: `MR_COOKIES_DIR=/caminho/para/Mr Cookies`.
4. Rode o app:
   ```bash
   streamlit run app.py
   ```

## 💡 Contexto do projeto

Este projeto nasceu da necessidade de tornar a documentação de RH da Mr Cookies
(estrutura organizacional, políticas, processos, people analytics) consultável
em linguagem natural, sem depender de busca manual em arquivos.

---

Feito por Alyson.