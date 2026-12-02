from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AlunoViewSet, resumo_alunos

router = DefaultRouter()
router.register("alunos", AlunoViewSet, basename="aluno")

urlpatterns = [
    # Declarada antes do router para não ser interpretada como /alunos/{id}/.
    path("alunos/resumo/", resumo_alunos, name="aluno-resumo"),
    path("", include(router.urls)),
]
