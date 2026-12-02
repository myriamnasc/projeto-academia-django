from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import patch

from django.conf import settings
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .admin import AlunoAdmin
from .models import Aluno
from .serializers import AlunoSerializer, calcular_idade, cpf_valido

CPF_VALIDO_1 = "52998224725"
CPF_VALIDO_2 = "11144477735"
CPF_VALIDO_3 = "39053344705"


def anos_atras(anos):
    """Data de exatamente `anos` anos antes de hoje (29/02 vira 28/02)."""
    hoje = timezone.localdate()
    try:
        return hoje.replace(year=hoje.year - anos)
    except ValueError:
        return hoje.replace(year=hoje.year - anos, day=28)


class CalcularIdadeTests(APITestCase):
    def test_antes_durante_e_depois_do_aniversario(self):
        nascimento = date(2010, 6, 15)
        self.assertEqual(calcular_idade(nascimento, date(2024, 6, 14)), 13)
        self.assertEqual(calcular_idade(nascimento, date(2024, 6, 15)), 14)
        self.assertEqual(calcular_idade(nascimento, date(2024, 12, 31)), 14)

    def test_nascido_em_29_de_fevereiro(self):
        nascimento = date(2008, 2, 29)
        self.assertEqual(calcular_idade(nascimento, date(2022, 2, 28)), 13)
        self.assertEqual(calcular_idade(nascimento, date(2022, 3, 1)), 14)


class CpfValidoTests(APITestCase):
    def test_cpfs_validos(self):
        for cpf in (CPF_VALIDO_1, CPF_VALIDO_2, CPF_VALIDO_3):
            self.assertTrue(cpf_valido(cpf), cpf)

    def test_cpfs_invalidos(self):
        for cpf in ("52998224724", "11111111111", "123", "abcdefghijk", ""):
            self.assertFalse(cpf_valido(cpf), cpf)


