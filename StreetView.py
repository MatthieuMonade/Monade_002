import requests
from dotenv import load_dotenv
import os

# Charger le fichier .env
load_dotenv()

# Configurer la clé API
api_key=os.getenv("STREET_API_KEY")
API_KEY=api_key

# Adresse du bâtiment dont vous souhaitez la vue
adresse = "100 boulevard Malesherbe Paris"

# Paramètres de la vue
largeur = 600
hauteur = 400
orientation = 240  # 0 (Nord), 90 (Est), 180 (Sud), 270 (Ouest)
inclinaison = 0      # -90 (vers le bas) à 90 (vers le haut)
champ_de_vision = 120 # Plus le nombre est petit, plus le "zoom" est important

# --- Construction de l'URL de la requête ---
# La fonction requests.utils.quote() est utilisée pour encoder l'adresse
# afin qu'elle soit valide dans une URL.
params = {
    "size": f"{largeur}x{hauteur}",
    "location": adresse,
    "heading": orientation,
    "pitch": inclinaison,
    "fov": champ_de_vision,
    "key": api_key
}

# L'API Street View Static ne fonctionne pas avec les paramètres dans l'URL.
# Il faut tout mettre dans l'URL.
# La fonction requests.utils.quote n'est donc pas nécessaire ici.
url = f"https://maps.googleapis.com/maps/api/streetview?size={largeur}x{hauteur}&location={requests.utils.quote(adresse)}&heading={orientation}&pitch={inclinaison}&fov={champ_de_vision}&key={API_KEY}"

# --- Téléchargement de l'image ---
print("Téléchargement de l'image Street View...")
try:
    reponse = requests.get(url, stream=True)
    reponse.raise_for_status()  # Lève une exception pour les codes d'erreur HTTP

    # Nom du fichier de sortie
    nom_fichier = "street_view_image.jpg"

    # Écriture de l'image dans un fichier
    with open(nom_fichier, 'wb') as fichier:
        for bloc in reponse.iter_content(1024):
            fichier.write(bloc)

    print(f"Image téléchargée avec succès et enregistrée sous : {os.path.abspath(nom_fichier)}")

except requests.exceptions.RequestException as e:
    print(f"Erreur lors du téléchargement de l'image : {e}")