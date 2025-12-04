from django.db import models


# TABLE 1 — Academic Notes
class NoteEtudiant(models.Model):
    student_name = models.CharField(max_length=200)
    niveau = models.CharField(
        max_length=50,
        choices=[
            ("bac", "Baccalauréat"),
            ("licence1", "1ère Licence"),
            ("licence2", "2ème Licence"),
            ("licence3", "3ème Licence"),
            ("master1", "1ère Master"),
            ("master2", "2ème Master"),
        ]
    )
    moyenne = models.CharField(max_length=20, null=True, blank=True)
    annee_scolaire = models.CharField(max_length=20, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_name} - {self.niveau}"


# TABLE 2 — Financial Situation
class SituationFinanciere(models.Model):
    nom = models.CharField(max_length=200, null=True, blank=True)
    total = models.CharField(max_length=50, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Situation Financière - {self.nom}"
