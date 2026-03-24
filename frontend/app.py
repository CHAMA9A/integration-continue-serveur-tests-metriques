"""
Interface Streamlit pour la gestion des produits — Boutique en ligne.
Appelle l'API FastAPI via la bibliothèque requests.
"""

import streamlit as st
import requests

# URL locale pour le développement (en production Vercel, le frontend statique public/ est utilisé)
API_BASE_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Boutique en ligne — Gestion Produits",
    page_icon="🛒",
    layout="wide",
)

# ─── En-tête principal ────────────────────────────────────────────────────────
st.title("🛒 Boutique en ligne — Gestion des Produits")
st.caption("Application de gestion de catalogue produits — Backend FastAPI · Frontend Streamlit")
st.divider()

# ─── Barre latérale : navigation + documentation ──────────────────────────────
with st.sidebar:
    st.header("🧭 Navigation")
    menu = st.selectbox(
        "Choisir une page",
        ["📋 Liste des produits", "➕ Ajouter un produit", "✏️ Modifier un produit", "🗑️ Supprimer un produit"],
        label_visibility="collapsed",
    )

    st.divider()

    st.header("📖 Documentation")

    with st.expander("📋 Liste des produits"):
        st.markdown("""
**Endpoint appelé :** `GET /products`

Affiche tous les produits du catalogue.
Cliquez sur un produit pour voir ses détails complets.

**Champs affichés :**
- `id` — identifiant unique
- `nom` — nom du produit
- `description` — description détaillée
- `prix` — prix en euros (€)
- `quantite_stock` — unités disponibles
        """)

    with st.expander("➕ Ajouter un produit"):
        st.markdown("""
**Endpoint appelé :** `POST /products`

Crée un nouveau produit dans le catalogue.

**Règles de validation :**
- `nom` — obligatoire, max 100 caractères
- `description` — obligatoire
- `prix` — doit être **strictement > 0**
- `quantite_stock` — doit être **>= 0** (0 = rupture de stock)

**Réponse attendue :** `201 Created`
        """)

    with st.expander("✏️ Modifier un produit"):
        st.markdown("""
**Endpoint appelé :** `PUT /products/{id}`

Met à jour un produit existant.
La mise à jour est **partielle** : seuls les champs modifiés sont envoyés.

**Règles de validation :**
- Mêmes contraintes que la création
- L'`id` du produit ne peut pas être modifié

**Réponse attendue :** `200 OK` avec le produit mis à jour
        """)

    with st.expander("🗑️ Supprimer un produit"):
        st.markdown("""
**Endpoint appelé :** `DELETE /products/{id}`

Supprime définitivement un produit du catalogue.

⚠️ **Attention :** cette action est **irréversible**.
Le produit sera immédiatement retiré du catalogue.

**Réponse attendue :** `204 No Content`
        """)

    st.divider()

    st.header("🔌 Connexion API")
    st.code(API_BASE_URL, language=None)
    try:
        r = requests.get(f"{API_BASE_URL}/", timeout=2)
        if r.status_code == 200:
            st.success("API connectée ✅")
            st.caption(f"Version : {r.json().get('version', '?')}")
        else:
            st.error("API inaccessible ❌")
    except Exception:
        st.error("API inaccessible ❌")
        st.caption("Lancez le backend : `uvicorn app.main:app --reload`")

    st.divider()
    st.markdown(
        "<small>📚 [Swagger UI](http://localhost:8000/docs) · [ReDoc](http://localhost:8000/redoc)</small>",
        unsafe_allow_html=True,
    )