class AlunoAPITests(APITestCase):
    def setUp(self):
        self.lista_url = reverse("aluno-list")
        self.resumo_url = reverse("aluno-resumo")
        self.aluno = Aluno.objects.create(
            nome="Ana Souza",
            cpf=CPF_VALIDO_1,
            data_nascimento=date(1995, 5, 10),
            plano=Aluno.Plano.MENSAL,
            valor_mensalidade=Decimal("120.00"),
            ativo=True,
        )
        self.inativo = Aluno.objects.create(
            nome="Bruno Lima",
            cpf=CPF_VALIDO_2,
            data_nascimento=date(1990, 1, 20),
            plano=Aluno.Plano.ANUAL,
            valor_mensalidade=Decimal("90.00"),
            ativo=False,
        )

    def detalhe_url(self, pk):
        return reverse("aluno-detail", args=[pk])

    @staticmethod
    def nomes(resp):
        return [a["nome"] for a in resp.data["results"]]

    def payload(self, **extra):
        dados = {
            "nome": "Carla Mendes",
            "cpf": CPF_VALIDO_3,
            "data_nascimento": "2000-03-15",
            "plano": "trimestral",
            "valor_mensalidade": "105.50",
            "ativo": True,
        }
        dados.update(extra)
        return dados

    # ---------- CRUD ----------
    def test_listar_alunos(self):
        resp = self.client.get(self.lista_url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["count"], 2)
        self.assertEqual(len(resp.data["results"]), 2)

    def test_cadastrar_aluno(self):
        resp = self.client.post(self.lista_url, self.payload(), format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Aluno.objects.count(), 3)
        self.assertIn("id", resp.data)
        self.assertIn("data_matricula", resp.data)

    def test_cadastrar_cpf_formatado_e_normalizado(self):
        resp = self.client.post(
            self.lista_url, self.payload(cpf="390.533.447-05"), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp.data["cpf"], CPF_VALIDO_3)

    def test_campos_somente_leitura_ignorados(self):
        resp = self.client.post(
            self.lista_url,
            self.payload(id=999, data_matricula="2000-01-01T00:00:00Z"),
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertNotEqual(resp.data["id"], 999)
        self.assertFalse(resp.data["data_matricula"].startswith("2000"))

    def test_detalhar_aluno(self):
        resp = self.client.get(self.detalhe_url(self.aluno.pk))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["nome"], "Ana Souza")

    def test_substituir_aluno_put(self):
        dados = self.payload(cpf=CPF_VALIDO_1, nome="Ana Souza Lima", plano="anual")
        resp = self.client.put(self.detalhe_url(self.aluno.pk), dados, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.aluno.refresh_from_db()
        self.assertEqual(self.aluno.nome, "Ana Souza Lima")
        self.assertEqual(self.aluno.plano, "anual")

    def test_put_incompleto_retorna_400(self):
        resp = self.client.put(
            self.detalhe_url(self.aluno.pk), {"nome": "Só Nome"}, format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cpf", resp.data)

    def test_atualizar_parcial_patch(self):
        resp = self.client.patch(
            self.detalhe_url(self.aluno.pk), {"plano": "trimestral"}, format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.aluno.refresh_from_db()
        self.assertEqual(self.aluno.plano, "trimestral")

    def test_excluir_aluno(self):
        resp = self.client.delete(self.detalhe_url(self.aluno.pk))
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Aluno.objects.filter(pk=self.aluno.pk).exists())

    # ---------- Validações (400) ----------
    def test_cpf_invalido(self):
        resp = self.client.post(
            self.lista_url, self.payload(cpf="12345678900"), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            str(resp.data["cpf"][0]), "CPF inválido. Verifique os dígitos informados."
        )

    def test_cpf_com_letras_ou_formato_errado(self):
        for cpf in ("5299822472a5", "529-982-247.25", "529.982.24725x"):
            resp = self.client.post(self.lista_url, self.payload(cpf=cpf), format="json")
            self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST, cpf)
            self.assertEqual(
                str(resp.data["cpf"][0]),
                "CPF em formato inválido. Use 11 dígitos ou o formato 000.000.000-00.",
            )

    def test_cpf_duplicado_no_banco_retorna_400(self):
        # Simula a corrida: a validação passa, mas o banco rejeita pela restrição unique.
        with patch.object(
            AlunoSerializer, "validate_cpf", lambda self, v: CPF_VALIDO_1
        ):
            resp = self.client.post(self.lista_url, self.payload(), format="json")
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cpf", resp.data)

    def test_cpf_com_digitos_repetidos(self):
        resp = self.client.post(
            self.lista_url, self.payload(cpf="11111111111"), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_cpf_duplicado(self):
        resp = self.client.post(
            self.lista_url, self.payload(cpf=CPF_VALIDO_1), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            str(resp.data["cpf"][0]), "Já existe um aluno cadastrado com este CPF."
        )

    def test_cpf_duplicado_no_patch(self):
        resp = self.client.patch(
            self.detalhe_url(self.aluno.pk), {"cpf": CPF_VALIDO_2}, format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_mantendo_proprio_cpf(self):
        resp = self.client.patch(
            self.detalhe_url(self.aluno.pk), {"cpf": CPF_VALIDO_1}, format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_data_nascimento_futura(self):
        futura = (date.today() + timedelta(days=1)).isoformat()
        resp = self.client.post(
            self.lista_url, self.payload(data_nascimento=futura), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            str(resp.data["data_nascimento"][0]),
            "A data de nascimento não pode estar no futuro.",
        )

    def test_idade_minima_14_anos(self):
        # Um dia antes de completar 14 anos: rejeitado.
        quase_14 = (anos_atras(14) + timedelta(days=1)).isoformat()
        resp = self.client.post(
            self.lista_url, self.payload(data_nascimento=quase_14), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            str(resp.data["data_nascimento"][0]),
            "O aluno deve ter pelo menos 14 anos.",
        )
        self.assertFalse(Aluno.objects.filter(cpf=CPF_VALIDO_3).exists())

    def test_exatamente_14_anos_e_aceito(self):
        resp = self.client.post(
            self.lista_url,
            self.payload(data_nascimento=anos_atras(14).isoformat()),
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

    def test_patch_com_idade_menor_que_14_anos(self):
        resp = self.client.patch(
            self.detalhe_url(self.aluno.pk),
            {"data_nascimento": anos_atras(10).isoformat()},
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.aluno.refresh_from_db()
        self.assertEqual(self.aluno.data_nascimento, date(1995, 5, 10))

    def test_data_nascimento_formato_invalido(self):
        resp = self.client.post(
            self.lista_url, self.payload(data_nascimento="10/05/1995"), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("data_nascimento", resp.data)

    def test_valor_mensalidade_zero_ou_negativo(self):
        for valor in ("0", "-10.00"):
            resp = self.client.post(
                self.lista_url, self.payload(valor_mensalidade=valor), format="json"
            )
            self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST, valor)
            self.assertEqual(
                str(resp.data["valor_mensalidade"][0]),
                "O valor da mensalidade deve ser maior que zero.",
            )

    def test_valor_mensalidade_invalido(self):
        resp = self.client.post(
            self.lista_url, self.payload(valor_mensalidade="abc"), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            str(resp.data["valor_mensalidade"][0]),
            "Informe um número válido para o valor da mensalidade.",
        )

    def test_plano_invalido(self):
        resp = self.client.post(
            self.lista_url, self.payload(plano="semanal"), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("plano", resp.data)

    def test_campos_obrigatorios(self):
        resp = self.client.post(self.lista_url, {}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(str(resp.data["nome"][0]), "O nome é obrigatório.")
        self.assertEqual(str(resp.data["cpf"][0]), "O CPF é obrigatório.")

    # ---------- 404 / 405 ----------
    def test_id_inexistente_404(self):
        url = self.detalhe_url(99999)
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(resp.data["detail"], "Aluno não encontrado.")
        self.assertEqual(
            self.client.put(url, self.payload(), format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(
            self.client.patch(url, {"nome": "Xxx"}, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            self.client.post(reverse("aluno-desativar", args=[99999])).status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_metodo_nao_permitido_405(self):
        self.assertEqual(
            self.client.delete(self.lista_url).status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
        self.assertEqual(
            self.client.post(self.resumo_url, {}).status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
        self.assertEqual(
            self.client.get(reverse("aluno-desativar", args=[self.aluno.pk])).status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    # ---------- Filtros ----------
    def test_filtro_ativo_true(self):
        resp = self.client.get(self.lista_url, {"ativo": "true"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(self.nomes(resp), ["Ana Souza"])

    def test_filtro_ativo_false(self):
        resp = self.client.get(self.lista_url, {"ativo": "false"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(self.nomes(resp), ["Bruno Lima"])

    def test_filtro_plano(self):
        resp = self.client.get(self.lista_url, {"plano": "mensal"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(self.nomes(resp), ["Ana Souza"])

    def test_filtro_combinado(self):
        resp = self.client.get(self.lista_url, {"plano": "anual", "ativo": "true"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(self.nomes(resp), [])

    def test_filtro_nome(self):
        resp = self.client.get(self.lista_url, {"nome": "bru"})
        self.assertEqual(self.nomes(resp), ["Bruno Lima"])

    # ---------- Extras: busca, ordenação e paginação ----------
    def test_busca_search_por_nome_e_cpf(self):
        resp = self.client.get(self.lista_url, {"search": "ana"})
        self.assertEqual(self.nomes(resp), ["Ana Souza"])
        resp = self.client.get(self.lista_url, {"search": CPF_VALIDO_2[:5]})
        self.assertEqual(self.nomes(resp), ["Bruno Lima"])

    def test_ordenacao_ordering(self):
        resp = self.client.get(self.lista_url, {"ordering": "valor_mensalidade"})
        self.assertEqual(self.nomes(resp), ["Bruno Lima", "Ana Souza"])
        resp = self.client.get(self.lista_url, {"ordering": "-nome"})
        self.assertEqual(self.nomes(resp), ["Bruno Lima", "Ana Souza"])

    def test_paginacao(self):
        for i in range(10):
            Aluno.objects.create(
                nome=f"Aluno Extra {i:02d}",
                cpf=f"{i:011d}",  # CPFs fictícios criados direto no banco
                data_nascimento=date(2000, 1, 1),
                valor_mensalidade=Decimal("100.00"),
            )
        pagina1 = self.client.get(self.lista_url)
        self.assertEqual(pagina1.data["count"], 12)
        self.assertEqual(len(pagina1.data["results"]), 10)
        self.assertIsNotNone(pagina1.data["next"])
        pagina2 = self.client.get(self.lista_url, {"page": 2})
        self.assertEqual(len(pagina2.data["results"]), 2)
        self.assertEqual(
            self.client.get(self.lista_url, {"page": 99}).status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_filtro_invalido_400(self):
        self.assertEqual(
            self.client.get(self.lista_url, {"ativo": "talvez"}).status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.get(self.lista_url, {"plano": "semanal"}).status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    # ---------- Rota auxiliar ----------
    def test_resumo(self):
        resp = self.client.get(self.resumo_url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(
            resp.data,
            {
                "total_alunos": 2,
                "alunos_ativos": 1,
                "alunos_inativos": 1,
                "alunos_por_plano": {"mensal": 1, "trimestral": 0, "anual": 1},
                "receita_mensal_ativos": "120.00",
            },
        )

    def test_resumo_url(self):
        self.assertEqual(self.resumo_url, "/api/alunos/resumo/")

    # ---------- Ação obrigatória do Grupo 04: cancelar_matricula ----------
    def test_cancelar_matricula_url(self):
        self.assertEqual(
            reverse("aluno-cancelar-matricula", args=[7]),
            "/api/alunos/7/cancelar_matricula/",
        )

    def test_cancelar_matricula_aluno_ativo(self):
        resp = self.client.post(f"/api/alunos/{self.aluno.pk}/cancelar_matricula/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertFalse(resp.data["ativo"])
        self.aluno.refresh_from_db()
        self.assertFalse(self.aluno.ativo)
        self.assertEqual(self.aluno.nome, "Ana Souza")  # demais campos preservados

    def test_cancelar_matricula_aluno_ja_inativo_409(self):
        resp = self.client.post(f"/api/alunos/{self.inativo.pk}/cancelar_matricula/")
        self.assertEqual(resp.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(
            resp.data["detail"],
            "A matrícula deste aluno já está cancelada (aluno inativo).",
        )
        self.inativo.refresh_from_db()
        self.assertFalse(self.inativo.ativo)

    def test_cancelar_matricula_duas_vezes(self):
        url = f"/api/alunos/{self.aluno.pk}/cancelar_matricula/"
        self.assertEqual(self.client.post(url).status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.post(url).status_code, status.HTTP_409_CONFLICT)

    def test_cancelar_matricula_id_inexistente_404(self):
        resp = self.client.post("/api/alunos/99999/cancelar_matricula/")
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(resp.data["detail"], "Aluno não encontrado.")

    def test_cancelar_matricula_somente_post(self):
        url = f"/api/alunos/{self.aluno.pk}/cancelar_matricula/"
        for metodo in ("get", "put", "patch", "delete"):
            resp = getattr(self.client, metodo)(url, format="json")
            self.assertEqual(resp.status_code, status.HTTP_405_METHOD_NOT_ALLOWED, metodo)
        self.aluno.refresh_from_db()
        self.assertTrue(self.aluno.ativo)

    def test_aluno_cancelado_pode_ser_reativado(self):
        self.client.post(f"/api/alunos/{self.aluno.pk}/cancelar_matricula/")
        resp = self.client.post(reverse("aluno-ativar", args=[self.aluno.pk]))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data["ativo"])

    def test_data_matricula_presente_e_somente_leitura(self):
        resp = self.client.get(self.detalhe_url(self.aluno.pk))
        self.assertIn("data_matricula", resp.data)
        self.assertIsNotNone(resp.data["data_matricula"])
        original = resp.data["data_matricula"]
        self.client.patch(
            self.detalhe_url(self.aluno.pk),
            {"data_matricula": "2000-01-01T00:00:00Z"},
            format="json",
        )
        self.assertEqual(
            self.client.get(self.detalhe_url(self.aluno.pk)).data["data_matricula"],
            original,
        )

    # ---------- Ação extra / regra de negócio ----------
    def test_desativar_aluno_ativo(self):
        resp = self.client.post(reverse("aluno-desativar", args=[self.aluno.pk]))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertFalse(resp.data["ativo"])
        self.aluno.refresh_from_db()
        self.assertFalse(self.aluno.ativo)

    def test_desativar_aluno_ja_inativo_409(self):
        resp = self.client.post(reverse("aluno-desativar", args=[self.inativo.pk]))
        self.assertEqual(resp.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(
            resp.data["detail"],
            "Este aluno já está inativo e não pode ser desativado novamente.",
        )

    def test_ativar_aluno_inativo(self):
        resp = self.client.post(reverse("aluno-ativar", args=[self.inativo.pk]))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data["ativo"])

    def test_ativar_aluno_ja_ativo_409(self):
        resp = self.client.post(reverse("aluno-ativar", args=[self.aluno.pk]))
        self.assertEqual(resp.status_code, status.HTTP_409_CONFLICT)

    # =====================================================================
    # Testes adicionados na auditoria final
    # =====================================================================
    def criar_alunos(self, quantidade, prefixo="Aluno Extra", **campos):
        """Cria alunos fictícios direto no banco (CPFs fictícios, fora da API)."""
        base = Aluno.objects.count() * 1000
        dados = {
            "data_nascimento": date(2000, 1, 1),
            "valor_mensalidade": Decimal("100.00"),
        }
        dados.update(campos)
        for i in range(quantidade):
            Aluno.objects.create(
                nome=f"{prefixo} {i:02d}", cpf=f"{base + i:011d}", **dados
            )

    # ---------- Formato da resposta ----------
    def test_resposta_tem_somente_os_campos_explicitos(self):
        resp = self.client.get(self.detalhe_url(self.aluno.pk))
        self.assertEqual(
            set(resp.data),
            {
                "id", "nome", "cpf", "data_nascimento", "plano", "plano_display",
                "valor_mensalidade", "ativo", "data_matricula",
            },
        )
        self.assertEqual(resp.data["valor_mensalidade"], "120.00")

    # ---------- Mensalidade: zero, negativos e limites ----------
    def test_mensalidade_limite_minimo_aceito(self):
        resp = self.client.post(
            self.lista_url, self.payload(valor_mensalidade="0.01"), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp.data["valor_mensalidade"], "0.01")

    def test_mensalidade_limite_maximo_aceito(self):
        resp = self.client.post(
            self.lista_url, self.payload(valor_mensalidade="999999.99"), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp.data["valor_mensalidade"], "999999.99")

    def test_mensalidade_acima_do_limite(self):
        resp = self.client.post(
            self.lista_url, self.payload(valor_mensalidade="1000000.00"), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            str(resp.data["valor_mensalidade"][0]),
            "O valor da mensalidade deve ter no máximo 8 dígitos.",
        )

    def test_mensalidade_com_tres_casas_decimais(self):
        resp = self.client.post(
            self.lista_url, self.payload(valor_mensalidade="99.999"), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            str(resp.data["valor_mensalidade"][0]),
            "O valor da mensalidade deve ter no máximo 2 casas decimais.",
        )

    def test_mensalidade_negativa_minima(self):
        resp = self.client.post(
            self.lista_url, self.payload(valor_mensalidade="-0.01"), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            str(resp.data["valor_mensalidade"][0]),
            "O valor da mensalidade deve ser maior que zero.",
        )

    # ---------- valor_mensalidade opcional ----------
    def test_cadastro_somente_com_campos_do_enunciado(self):
        # Campos exigidos pelo enunciado do Grupo 04 (sem valor_mensalidade).
        dados = {
            "nome": "Carla Mendes",
            "cpf": CPF_VALIDO_3,
            "data_nascimento": "2000-03-15",
            "plano": "anual",
            "ativo": True,
        }
        resp = self.client.post(self.lista_url, dados, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED, resp.data)
        self.assertIsNone(resp.data["valor_mensalidade"])
        self.assertIsNotNone(resp.data["data_matricula"])
        aluno = Aluno.objects.get(cpf=CPF_VALIDO_3)
        self.assertIsNone(aluno.valor_mensalidade)
        self.assertEqual(aluno.plano, "anual")

    def test_cadastro_minimo_usa_padroes_de_plano_e_ativo(self):
        resp = self.client.post(
            self.lista_url,
            {"nome": "Carla Mendes", "cpf": CPF_VALIDO_3, "data_nascimento": "2000-03-15"},
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED, resp.data)
        self.assertEqual(resp.data["plano"], "mensal")
        self.assertTrue(resp.data["ativo"])
        self.assertIsNone(resp.data["valor_mensalidade"])

    def test_cadastro_com_valor_mensalidade_nulo(self):
        resp = self.client.post(
            self.lista_url, self.payload(valor_mensalidade=None), format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED, resp.data)
        self.assertIsNone(resp.data["valor_mensalidade"])

    def test_mensalidade_opcional_continua_validada_quando_informada(self):
        for valor in ("0", "-1", "abc", "10.999", "1000000.00"):
            resp = self.client.post(
                self.lista_url, self.payload(valor_mensalidade=valor), format="json"
            )
            self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST, valor)
            self.assertIn("valor_mensalidade", resp.data, valor)
        self.assertFalse(Aluno.objects.filter(cpf=CPF_VALIDO_3).exists())

    def test_patch_pode_remover_e_informar_mensalidade(self):
        url = self.detalhe_url(self.aluno.pk)
        resp = self.client.patch(url, {"valor_mensalidade": None}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.aluno.refresh_from_db()
        self.assertIsNone(self.aluno.valor_mensalidade)
        resp = self.client.patch(url, {"valor_mensalidade": "79.90"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.aluno.refresh_from_db()
        self.assertEqual(self.aluno.valor_mensalidade, Decimal("79.90"))

    def test_resumo_ignora_mensalidade_nao_informada(self):
        self.client.post(
            self.lista_url, self.payload(valor_mensalidade=None), format="json"
        )
        resp = self.client.get(self.resumo_url)
        self.assertEqual(resp.data["total_alunos"], 3)
        self.assertEqual(resp.data["alunos_ativos"], 2)
        self.assertEqual(resp.data["receita_mensal_ativos"], "120.00")

    def test_ordenacao_por_mensalidade_com_valor_nulo(self):
        self.client.post(
            self.lista_url, self.payload(valor_mensalidade=None), format="json"
        )
        resp = self.client.get(self.lista_url, {"ordering": "-valor_mensalidade"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["count"], 3)

    def test_mensalidade_negativa_no_patch_nao_altera_o_banco(self):
        resp = self.client.patch(
            self.detalhe_url(self.aluno.pk), {"valor_mensalidade": "-5"}, format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.aluno.refresh_from_db()
        self.assertEqual(self.aluno.valor_mensalidade, Decimal("120.00"))

    # ---------- PUT x PATCH e validações na atualização ----------
    def test_put_tambem_aplica_validacoes(self):
        futura = (date.today() + timedelta(days=30)).isoformat()
        dados = self.payload(cpf=CPF_VALIDO_1, data_nascimento=futura)
        resp = self.client.put(self.detalhe_url(self.aluno.pk), dados, format="json")
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("data_nascimento", resp.data)

    def test_patch_altera_somente_o_campo_enviado(self):
        resp = self.client.patch(
            self.detalhe_url(self.aluno.pk), {"nome": "Ana Souza Costa"}, format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.aluno.refresh_from_db()
        self.assertEqual(self.aluno.nome, "Ana Souza Costa")
        self.assertEqual(self.aluno.plano, "mensal")
        self.assertEqual(self.aluno.valor_mensalidade, Decimal("120.00"))

    # ---------- DELETE ----------
    def test_excluir_duas_vezes_retorna_404(self):
        url = self.detalhe_url(self.aluno.pk)
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_404_NOT_FOUND)

    # ---------- Paginação, busca, ordenação e filtros combinados ----------
    def test_paginacao_pagina_invalida(self):
        for pagina in ("abc", "0", "99"):
            resp = self.client.get(self.lista_url, {"page": pagina})
            self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND, pagina)

    def test_paginacao_links_next_previous(self):
        self.criar_alunos(10)
        pagina2 = self.client.get(self.lista_url, {"page": 2})
        self.assertIsNone(pagina2.data["next"])
        # O DRF omite "?page=1" no link da primeira página.
        self.assertTrue(pagina2.data["previous"].endswith("/api/alunos/"))
        self.assertEqual(pagina2.data["count"], 12)

    def test_busca_sem_resultado(self):
        resp = self.client.get(self.lista_url, {"search": "zzzz"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["count"], 0)

    def test_ordenacao_por_campo_nao_permitido_e_ignorada(self):
        resp = self.client.get(self.lista_url, {"ordering": "-cpf"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(self.nomes(resp), ["Ana Souza", "Bruno Lima"])  # padrão: nome

    def test_ordenacao_por_data_de_nascimento(self):
        resp = self.client.get(self.lista_url, {"ordering": "data_nascimento"})
        self.assertEqual(self.nomes(resp), ["Bruno Lima", "Ana Souza"])

    def test_filtros_combinados_com_busca_ordenacao_e_paginacao(self):
        self.criar_alunos(12, prefixo="Mensal Ativo", plano="mensal", ativo=True)
        self.criar_alunos(3, prefixo="Mensal Inativo", plano="mensal", ativo=False)
        self.criar_alunos(2, prefixo="Anual Ativo", plano="anual", ativo=True)
        Aluno.objects.filter(nome="Mensal Ativo 11").update(
            valor_mensalidade=Decimal("300.00")
        )

        params = {
            "ativo": "true",
            "plano": "mensal",
            "search": "Mensal",
            "ordering": "-valor_mensalidade",
        }
        pagina1 = self.client.get(self.lista_url, params)
        self.assertEqual(pagina1.status_code, status.HTTP_200_OK)
        self.assertEqual(pagina1.data["count"], 12)
        self.assertEqual(len(pagina1.data["results"]), 10)
        self.assertEqual(pagina1.data["results"][0]["nome"], "Mensal Ativo 11")
        for aluno in pagina1.data["results"]:
            self.assertTrue(aluno["ativo"])
            self.assertEqual(aluno["plano"], "mensal")

        pagina2 = self.client.get(self.lista_url, {**params, "page": 2})
        self.assertEqual(len(pagina2.data["results"]), 2)

    def test_filtro_ativo_aceita_variacoes(self):
        for valor in ("True", "1", "sim"):
            resp = self.client.get(self.lista_url, {"ativo": valor})
            self.assertEqual(self.nomes(resp), ["Ana Souza"], valor)
        for valor in ("FALSE", "0", "nao"):
            resp = self.client.get(self.lista_url, {"ativo": valor})
            self.assertEqual(self.nomes(resp), ["Bruno Lima"], valor)

    def test_filtro_invalido_tem_mensagem_em_portugues(self):
        resp = self.client.get(self.lista_url, {"ativo": "talvez"})
        self.assertEqual(
            str(resp.data["ativo"]),
            "Valor inválido para o filtro 'ativo'. Use true ou false.",
        )
        resp = self.client.get(self.lista_url, {"plano": "semanal"})
        self.assertEqual(
            str(resp.data["plano"]), "Plano inválido. Opções: mensal, trimestral ou anual."
        )

    # ---------- Resumo e receita mensal ----------
    def test_receita_mensal_soma_somente_ativos(self):
        Aluno.objects.create(
            nome="Carla Dias", cpf=CPF_VALIDO_3, data_nascimento=date(1999, 9, 9),
            plano="trimestral", valor_mensalidade=Decimal("50.25"), ativo=True,
        )
        resp = self.client.get(self.resumo_url)
        # Ana (120.00) + Carla (50.25); Bruno (90.00) está inativo e fica de fora.
        self.assertEqual(resp.data["receita_mensal_ativos"], "170.25")
        self.assertEqual(resp.data["alunos_ativos"], 2)
        self.assertEqual(
            resp.data["alunos_por_plano"], {"mensal": 1, "trimestral": 1, "anual": 1}
        )

    def test_receita_mensal_acompanha_desativar_e_ativar(self):
        self.client.post(reverse("aluno-desativar", args=[self.aluno.pk]))
        self.assertEqual(
            self.client.get(self.resumo_url).data["receita_mensal_ativos"], "0.00"
        )
        self.client.post(reverse("aluno-ativar", args=[self.inativo.pk]))
        self.assertEqual(
            self.client.get(self.resumo_url).data["receita_mensal_ativos"], "90.00"
        )

    def test_resumo_sem_alunos(self):
        Aluno.objects.all().delete()
        resp = self.client.get(self.resumo_url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(
            resp.data,
            {
                "total_alunos": 0,
                "alunos_ativos": 0,
                "alunos_inativos": 0,
                "alunos_por_plano": {"mensal": 0, "trimestral": 0, "anual": 0},
                "receita_mensal_ativos": "0.00",
            },
        )

    # ---------- Regras de negócio ----------
    def test_desativar_preserva_os_demais_campos(self):
        resp = self.client.post(reverse("aluno-desativar", args=[self.aluno.pk]))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.aluno.refresh_from_db()
        self.assertFalse(self.aluno.ativo)
        self.assertEqual(self.aluno.nome, "Ana Souza")
        self.assertEqual(self.aluno.plano, "mensal")
        self.assertEqual(self.aluno.valor_mensalidade, Decimal("120.00"))

    def test_ciclo_completo_desativar_e_ativar(self):
        desativar = reverse("aluno-desativar", args=[self.aluno.pk])
        ativar = reverse("aluno-ativar", args=[self.aluno.pk])
        self.assertEqual(self.client.post(desativar).status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.post(desativar).status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(self.client.post(ativar).status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.post(ativar).status_code, status.HTTP_409_CONFLICT)
        self.aluno.refresh_from_db()
        self.assertTrue(self.aluno.ativo)

    def test_conflito_409_nao_altera_o_aluno(self):
        resp = self.client.post(reverse("aluno-desativar", args=[self.inativo.pk]))
        self.assertEqual(resp.status_code, status.HTTP_409_CONFLICT)
        self.inativo.refresh_from_db()
        self.assertFalse(self.inativo.ativo)

    def test_mensagem_409_ao_ativar_aluno_ja_ativo(self):
        resp = self.client.post(reverse("aluno-ativar", args=[self.aluno.pk]))
        self.assertEqual(resp.data["detail"], "Este aluno já está ativo.")

    def test_acoes_extras_com_id_inexistente_404(self):
        for nome_rota in ("aluno-cancelar-matricula", "aluno-desativar", "aluno-ativar"):
            resp = self.client.post(reverse(nome_rota, args=[99999]))
            self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND, nome_rota)
            self.assertEqual(resp.data["detail"], "Aluno não encontrado.")

    # ---------- 405 em todas as rotas ----------
    def test_405_em_cada_rota(self):
        detalhe = self.detalhe_url(self.aluno.pk)
        desativar = reverse("aluno-desativar", args=[self.aluno.pk])
        ativar = reverse("aluno-ativar", args=[self.aluno.pk])
        casos = [
            ("put", self.lista_url),
            ("patch", self.lista_url),
            ("delete", self.lista_url),
            ("post", detalhe),
            ("post", self.resumo_url),
            ("put", self.resumo_url),
            ("patch", self.resumo_url),
            ("delete", self.resumo_url),
            ("get", desativar),
            ("put", desativar),
            ("delete", desativar),
            ("get", ativar),
            ("patch", ativar),
        ]
        for metodo, url in casos:
            resp = getattr(self.client, metodo)(url, format="json")
            self.assertEqual(
                resp.status_code, status.HTTP_405_METHOD_NOT_ALLOWED, f"{metodo} {url}"
            )
            self.assertIn("não é permitido", resp.data["detail"])


class InterfaceNavegavelTests(APITestCase):
    """A API navegável do DRF (HTML) deve funcionar, com formulários."""

    def setUp(self):
        self.aluno = Aluno.objects.create(
            nome="Ana Souza", cpf=CPF_VALIDO_1, data_nascimento=date(1995, 5, 10),
            valor_mensalidade=Decimal("120.00"),
        )

    def html(self, url):
        resp = self.client.get(url, HTTP_ACCEPT="text/html")
        self.assertEqual(resp.status_code, status.HTTP_200_OK, url)
        self.assertIn("text/html", resp["Content-Type"])
        return resp.content.decode()

    def test_raiz_da_api(self):
        self.assertIn("/api/alunos/", self.html("/api/"))

    def test_listagem_tem_formulario_de_cadastro(self):
        conteudo = self.html(reverse("aluno-list"))
        self.assertIn("<form", conteudo)
        for campo in ("nome", "cpf", "data_nascimento", "plano", "valor_mensalidade"):
            self.assertIn(f'name="{campo}"', conteudo, campo)

    def test_detalhe_tem_formularios_de_edicao_e_exclusao(self):
        conteudo = self.html(reverse("aluno-detail", args=[self.aluno.pk]))
        self.assertIn('value="Ana Souza"', conteudo)  # formulário de edição preenchido
        self.assertIn('data-method="DELETE"', conteudo)  # botão de exclusão
        self.assertIn('data-method="PATCH"', conteudo)

    def test_cadastro_pelo_formulario_html(self):
        resp = self.client.post(
            reverse("aluno-list"),
            {
                "nome": "Carla Mendes",
                "cpf": CPF_VALIDO_3,
                "data_nascimento": "2000-03-15",
                "plano": "anual",
                "valor_mensalidade": "89.90",
                "ativo": "true",
            },
            HTTP_ACCEPT="text/html",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Aluno.objects.filter(cpf=CPF_VALIDO_3).exists())

    def test_cadastro_pelo_formulario_html_sem_mensalidade(self):
        # No formulário HTML o campo vazio chega como "" e deve virar null.
        resp = self.client.post(
            reverse("aluno-list"),
            {
                "nome": "Carla Mendes",
                "cpf": CPF_VALIDO_3,
                "data_nascimento": "2000-03-15",
                "plano": "mensal",
                "valor_mensalidade": "",
                "ativo": "true",
            },
            HTTP_ACCEPT="text/html",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertIsNone(Aluno.objects.get(cpf=CPF_VALIDO_3).valor_mensalidade)

    def test_resumo_e_acao_em_html(self):
        self.html(reverse("aluno-resumo"))
        resp = self.client.post(
            reverse("aluno-desativar", args=[self.aluno.pk]), HTTP_ACCEPT="text/html"
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_cancelar_matricula_em_html(self):
        resp = self.client.post(
            reverse("aluno-cancelar-matricula", args=[self.aluno.pk]), HTTP_ACCEPT="text/html"
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn("text/html", resp["Content-Type"])


class AdminTests(APITestCase):
    def setUp(self):
        self.usuario = get_user_model().objects.create_superuser(
            username="admin_teste", email="admin@example.com", password="senha-de-teste-123"
        )
        self.client.force_login(self.usuario)
        Aluno.objects.create(
            nome="Ana Souza", cpf=CPF_VALIDO_1, data_nascimento=date(1995, 5, 10),
            valor_mensalidade=Decimal("120.00"),
        )

    def test_modelo_registrado_com_configuracoes(self):
        self.assertIsInstance(admin.site._registry[Aluno], AlunoAdmin)
        self.assertIn("valor_mensalidade", AlunoAdmin.list_display)
        self.assertEqual(AlunoAdmin.list_filter, ("plano", "ativo"))
        self.assertEqual(AlunoAdmin.search_fields, ("nome", "cpf"))

    def test_paginas_do_admin(self):
        lista = reverse("admin:alunos_aluno_changelist")
        self.assertEqual(self.client.get(lista).status_code, 200)
        self.assertContains(self.client.get(lista, {"q": "Ana"}), "Ana Souza")
        self.assertEqual(self.client.get(lista, {"ativo__exact": "1"}).status_code, 200)
        self.assertEqual(self.client.get(lista, {"plano__exact": "mensal"}).status_code, 200)
        self.assertEqual(
            self.client.get(reverse("admin:alunos_aluno_add")).status_code, 200
        )

    def test_admin_exige_login(self):
        self.client.logout()
        resp = self.client.get(reverse("admin:alunos_aluno_changelist"))
        self.assertEqual(resp.status_code, 302)


class ConfiguracaoTests(APITestCase):
    def test_configuracoes_obrigatorias(self):
        self.assertEqual(settings.LANGUAGE_CODE, "pt-br")
        self.assertEqual(settings.TIME_ZONE, "America/Sao_Paulo")
        self.assertIn("rest_framework", settings.INSTALLED_APPS)
        self.assertIn("alunos", settings.INSTALLED_APPS)
        self.assertEqual(settings.REST_FRAMEWORK["PAGE_SIZE"], 10)

    def test_rotas_com_prefixo_api(self):
        self.assertEqual(reverse("aluno-list"), "/api/alunos/")
        self.assertEqual(reverse("aluno-detail", args=[1]), "/api/alunos/1/")
        self.assertEqual(
            reverse("aluno-cancelar-matricula", args=[1]), "/api/alunos/1/cancelar_matricula/"
        )
        self.assertEqual(reverse("aluno-desativar", args=[1]), "/api/alunos/1/desativar/")
        self.assertEqual(reverse("aluno-ativar", args=[1]), "/api/alunos/1/ativar/")

    def test_raiz_redireciona_para_api_navegavel(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp["Location"], "/api/")
        self.assertEqual(self.client.get("/", follow=True).status_code, 200)

    def test_model_tem_str_e_ordering(self):
        aluno = Aluno(nome="Ana", plano="anual")
        self.assertEqual(str(aluno), "Ana (Anual)")
        self.assertEqual(Aluno._meta.ordering, ["nome"])
