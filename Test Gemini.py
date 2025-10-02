import google.generativeai as genai
from dotenv import load_dotenv
import os

# Charger le fichier .env
load_dotenv()

# Configurer la clé API
api_key=os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

# Initialiser le modèle Gemini
model = genai.GenerativeModel("gemini-2.0-flash")

# Créer une instruction
prompt = "Écris un texte de 200 mots sur Reyner Banham."

# Générer du contenu
response = model.generate_content(prompt)

# Afficher le résultat
print(response.text)