# ─── Utilitaire : récupérer les produits ──────────────────────────────────────
def fetch_products():
    """Récupère tous les produits depuis l'API."""
    try:
        response = requests.get(f"{API_BASE_URL}/products", timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Impossible de se connecter à l'API. Assurez-vous que le backend est lancé sur http://localhost:8000")
        return []
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Erreur lors de la récupération des produits : {e}")
        return []


# ═════════════════════════════════════════════════════════════════════════════
# PAGE — Liste des produits
# ═════════════════════════════════════════════════════════════════════════════
if menu == "📋 Liste des produits":
    st.header("📋 Liste des produits")

    # ── Documentation de la page ──────────────────────────────────────────────
    with st.expander("ℹ️ À propos de cette page", expanded=False):
        st.markdown("""
Cette page affiche **tous les produits** présents dans le catalogue.

| Colonne | Description |
|---------|-------------|
| **ID** | Identifiant unique attribué automatiquement lors de la création |
| **Nom** | Nom commercial du produit |
| **Description** | Description détaillée du produit |
| **Prix** | Prix de vente en euros (€) |
| **Stock** | Nombre d'unités disponibles (0 = rupture de stock) |

> **Astuce :** Cliquez sur un produit pour déplier ses détails complets.
> Utilisez le bouton **Rafraîchir** pour recharger les données depuis l'API.
        """)

    col_refresh, col_count = st.columns([1, 5])
    with col_refresh:
        if st.button("🔄 Rafraîchir"):
            st.rerun()

    products = fetch_products()

    with col_count:
        if products:
            st.info(f"**{len(products)}** produit(s) dans le catalogue")

    if not products:
        st.info("📭 Aucun produit disponible pour l'instant. Utilisez **➕ Ajouter un produit** pour commencer.")
    else:
        for product in products:
            stock_label = f"{product['quantite_stock']} unité(s)"
            if product["quantite_stock"] == 0:
                stock_label = "⚠️ Rupture de stock"

            with st.expander(f"#{product['id']} — {product['nom']}  |  {product['prix']} €  |  Stock : {stock_label}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**📝 Description**")
                    st.write(product["description"])
                    st.markdown(f"**💶 Prix**")
                    st.write(f"{product['prix']} €")
                with col2:
                    st.markdown(f"**📦 Stock**")
                    if product["quantite_stock"] == 0:
                        st.warning("Rupture de stock (0 unité)")
                    else:
                        st.write(f"{product['quantite_stock']} unité(s) disponible(s)")
                    st.markdown(f"**🔑 ID**")
                    st.code(str(product["id"]), language=None)


# ═════════════════════════════════════════════════════════════════════════════
# PAGE — Ajouter un produit
# ═════════════════════════════════════════════════════════════════════════════
elif menu == "➕ Ajouter un produit":
    st.header("➕ Ajouter un produit")

    # ── Documentation de la page ──────────────────────────────────────────────
    with st.expander("ℹ️ À propos de cette page", expanded=False):
        st.markdown("""
Cette page permet de **créer un nouveau produit** dans le catalogue via l'API.

**Fonctionnement :**
1. Remplissez tous les champs marqués d'un astérisque `*`
2. Cliquez sur **✅ Ajouter le produit**
3. L'API retourne le produit créé avec son `id` généré automatiquement

**Contraintes de validation :**

| Champ | Règle |
|-------|-------|
| `nom` | Obligatoire — 1 à 100 caractères |
| `description` | Obligatoire — texte libre |
| `prix` | Obligatoire — nombre décimal **strictement positif** (ex : `9.99`) |
| `quantite_stock` | Obligatoire — entier **>= 0** (`0` signifie rupture de stock) |

> **Endpoint API :** `POST /products` → réponse `201 Created`
        """)

    st.markdown("Les champs marqués `*` sont obligatoires.")

    with st.form("form_add_product"):
        nom = st.text_input(
            "Nom du produit *",
            placeholder="Ex : T-shirt bleu",
            help="Nom commercial du produit. Maximum 100 caractères.",
        )
        description = st.text_area(
            "Description *",
            placeholder="Ex : T-shirt en coton 100%, taille L, lavable en machine",
            help="Description détaillée du produit (matière, taille, couleur, etc.).",
        )
        col_prix, col_stock = st.columns(2)
        with col_prix:
            prix = st.number_input(
                "Prix (€) *",
                min_value=0.01,
                step=0.01,
                format="%.2f",
                help="Prix de vente en euros. Doit être supérieur à 0.",
            )
        with col_stock:
            quantite_stock = st.number_input(
                "Quantité en stock *",
                min_value=0,
                step=1,
                help="Nombre d'unités disponibles. Entrez 0 pour indiquer une rupture de stock.",
            )
        submitted = st.form_submit_button("✅ Ajouter le produit", use_container_width=True)

    if submitted:
        if not nom or not description:
            st.warning("⚠️ Veuillez remplir tous les champs obligatoires (`nom` et `description`).")
        else:
            payload = {
                "nom": nom,
                "description": description,
                "prix": prix,
                "quantite_stock": int(quantite_stock),
            }
            try:
                response = requests.post(f"{API_BASE_URL}/products", json=payload, timeout=5)
                if response.status_code == 201:
                    created = response.json()
                    st.success(f"✅ Produit **{created['nom']}** ajouté avec succès (ID : `{created['id']}`).")
                    with st.expander("📄 Détails du produit créé"):
                        st.json(created)
                else:
                    st.error(f"❌ Erreur {response.status_code} : {response.json().get('detail', 'Erreur inconnue')}")
            except requests.exceptions.ConnectionError:
                st.error("❌ Impossible de se connecter à l'API. Vérifiez que le backend est lancé.")


# ═════════════════════════════════════════════════════════════════════════════
# PAGE — Modifier un produit
# ═════════════════════════════════════════════════════════════════════════════
elif menu == "✏️ Modifier un produit":
    st.header("✏️ Modifier un produit")

    # ── Documentation de la page ──────────────────────────────────────────────
    with st.expander("ℹ️ À propos de cette page", expanded=False):
        st.markdown("""
Cette page permet de **modifier un produit existant** dans le catalogue.

**Fonctionnement :**
1. Sélectionnez le produit à modifier dans la liste déroulante
2. Les champs du formulaire sont **pré-remplis** avec les valeurs actuelles
3. Modifiez uniquement les champs souhaités
4. Cliquez sur **💾 Enregistrer les modifications**

**Mise à jour partielle :**
La modification est partielle — vous pouvez ne changer qu'un seul champ
(par exemple, seulement le prix) sans toucher aux autres.

**Contraintes de validation :**

| Champ | Règle |
|-------|-------|
| `nom` | 1 à 100 caractères |
| `description` | texte non vide |
| `prix` | nombre décimal **strictement positif** |
| `quantite_stock` | entier **>= 0** |

> **Endpoint API :** `PUT /products/{id}` → réponse `200 OK`
        """)

    products = fetch_products()
    if not products:
        st.info("📭 Aucun produit à modifier. Créez d'abord un produit via **➕ Ajouter un produit**.")
    else:
        options = {f"#{p['id']} — {p['nom']}": p for p in products}
        selected_label = st.selectbox(
            "Choisir un produit à modifier",
            list(options.keys()),
            help="Sélectionnez le produit dont vous souhaitez modifier les informations.",
        )
        selected = options[selected_label]

        st.markdown("---")
        st.markdown("**Valeurs actuelles du produit sélectionné :**")
        col_a, col_b, col_c, col_d = st.columns(4)
        col_a.metric("ID", selected["id"])
        col_b.metric("Prix actuel", f"{selected['prix']} €")
        col_c.metric("Stock actuel", selected["quantite_stock"])
        col_d.metric("Nom actuel", selected["nom"][:20] + ("…" if len(selected["nom"]) > 20 else ""))
        st.markdown("---")

        with st.form("form_update_product"):
            st.markdown("**Nouvelles valeurs :**")
            new_nom = st.text_input(
                "Nom",
                value=selected["nom"],
                help="Modifiez le nom du produit.",
            )
            new_description = st.text_area(
                "Description",
                value=selected["description"],
                help="Modifiez la description du produit.",
            )
            col_prix, col_stock = st.columns(2)
            with col_prix:
                new_prix = st.number_input(
                    "Prix (€)",
                    min_value=0.01,
                    step=0.01,
                    value=float(selected["prix"]),
                    format="%.2f",
                    help="Modifiez le prix du produit.",
                )
            with col_stock:
                new_stock = st.number_input(
                    "Quantité en stock",
                    min_value=0,
                    step=1,
                    value=int(selected["quantite_stock"]),
                    help="Modifiez la quantité en stock. Mettez 0 pour indiquer une rupture.",
                )
            submitted = st.form_submit_button("💾 Enregistrer les modifications", use_container_width=True)

        if submitted:
            payload = {
                "nom": new_nom,
                "description": new_description,
                "prix": new_prix,
                "quantite_stock": int(new_stock),
            }
            try:
                response = requests.put(f"{API_BASE_URL}/products/{selected['id']}", json=payload, timeout=5)
                if response.status_code == 200:
                    updated = response.json()
                    st.success(f"✅ Produit **{updated['nom']}** mis à jour avec succès.")
                    with st.expander("📄 Détails du produit mis à jour"):
                        st.json(updated)
                else:
                    st.error(f"❌ Erreur {response.status_code} : {response.json().get('detail', 'Erreur inconnue')}")
            except requests.exceptions.ConnectionError:
                st.error("❌ Impossible de se connecter à l'API. Vérifiez que le backend est lancé.")


# ═════════════════════════════════════════════════════════════════════════════
# PAGE — Supprimer un produit
# ═════════════════════════════════════════════════════════════════════════════
elif menu == "🗑️ Supprimer un produit":
    st.header("🗑️ Supprimer un produit")

    # ── Documentation de la page ──────────────────────────────────────────────
    with st.expander("ℹ️ À propos de cette page", expanded=False):
        st.markdown("""
Cette page permet de **supprimer définitivement** un produit du catalogue.

**Fonctionnement :**
1. Sélectionnez le produit à supprimer dans la liste déroulante
2. Vérifiez les informations affichées
3. Cliquez sur **🗑️ Confirmer la suppression**

> ⚠️ **Attention :** la suppression est **irréversible**.
> Le produit sera définitivement retiré du catalogue et ne pourra pas être récupéré.

**Endpoint API :** `DELETE /products/{id}` → réponse `204 No Content`

> **Conseil :** Si vous souhaitez simplement désactiver un produit,
> préférez mettre sa `quantite_stock` à `0` via la page **✏️ Modifier un produit**.
        """)

    products = fetch_products()
    if not products:
        st.info("📭 Aucun produit à supprimer. Le catalogue est vide.")
    else:
        options = {f"#{p['id']} — {p['nom']}": p for p in products}
        selected_label = st.selectbox(
            "Choisir un produit à supprimer",
            list(options.keys()),
            help="Sélectionnez le produit que vous souhaitez supprimer définitivement.",
        )
        selected = options[selected_label]

        st.markdown("---")
        st.markdown("**Récapitulatif du produit sélectionné :**")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**🔑 ID :** `{selected['id']}`")
            st.markdown(f"**🏷️ Nom :** {selected['nom']}")
            st.markdown(f"**📝 Description :** {selected['description']}")
        with col2:
            st.markdown(f"**💶 Prix :** {selected['prix']} €")
            st.markdown(f"**📦 Stock :** {selected['quantite_stock']} unité(s)")

        st.markdown("---")
        st.error(
            f"⚠️ Vous êtes sur le point de supprimer **{selected['nom']}** (ID : `{selected['id']}`). "
            "Cette action est **irréversible**."
        )

        col_btn, col_info = st.columns([1, 3])
        with col_btn:
            confirm = st.button("🗑️ Confirmer la suppression", type="primary", use_container_width=True)
        with col_info:
            st.caption("Après confirmation, le produit sera immédiatement retiré du catalogue.")

        if confirm:
            try:
                response = requests.delete(f"{API_BASE_URL}/products/{selected['id']}", timeout=5)
                if response.status_code == 204:
                    st.success(f"✅ Produit **{selected['nom']}** (ID : `{selected['id']}`) supprimé avec succès.")
                    st.rerun()
                else:
                    st.error(f"❌ Erreur {response.status_code} : {response.json().get('detail', 'Erreur inconnue')}")
            except requests.exceptions.ConnectionError:
                st.error("❌ Impossible de se connecter à l'API. Vérifiez que le backend est lancé.")
