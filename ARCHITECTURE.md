# UniHelp — Architecture Technique

## Vue d'Ensemble

UniHelp utilise l'architecture **RAG (Retrieval-Augmented Generation)** pour répondre aux questions des étudiants en se basant uniquement sur les documents universitaires officiels.

```
┌─────────────────┐     ┌─────────────────┐     ┌──────────────────┐
│   Frontend      │────▶│   Backend       │────▶│   OpenAI API     │
│   React/Vite    │◀────│   FastAPI       │◀────│   GPT-4o-mini    │
│   Port 5173     │     │   Port 8000     │     │   Embeddings     │
└─────────────────┘     └────────┬────────┘     └──────────────────┘
                                 │
                        ┌────────▼────────┐
                        │   FAISS Index   │
                        │   (Local Disk)  │
                        └─────────────────┘
```

---

## Pipeline RAG — Étape par Étape

### 1. Ingestion des Documents

```
Document (PDF/DOCX/TXT)
    │
    ▼
Document Loader (document_loader.py)
    │  → Détecte le format par extension
    │  → Parse le contenu en texte brut
    │  → PDF: PyPDF2 (page par page)
    │  → DOCX: python-docx (paragraphe par paragraphe)
    │  → TXT: lecture directe
    ▼
Texte brut
```

### 2. Chunking (Découpage)

```
Texte brut (ex: 8000 tokens)
    │
    ▼
Chunker (chunker.py)
    │  → Tokenisation avec tiktoken (cl100k_base)
    │  → Découpage en chunks de 500 tokens
    │  → Overlap de 50 tokens entre chunks
    │  → Préserve le contexte aux frontières
    ▼
Liste de chunks (ex: 18 chunks)
```

**Pourquoi le chunking par tokens ?**
- Les modèles d'embedding et LLM opèrent sur des tokens, pas des caractères
- 500 tokens ≈ 1-2 paragraphes — assez pour contenir une idée complète
- L'overlap de 50 tokens (~1-2 phrases) évite de couper au milieu d'une idée

### 3. Embedding (Vectorisation)

```
Chunks de texte
    │
    ▼
Embedder (embedder.py)
    │  → Appel API OpenAI Embeddings
    │  → Modèle: text-embedding-3-small
    │  → Chaque chunk → vecteur de 1536 dimensions
    │  → Appel batch pour minimiser les requêtes
    ▼
Vecteurs d'embedding (float32)
```

**Pourquoi text-embedding-3-small ?**
- Bon rapport qualité/coût ($0.02 pour 1M tokens)
- 1536 dimensions — suffisant pour la similitude sémantique
- Meilleur que ada-002 sur la plupart des benchmarks

### 4. Stockage Vectoriel (FAISS)

```
Vecteurs + Métadonnées
    │
    ▼
Vector Store (vector_store.py)
    │  → IndexFlatIP (produit interne)
    │  → Vecteurs normalisés → cosine similarity
    │  → Métadonnées stockées en JSON parallèle
    │  → Persisté sur disque (data/vector_store/)
    ▼
Index FAISS + metadata.json
```

**Pourquoi IndexFlatIP ?**
- Recherche exacte (pas d'approximation)
- Les embeddings OpenAI sont normalisés → produit interne = cosine similarity
- Pour <10K chunks, la recherche exacte est suffisamment rapide

### 5. Retrieval (Recherche)

```
Question de l'étudiant
    │
    ▼
Embed la question (même modèle)
    │
    ▼
Recherche dans FAISS (top-k=5)
    │  → Cosine similarity avec tous les chunks
    │  → Retourne les k chunks les plus similaires
    │  → Chaque résultat inclut: texte, source, score
    ▼
Top-5 chunks pertinents
```

### 6. Génération de Réponse (LLM)

```
System Prompt + Contexte + Question
    │
    ▼
OpenAI Chat Completions API
    │  → Modèle: gpt-4o-mini
    │  → Temperature: 0.2 (réponses factuelles)
    │  → System prompt force le grounding
    │  → Contexte = chunks récupérés
    ▼
Réponse grounded avec citations
```

---

## Stratégie Anti-Hallucination

Le system prompt impose 8 règles strictes :

1. **Répondre UNIQUEMENT à partir des extraits** — pas de connaissances générales
2. **Dire explicitement "je n'ai pas trouvé"** si l'info n'est pas dans le contexte
3. **Toujours citer la source** (nom du fichier) entre crochets
4. **Ne JAMAIS inventer** de politique, procédure, date ou information
5. **Ton professionnel** adapté au contexte universitaire
6. **Demander clarification** si la question est ambiguë
7. **Répondre en français** sauf si la question est en anglais
8. **Format structuré** avec citations [Source: fichier.pdf]

**Pourquoi cette approche ?**
- Le RAG seul ne suffit pas — le LLM peut quand même halluciner
- Les instructions explicites dans le system prompt réduisent drastiquement les hallucinations
- La citation obligatoire des sources permet la vérification
- La température basse (0.2) favorise les réponses factuelles

**Limitation honnête :** Aucun système ne peut garantir 0% d'hallucination. Cette architecture la réduit au minimum, mais la vérification humaine reste recommandée pour les décisions critiques.

---

## Sécurité

| Mesure | Implémentation |
|--------|----------------|
| CORS | Origins restreintes (pas de wildcard `*`) |
| Secrets | Variables d'environnement via `.env` |
| Input | Validation de longueur sur tous les endpoints |
| Prompt Injection | System prompt hardcodé, non contrôlable par l'utilisateur |
| Frontend | Aucune donnée sensible exposée côté client |

---

## Considérations de Coût

| Opération | Coût approximatif |
|-----------|-------------------|
| Embedding d'un document (20 pages) | ~$0.0002 |
| 1 requête chat (gpt-4o-mini) | ~$0.001 |
| 1 génération d'email | ~$0.001 |
| 100 requêtes/jour pendant 1 mois | ~$3 |

**Rate Limits (Tier 1 OpenAI):**
- Embeddings: 500 RPM
- Chat: 500 RPM
- Suffisant pour un MVP universitaire

---

## Choix Technologiques

| Composant | Choix | Justification |
|-----------|-------|---------------|
| Backend | FastAPI | Async, rapide, typage fort, docs auto |
| LLM | gpt-4o-mini | Meilleur rapport coût/qualité |
| Embeddings | text-embedding-3-small | Économique + performant |
| Vector DB | FAISS | Pas de serveur externe, persisté |
| Tokenizer | tiktoken | Même tokenizer que les modèles |
| Frontend | React + Vite | Standard industrie, rapide |
| Styling | Vanilla CSS | Contrôle total, pas de dépendance |
