import os

from config import GROQ_API_KEY
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_community.vectorstores import FAISS
from langchain_community.docstore.document import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from pathlib import Path
from dotenv import load_dotenv
import re

load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=GROQ_API_KEY
)

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Caminho da base de conhecimento (pasta "Mr Cookies" no vault do Obsidian).
# Configurável via variável de ambiente MR_COOKIES_DIR para não expor
# caminhos locais/pessoais no repositório.
MR_COOKIES_DIR = Path(
    os.getenv(
        "MR_COOKIES_DIR",
        str(Path.home() / "Mr Cookies"),
    )
)
VECTOR_STORE_DIR = Path(__file__).resolve().parent / "data" / "vectorstore"
VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)


# =========================
# LIMPEZA DE MARKDOWN/OBSIDIAN
# =========================

def limpar_texto_obsidian(texto: str) -> str:
    """Remove wikilinks [[nota]] -> nota, e tags/embeds que atrapalham embeddings."""
    texto = re.sub(r"!\[\[.*?\]\]", "", texto)          # remove embeds de imagem/arquivo
    texto = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", texto)  # [[nota|texto]] -> texto
    texto = re.sub(r"\[\[([^\]]+)\]\]", r"\1", texto)   # [[nota]] -> nota
    return texto


def remover_frontmatter(texto: str) -> tuple[str, dict]:
    """Separa o bloco YAML (---...---) do topo da nota e devolve como metadata."""
    match = re.match(r"^---\n(.*?)\n---\n(.*)", texto, re.DOTALL)
    if not match:
        return texto, {}
    bloco_yaml, corpo = match.groups()
    metadata = {}
    for linha in bloco_yaml.splitlines():
        if ":" in linha:
            chave, valor = linha.split(":", 1)
            metadata[chave.strip()] = valor.strip()
    return corpo, metadata


# =========================
# CARREGAMENTO DOS .md
# =========================

def carregar_notas(diretorio: Path) -> list[Document]:
    documentos = []
    for caminho_md in diretorio.rglob("*.md"):
        texto_bruto = caminho_md.read_text(encoding="utf-8")
        corpo, meta_frontmatter = remover_frontmatter(texto_bruto)
        corpo_limpo = limpar_texto_obsidian(corpo)

        documentos.append(
            Document(
                page_content=corpo_limpo,
                metadata={
                    "fonte": str(caminho_md.relative_to(diretorio)),
                    **meta_frontmatter,
                }
            )
        )
    return documentos


# =========================
# CHUNKING: header primeiro, depois fallback por tamanho
# =========================

headers_to_split_on = [
    ("#", "titulo"),
    ("##", "secao"),
    ("###", "subsecao"),
]
markdown_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100,
)


def gerar_pedacos(documentos: list[Document]) -> list[Document]:
    todos_pedacos = []
    for doc in documentos:
        # 1º: divide por header (mantém contexto semântico da seção)
        secoes = markdown_splitter.split_text(doc.page_content)

        # herda a metadata original (fonte, frontmatter) em cada seção
        for secao in secoes:
            secao.metadata.update(doc.metadata)

        # 2º: se alguma seção ainda for grande, quebra em pedaços menores
        pedacos = text_splitter.split_documents(secoes)
        todos_pedacos.extend(pedacos)

    return todos_pedacos


# =========================
# MONTAGEM DO VECTOR STORE (com cache em disco)
# =========================

INDEX_PATH = VECTOR_STORE_DIR / "faiss_index"

if INDEX_PATH.exists():
    vectorstore = FAISS.load_local(
        str(INDEX_PATH), embeddings, allow_dangerous_deserialization=True
    )
else:
    notas = carregar_notas(MR_COOKIES_DIR)
    pedacos = gerar_pedacos(notas)
    vectorstore = FAISS.from_documents(pedacos, embeddings)
    vectorstore.save_local(str(INDEX_PATH))

retriever = vectorstore.as_retriever(search_kwargs={"k": 4})


# =========================
# PROMPT E CADEIA
# =========================

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "Você é o Mister, o assistente oficial da Mr Cookies, especialista nos "
        "temas de RH estruturados na Mr Cookies. Responda usando exclusivamente "
        "o contexto fornecido. Se a resposta não estiver no contexto, diga que "
        "não encontrou essa informação na base."
    ),
    MessagesPlaceholder(variable_name="historico"),
    (
        "human",
        "Pergunta: {query}\n\nContexto:\n{contexto}\n\nResposta:"
    )
])

cadeia = prompt | llm | StrOutputParser()


# =========================
# MEMÓRIA EM RAM (InMemoryChatMessageHistory)
# =========================
# guarda um histórico por "session_id" — assim dá pra ter várias
# conversas separadas (ex: um usuário diferente por sessão do Streamlit)
# sem misturar o histórico de um com o de outro.
# IMPORTANTE: isso é só em memória (RAM) — se o processo reiniciar, some.

historicos: dict[str, InMemoryChatMessageHistory] = {}


def obter_historico(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in historicos:
        historicos[session_id] = InMemoryChatMessageHistory()
    return historicos[session_id]


cadeia_com_memoria = RunnableWithMessageHistory(
    cadeia,
    obter_historico,
    input_messages_key="query",
    history_messages_key="historico",
)


def responder(pergunta: str, session_id: str = "default") -> str:
    documentos = retriever.invoke(pergunta)

    contexto = "\n\n".join(
        f"[Fonte: {doc.metadata.get('fonte', 'desconhecida')}]\n{doc.page_content}"
        for doc in documentos
    )

    return cadeia_com_memoria.invoke(
        {"query": pergunta, "contexto": contexto},
        config={"configurable": {"session_id": session_id}},
    )


# =========================
# TESTE (linha de comando)
# =========================

if __name__ == "__main__":
    while True:
        pergunta = input("\nPergunta: ")
        if pergunta.lower() in ["sair", "exit"]:
            break
        print("\nResposta:")
        print(responder(pergunta))