import json
import os
import re
from django.shortcuts import render
from django.core.files.storage import default_storage
from .services.ocr_reader import extract_text
from .models import NoteEtudiant, SituationFinanciere
from groq import Groq


# -------------- GROQ JSON CLEANER -----------------
def clean_json_llm_response(response_text):
    match = re.search(r'\{.*\}', response_text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return {"error": "JSON mal formé", "raw": match.group(0)}
    return {"error": "Pas de JSON détecté", "raw": response_text}


# -------------- OCR + LLM -----------------
def extract_text_and_llm(uploaded_file, client, type_doc):
    path = default_storage.save(uploaded_file.name, uploaded_file)
    full_path = default_storage.path(path)

    text = "\n".join(extract_text(full_path))

    prompt = f"""
Tu es un extracteur intelligent de documents français.

📌 TYPE DE DOCUMENT : {type_doc}

Si c'est un RELEVE DE NOTES :
➡️ retourne STRICTEMENT un JSON :
{{
  "releve_notes": {{
    "nom": "Prénom Nom",
    "moyenne": "<string|null>",
    "annee_scolaire": "<string|null>",
    "type": "<bac|1ere licence|2eme licence|3eme licence|1ère master|2ème master|null>"
  }}
}}

Si c'est un RELEVE BANCAIRE :
➡️ retourne STRICTEMENT un JSON :
{{
  "releve_bancaire": {{
      "nom": "<string|null>",
      "total": "<string|null>"
  }}
}}

Si c'est une PIECE D'IDENTITÉ :
➡️ retourne STRICTEMENT :
{{
  "identite": {{
      "nom": "<string|null>",
      "numero": "<cin ou passport|null>"
  }}
}}

⚠️ AUCUN TEXTE EN DEHORS DU JSON.
{text}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        stream=False
    )

    return clean_json_llm_response(response.choices[0].message.content)


# -------------- MAIN VIEW -----------------
def upload_and_process(request):
    context = {}
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    if request.method == "POST":
        files = {
            "piece_identite": request.FILES.get("piece_identite"),
            "releve_notes": request.FILES.get("releve_notes"),
            "releve_bancaire": request.FILES.get("releve_bancaire"),
            "justif_domicile": request.FILES.get("justif_domicile"),
            "autre_document": request.FILES.get("autre_document"),
        }

        results = {}

        for key, file in files.items():
            if file:
                text = extract_text_and_llm(file, client, key)
                results[key] = text

                # STOCKAGE si notes détectées
                if "releve_notes" in text:
                    rn = text["releve_notes"]
                    NoteEtudiant.objects.create(
                        student_name=rn.get("nom", "Inconnu"),
                        niveau=rn.get("type"),
                        moyenne=rn.get("moyenne"),
                        annee_scolaire=rn.get("annee_scolaire"),
                    )

                # STOCKAGE si situation bancaire détectée
                if "releve_bancaire" in text:
                    SituationFinanciere.objects.create(
                        nom=text["releve_bancaire"].get("nom"),
                        total=text["releve_bancaire"].get("total"),
                    )

        context["results"] = json.dumps(results, indent=2, ensure_ascii=False)

    return render(request, "ocrapp/upload_and_process.html", context)
