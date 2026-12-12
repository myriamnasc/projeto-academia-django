from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AlunoViewSet,
    InstrutorViewSet,
    PlanoViewSet,
    TreinoViewSet,
    resumo_alunos,
)

router = DefaultRouter()
router.register("alunos", AlunoViewSet, basename="aluno")
router.register("planos", PlanoViewSet, basename="plano")
router.register("instrutores", InstrutorViewSet, basename="instrutor")
router.register("treinos", TreinoViewSet, basename="treino")

urlpatterns = [
    # Declarada antes do router para não ser interpretada como /alunos/{id}/.
    path("alunos/resumo/", resumo_alunos, name="aluno-resumo"),
    path("", include(router.urls)),
]
