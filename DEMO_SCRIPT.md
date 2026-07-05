# UniHelp — Script Démo (3 minutes)

## Préparation

- Backend démarré (`uvicorn main:app --reload`)
- Frontend démarré (`npm run dev`)
- 2-3 documents universitaires déjà uploadés (ex: règlement intérieur, Guide d'inscription)
- Navigateur ouvert sur `http://localhost:5173`

---

## Minute 1 : Présentation du Problème et de la Solution

**[Slide/Parole]**

> "Les administrations universitaires sont submergées de questions répétitives des étudiants : comment s'inscrire, comment obtenir un certificat, quelles sont les dates limites...
>
> Les réponses sont souvent tardives, incohérentes, et dépendent de la personne contactée.
>
> UniHelp résout ce problème avec un assistant IA qui répond UNIQUEMENT à partir des documents officiels de l'université."

**[Action : Montrer l'interface]**

- Montrer le sidebar avec les 3 pages
- Montrer le statut "API connectée" en bas du sidebar

---

## Minute 2 : Démonstration du RAG

**[Action : Page Documents]**

> "D'abord, on alimente le système avec les documents officiels."

1. Montrer les documents déjà indexés (stats : X documents, Y chunks)
2. Uploader un nouveau document en drag & drop
3. Montrer que les chunks et documents augmentent

**[Action : Page Chat]**

> "Maintenant, posons une question."

1. Cliquer sur une suggestion : "Comment obtenir un certificat de scolarité ?"
2. Montrer le loading (dots animation)
3. **Montrer la réponse** — pointer les éléments clés :
   - La réponse est en français, professionnelle
   - Les **sources sont citées** en bas : `[Source: reglement.pdf]`
   - Le score de pertinence est affiché

> "La réponse vient UNIQUEMENT des documents. Ce n'est pas le LLM qui invente — il synthétise les informations retrived des chunks les plus pertinents."

4. Poser une question hors contexte : "Quel est le score du match de football ?"
5. **Montrer que le système refuse de répondre** :
   > "Je n'ai pas trouvé cette information dans les documents disponibles."

> "C'est ça l'anti-hallucination : le système sait dire qu'il ne sait pas."

---

## Minute 3 : Email Generator + Architecture

**[Action : Page Email]**

1. Remplir rapidement le formulaire (nom, matricule, filière, type: certificat)
2. Cliquer "Générer"
3. Montrer l'email généré — formel, professionnel
4. Montrer le bouton "Copier" et "Modifier"

> "L'étudiant peut modifier l'email avant de l'envoyer."

**[Slide : Architecture]**

> "Techniquement, le système fonctionne ainsi :
> 1. Les documents sont découpés en chunks de 500 tokens
> 2. Chaque chunk est vectorisé via OpenAI Embeddings
> 3. Les vecteurs sont stockés dans FAISS
> 4. Quand l'étudiant pose une question, on cherche les chunks les plus similaires
> 5. Ces chunks sont envoyés au LLM avec un prompt strict
> 6. Le LLM génère une réponse grounded dans les documents
>
> Aucune simulation. Des vrais appels API. Un vrai pipeline RAG."

---

## Conclusion (15 secondes)

> "UniHelp montre qu'un assistant IA fiable pour l'administration universitaire est réalisable avec des technologies accessibles. La clé : le grounding par RAG, la citation des sources, et le refus explicite de répondre quand l'information n'est pas disponible.
>
> Merci."

---

## Notes Techniques pour le Jury

Si le jury pose des questions :

- **Coût** : ~$0.001 par requête avec gpt-4o-mini
- **Hallucination** : Réduite par le RAG + system prompt + température basse (0.2)
- **Scalabilité** : FAISS gère des millions de vecteurs; le backend est asynchrone
- **Sécurité** : CORS restreint, pas de clés en frontend, validation des inputs
- **Limitations** : Pas d'OCR, pas d'auth, historique en mémoire (MVP)
