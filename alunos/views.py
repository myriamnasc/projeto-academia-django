from django.db import IntegrityError, transaction
from django.db.models import Count, ProtectedError, Sum
from django.http import Http404
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response

from .models import Aluno, Instrutor, Plano, Treino
from .serializers import (
    AlunoSerializer,
    InstrutorSerializer,
    PlanoSerializer,
    TreinoSerializer,
)

VALORES_BOOLEANOS = {
    "true": True,
    "1": True,
    "sim": True,
    "false": False,
    "0": False,
    "nao": False,
    "não": False,
}


def filtro_booleano(queryset, params, campo):
    """Aplica ?campo=true/false; valor inválido gera HTTP 400."""
    valor = params.get(campo)
    if valor is None:
        return queryset
    chave = valor.strip().lower()
    if chave not in VALORES_BOOLEANOS:
        raise ValidationError(
            {campo: f"Valor inválido para o filtro '{campo}'. Use true ou false."}
        )
    return queryset.filter(**{campo: VALORES_BOOLEANOS[chave]})


def filtro_fk(queryset, params, campo, model, nome_entidade):
    """Aplica ?campo=<id>; id não numérico ou inexistente gera HTTP 400."""
    valor = params.get(campo)
    if valor is None:
        return queryset
    valor = valor.strip()
    if not valor.isdigit():
        raise ValidationError(
            {campo: f"Id de {nome_entidade} inválido. Informe um número inteiro."}
        )
    if not model.objects.filter(pk=valor).exists():
        raise ValidationError({campo: f"{nome_entidade.capitalize()} com id {valor} não encontrado."})
    return queryset.filter(**{f"{campo}_id": int(valor)})


