from __future__ import annotations
import re
from typing import Any
import chromadb
from chromadb.utils import embedding_functions
from backend.app.config import settings

class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.chroma_path)
        self.embedder = embedding_functions.DefaultEmbeddingFunction()
        self.collection = self.client.get_or_create_collection("hes_pages", embedding_function=self.embedder, metadata={"hnsw:space":"cosine"})

    def chunks(self, text: str, size: int = 900, overlap: int = 150) -> list[str]:
        words=text.split(); out=[]; i=0
        while i < len(words):
            out.append(" ".join(words[i:i+size])); i += size-overlap
        return out

    def upsert_pages(self, pages: list[Any]) -> None:
        for p in pages:
            existing=self.collection.get(where={"url": p.url})
            if existing.get("ids"): self.collection.delete(ids=existing["ids"])
            docs=self.chunks(p.text)
            if docs:
                ids=[f"{p.sha256}-{i}" for i in range(len(docs))]
                metas=[{"title":p.title,"url":p.url,"last_updated":p.crawled_at,"chunk_id":i} for i in range(len(docs))]
                self.collection.add(ids=ids, documents=docs, metadatas=metas)

    def search(self, query: str, k: int = 6) -> list[dict]:
        sem=self.collection.query(query_texts=[query], n_results=k)
        results=[]
        for doc, meta, dist in zip(sem.get("documents",[[]])[0], sem.get("metadatas",[[]])[0], sem.get("distances",[[]])[0]):
            keyword=sum(1 for t in re.findall(r"\w+", query.lower()) if t in doc.lower())
            results.append({"text":doc,"metadata":meta,"score":(1-float(dist))+keyword*.05})
        return sorted(results, key=lambda x:x["score"], reverse=True)[:k]
