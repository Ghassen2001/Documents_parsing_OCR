from django.contrib import admin
from django.urls import path
from .views import (
    upload_and_process  # ⬅️ NEW VIEW
)

urlpatterns = [
    path('admin/', admin.site.urls),



    # 🔹 Nouvelle page upload tout-en-un
    path('upload/', upload_and_process, name='upload_and_process'),

   
]