class BaseViewSet(viewsets.ModelViewSet):
    """
    Comportamento comum:
    - 404 com mensagem em português quando o id da URL não existe;
    - 409 (Conflict) ao excluir um registro protegido por on_delete=PROTECT.
    """

    nome_entidade = "registro"
    mensagem_protegido = "Este registro possui vínculos e não pode ser excluído."

    def get_object(self):
        try:
            return super().get_object()
        except Http404:
            raise NotFound(f"{self.nome_entidade.capitalize()} não encontrado.")

    def destroy(self, request, *args, **kwargs):
        instancia = self.get_object()
        try:
            instancia.delete()
        except ProtectedError as erro:
            return Response(
                {
                    "detail": self.mensagem_protegido,
                    "vinculos": len(erro.protected_objects),
                },
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------------------
# Plano
# ---------------------------------------------------------------------------
class PlanoViewSet(BaseViewSet):
    """CRUD de planos. DELETE retorna 409 se houver alunos no plano."""

    serializer_class = PlanoSerializer
    nome_entidade = "plano"
    mensagem_protegido = (
        "Este plano possui alunos vinculados e não pode ser excluído. "
        "Transfira os alunos para outro plano ou desative o plano."
    )
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["nome"]
    ordering_fields = ["nome", "duracao_meses", "valor_mensal"]
    ordering = ["nome"]

    def get_queryset(self):
        return filtro_booleano(Plano.objects.all(), self.request.query_params, "ativo")


# ---------------------------------------------------------------------------
# Instrutor
# ---------------------------------------------------------------------------
class InstrutorViewSet(BaseViewSet):
    """CRUD de instrutores. DELETE retorna 409 se houver treinos do instrutor."""

    serializer_class = InstrutorSerializer
    nome_entidade = "instrutor"
    mensagem_protegido = (
        "Este instrutor possui treinos vinculados e não pode ser excluído. "
        "Transfira os treinos para outro instrutor ou desative o instrutor."
    )
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["nome", "cref", "especialidade"]
    ordering_fields = ["nome", "especialidade"]
    ordering = ["nome"]

    def get_queryset(self):
        return filtro_booleano(Instrutor.objects.all(), self.request.query_params, "ativo")


# ---------------------------------------------------------------------------
# Treino
# ---------------------------------------------------------------------------
class TreinoViewSet(BaseViewSet):
    """CRUD de treinos. Filtros: ?aluno=<id> e ?instrutor=<id>."""

    serializer_class = TreinoSerializer
    nome_entidade = "treino"
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["nome", "objetivo"]
    ordering_fields = ["nome", "criado_em"]
    ordering = ["-criado_em"]

    def get_queryset(self):
        queryset = Treino.objects.select_related("aluno", "instrutor")
        params = self.request.query_params
        queryset = filtro_fk(queryset, params, "aluno", Aluno, "aluno")
        queryset = filtro_fk(queryset, params, "instrutor", Instrutor, "instrutor")
        return queryset


# ---------------------------------------------------------------------------
# Aluno
# ---------------------------------------------------------------------------
class AlunoViewSet(BaseViewSet):
    """CRUD completo de alunos (GET, POST, PUT, PATCH, DELETE)."""

    serializer_class = AlunoSerializer
    nome_entidade = "aluno"
    # ?search=texto busca em nome e CPF; ?ordering=campo (ou -campo) ordena a lista.
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["nome", "cpf"]
    ordering_fields = ["nome", "data_nascimento", "valor_mensalidade", "data_matricula"]
    ordering = ["nome"]

    def _salvar(self, serializer):
        # Protege contra cadastros simultâneos com o mesmo CPF (restrição unique do banco).
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError:
            raise ValidationError({"cpf": ["Já existe um aluno cadastrado com este CPF."]})

    def perform_create(self, serializer):
        self._salvar(serializer)

    def perform_update(self, serializer):
        self._salvar(serializer)

    def get_queryset(self):
        queryset = Aluno.objects.select_related("plano")
        params = self.request.query_params

        queryset = filtro_booleano(queryset, params, "ativo")
        # GET /api/alunos/?plano=1 -> alunos do plano de id 1.
        queryset = filtro_fk(queryset, params, "plano", Plano, "plano")

        nome = params.get("nome")
        if nome:
            queryset = queryset.filter(nome__icontains=nome.strip())

        return queryset

    def _inativar(self, mensagem_conflito):
        """Define ativo=False; retorna 409 se o aluno já estiver inativo."""
        aluno = self.get_object()
        if not aluno.ativo:
            return Response({"detail": mensagem_conflito}, status=status.HTTP_409_CONFLICT)
        aluno.ativo = False
        aluno.save(update_fields=["ativo"])
        return Response(self.get_serializer(aluno).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    def cancelar_matricula(self, request, pk=None):
        """Ação obrigatória do Grupo 04: POST /api/alunos/{id}/cancelar_matricula/.

        Cancela a matrícula (ativo=False). Se o aluno já estiver inativo, retorna 409.
        """
        return self._inativar("A matrícula deste aluno já está cancelada (aluno inativo).")

    @action(detail=True, methods=["post"])
    def desativar(self, request, pk=None):
        """Mantida por compatibilidade: mesma regra de cancelar_matricula."""
        return self._inativar("Este aluno já está inativo e não pode ser desativado novamente.")

    @action(detail=True, methods=["post"])
    def ativar(self, request, pk=None):
        """Regra de negócio: não é possível ativar um aluno já ativo."""
        aluno = self.get_object()
        if aluno.ativo:
            return Response(
                {"detail": "Este aluno já está ativo."},
                status=status.HTTP_409_CONFLICT,
            )
        aluno.ativo = True
        aluno.save(update_fields=["ativo"])
        return Response(self.get_serializer(aluno).data, status=status.HTTP_200_OK)


@api_view(["GET"])
def resumo_alunos(request):
    """Rota auxiliar com estatísticas dos alunos (escrita com @api_view)."""
    total = Aluno.objects.count()
    ativos = Aluno.objects.filter(ativo=True).count()

    contagem = dict(
        Aluno.objects.values_list("plano").annotate(qtd=Count("id")).order_by()
    )
    por_plano = {
        plano.nome: contagem.get(plano.pk, 0) for plano in Plano.objects.order_by("nome")
    }

    receita = Aluno.objects.filter(ativo=True).aggregate(total=Sum("valor_mensalidade"))
    receita_ativos = receita["total"] or 0

    return Response(
        {
            "total_alunos": total,
            "alunos_ativos": ativos,
            "alunos_inativos": total - ativos,
            "alunos_por_plano": por_plano,
            "receita_mensal_ativos": f"{receita_ativos:.2f}",
        }
    )
