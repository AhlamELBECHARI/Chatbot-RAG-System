# 🤖 ISO Standards Chatbot — RAG System

![AI](https://img.shields.io/badge/AI-RAG-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.9+-yellow?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-Framework-green?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React-Frontend-blue?style=for-the-badge&logo=react)

## 1. 📌 Présentation générale

Le projet **ISO Standards Chatbot** est une solution intelligente basée sur l’intelligence artificielle, conçue pour assister les entreprises dans la **compréhension, la vérification et l’exploitation des normes ISO**.

Ce système repose sur une architecture **RAG (Retrieval-Augmented Generation)**, combinant :
- La recherche d’information dans des documents réels (PDF ISO),
- La génération de réponses via des modèles de langage (LLM).

L’objectif est de fournir des réponses **fiables, contextualisées et traçables**, directement issues des normes officielles.

---

## 2. 🎯 Objectifs du projet
- Automatiser l’analyse des documents ISO
- Faciliter l’accès aux normes complexes
- Réduire le temps de recherche documentaire
- Améliorer la prise de décision en entreprise
- Garantir des réponses basées sur des sources réelles
- Explorer l’intégration industrielle des systèmes RAG

---

## 3. 📊 Analyse des besoins (Requirements & Analysis)

### 🔹 Besoins fonctionnels
- Importation de documents PDF (normes ISO)
- Extraction et segmentation du contenu
- Indexation sémantique (embeddings)
- Recherche intelligente des passages pertinents
- Interface utilisateur pour poser des questions
- Génération de réponses contextualisées

### 🔹 Besoins non fonctionnels
- **Performance** : Temps de réponse faible
- **Scalabilité** : Ajout de nouveaux documents facilité
- **Sécurité** : Confidentialité des données (version locale)
- **Modularité** : Plusieurs architectures disponibles
- **Compatibilité** : Multi-environnements (local / cloud / GPU)

---

## 4. 🧩 Architecture modulaire

```mermaid
graph TD
    A[Frontend React] --> B[API Backend - FastAPI]
    B --> C[Pipeline RAG]
    C --> D[Ingestion PDF]
    C --> E[Chunking]
    C --> F[Embeddings]
    C --> G[Vector DB - ChromaDB]
    C --> H[LLM - Ollama/Groq/RTX]
```

### Trois versions disponibles :
1. **Version Locale (Ollama)** → Confidentialité maximale.
2. **Version API (Groq - Llama 3)** → Haute performance.
3. **Version GPU (RTX 3050)** → Optimisation locale avancée.

---

## 5. 🏗️ Conception du système (System & Software Design)

### 🔹 Backend
- **Framework** : FastAPI
- Gestion des routes API REST
- Orchestration du pipeline RAG

### 🔹 Frontend
- **Framework** : React
- Interface utilisateur moderne et interactive
- Communication avec API via HTTP (Axios/Fetch)

---

## 6. 🗄️ Schéma de base de données et normalisation

### 🔹 Base vectorielle (ChromaDB)
Stockage des embeddings sous la structure suivante :
- **ID** : Identifiant unique du chunk.
- **Texte** : Contenu textuel splitté.
- **Embedding** : Vecteur numérique représentant le sens du texte.
- **Métadonnées** : Source (nom du PDF), page, chapitre.

### 🔹 Normalisation
- Séparation claire entre contenu brut et représentations vectorielles.
- Élimination des redondances via un **chunking optimisé** (RecursiveCharacterTextSplitter).
- Indexation optimisée pour une recherche de similarité rapide.

---

## 7. ⚙️ Implémentation

### 🔹 Technologies utilisées
- **Langage** : Python 3.9+
- **Backend** : FastAPI, LangChain
- **Frontend** : React.js, TailwindCSS (optionnel)
- **Vector DB** : ChromaDB
- **LLMs** : Ollama (Llama 2/3), Groq API, HuggingFace
- **Environnement** : Node.js / npm

---

## 🚀 Installation Rapide

```bash
# 1. Cloner le projet
git clone <votre-repo-url>
cd <nom-du-repo>

# 2. Configurer le Backend (ex: chatbot_api)
cd chatbot_api/backend
pip install -r requirements.txt
cp .env.example .env  # Puis éditez votre clé API

# 3. Configurer le Frontend
cd ../frontend
npm install
npm run dev
```

---

## 8. 🔐 Sécurité et authentification
- Gestion des clés API via fichiers `.env` ignorés par Git.
- Isolation totale des données dans la version locale (On-premise).
- Exclusion des fichiers sensibles via un `.gitignore` rigoureux.
- Aucune exposition des documents internes sur le web.

---

## 9. 📈 Résultats et réalisations

### ✅ Fonctionnalités réalisées
- Chatbot fonctionnel multi-versions.
- Recherche sémantique performante.
- Interface utilisateur intuitive.
- Intégration complète du cycle RAG.

### 🚀 Performances
- Réponses rapides et contextualisées.
- Haute pertinence grâce au filtrage des métadonnées.
- Réduction significative du bruit informationnel par rapport à une recherche textuelle classique.

---

## 10. 🔮 Perspectives d’amélioration
- Ajout d’un système de **scoring** de la qualité des réponses.
- Support **multi-langues** (Français, Anglais, etc.).
- Intégration avec les **ERP / SI** existants de l'entreprise.
- **Fine-tuning** des modèles sur le jargon spécifique aux normes ISO.
- Dashboard d'analytics pour les administrateurs.

---

## 11. 📌 Conclusion
Ce projet démontre la puissance des systèmes RAG appliqués au domaine professionnel, sécurisant l'accès à l'information critique des normes ISO. C'est une solution **scalable, modulaire et adaptable** aux besoins réels du secteur industriel.

---

## 👨‍💻 Auteur
Projet réalisé dans le cadre d'un projet académique en IA Appliquée.

## 📄 Licence
Ce projet est destiné à un usage éducatif et expérimental.