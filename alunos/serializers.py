import re

from django.utils import timezone
from rest_framework import serializers

from .models import Aluno, Instrutor, Plano, Treino

FORMATO_CPF = re.compile(r"\d{11}|\d{3}\.\d{3}\.\d{3}-\d{2}")
IDADE_MINIMA = 14


def calcular_idade(nascimento, hoje):
    """Idade em anos completos na data 'hoje'."""
    fez_aniversario = (hoje.month, hoje.day) >= (nascimento.month, nascimento.day)
    return hoje.year - nascimento.year - (0 if fez_aniversario else 1)


def cpf_valido(cpf: str) -> bool:
    """Valida um CPF (apenas dígitos) conferindo os dois dígitos verificadores."""
    if len(cpf) != 11 or not cpf.isdigit():
        return False
    # CPFs com todos os dígitos iguais (ex.: 111.111.111-11) são inválidos.
    if cpf == cpf[0] * 11:
        return False
    for posicao in (9, 10):
        soma = sum(int(cpf[i]) * (posicao + 1 - i) for i in range(posicao))
        digito = (soma * 10) % 11
        if digito == 10:
            digito = 0
        if digito != int(cpf[posicao]):
            return False
    return True


def mensagens_fk(entidade: str, artigo: str = "o") -> dict:
    """Mensagens de erro (HTTP 400) para chaves estrangeiras inválidas ou inexistentes."""
    return {
        "required": f"{artigo.upper()} {entidade} é obrigatóri{artigo}.",
        "null": f"{artigo.upper()} {entidade} é obrigatóri{artigo}.",
        "does_not_exist": f"{entidade.capitalize()} com id {{pk_value}} não encontrad{artigo}.",
        "incorrect_type": f"Id de {entidade} inválido. Informe um número inteiro.",
    }


def checar_unico(model, campo, valor, instance, mensagem):
    """Verifica unicidade (ignorando maiúsculas/minúsculas) com mensagem própria."""
    duplicados = model.objects.filter(**{f"{campo}__iexact": valor})
    if instance is not None:
        duplicados = duplicados.exclude(pk=instance.pk)
    if duplicados.exists():
        raise serializers.ValidationError(mensagem)


# ---------------------------------------------------------------------------
# Plano
# ---------------------------------------------------------------------------
class PlanoSerializer(serializers.ModelSerializer):
    total_alunos = serializers.SerializerMethodField()

    class Meta:
        model = Plano
        fields = ["id", "nome", "duracao_meses", "valor_mensal", "ativo", "total_alunos"]
        read_only_fields = ["id"]
        extra_kwargs = {
            # A unicidade do nome é verificada em validate_nome, com mensagem própria.
            "nome": {
                "validators": [],
                "error_messages": {
                    "required": "O nome do plano é obrigatório.",
                    "blank": "O nome do plano não pode ficar em branco.",
                },
            },
            "duracao_meses": {
                "error_messages": {
                    "required": "A duração em meses é obrigatória.",
                    "invalid": "Informe um número inteiro para a duração em meses.",
                }
            },
            "valor_mensal": {
                "error_messages": {
                    "required": "O valor mensal é obrigatório.",
                    "invalid": "Informe um número válido para o valor mensal.",
                }
            },
        }

    def get_total_alunos(self, obj):
        return Aluno.objects.filter(plano=obj).count()

    def validate_nome(self, value):
        nome = value.strip()
        if len(nome) < 3:
            raise serializers.ValidationError("O nome do plano deve ter pelo menos 3 caracteres.")
        checar_unico(Plano, "nome", nome, self.instance, "Já existe um plano com este nome.")
        return nome

    def validate_duracao_meses(self, value):
        if value is not None and value < 1:
            raise serializers.ValidationError("A duração deve ser de pelo menos 1 mês.")
        return value

    def validate_valor_mensal(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError("O valor mensal deve ser maior que zero.")
        return value


# ---------------------------------------------------------------------------
# Instrutor
# ---------------------------------------------------------------------------
class InstrutorSerializer(serializers.ModelSerializer):
    total_treinos = serializers.SerializerMethodField()

    class Meta:
        model = Instrutor
        fields = ["id", "nome", "cref", "especialidade", "ativo", "total_treinos"]
        read_only_fields = ["id"]
        extra_kwargs = {
            # A unicidade do CREF é verificada em validate_cref, com mensagem própria.
            "cref": {
                "validators": [],
                "error_messages": {
                    "required": "O CREF é obrigatório.",
                    "blank": "O CREF não pode ficar em branco.",
                },
            },
            "nome": {
                "error_messages": {
                    "required": "O nome do instrutor é obrigatório.",
                    "blank": "O nome do instrutor não pode ficar em branco.",
                }
            },
        }

    def get_total_treinos(self, obj):
        return Treino.objects.filter(instrutor=obj).count()

    def validate_nome(self, value):
        nome = value.strip()
        if len(nome) < 3:
            raise serializers.ValidationError("O nome deve ter pelo menos 3 caracteres.")
        return nome

    def validate_cref(self, value):
        cref = value.strip().upper()
        checar_unico(Instrutor, "cref", cref, self.instance, "Já existe um instrutor com este CREF.")
        return cref


# ---------------------------------------------------------------------------
# Treino
# ---------------------------------------------------------------------------
class TreinoSerializer(serializers.ModelSerializer):
    aluno = serializers.PrimaryKeyRelatedField(
        queryset=Aluno.objects.all(), error_messages=mensagens_fk("aluno")
    )
    instrutor = serializers.PrimaryKeyRelatedField(
        queryset=Instrutor.objects.all(), error_messages=mensagens_fk("instrutor")
    )
    aluno_nome = serializers.CharField(source="aluno.nome", read_only=True)
    instrutor_nome = serializers.CharField(source="instrutor.nome", read_only=True)

    class Meta:
        model = Treino
        fields = [
            "id",
            "aluno",
            "aluno_nome",
            "instrutor",
            "instrutor_nome",
            "nome",
            "objetivo",
            "dias_semana",
            "criado_em",
        ]
        read_only_fields = ["id", "criado_em"]
        extra_kwargs = {
            "nome": {
                "error_messages": {
                    "required": "O nome do treino é obrigatório.",
                    "blank": "O nome do treino não pode ficar em branco.",
                }
            },
        }

    def validate_nome(self, value):
        nome = value.strip()
        if len(nome) < 3:
            raise serializers.ValidationError("O nome do treino deve ter pelo menos 3 caracteres.")
        return nome

    def validate_dias_semana(self, value):
        # Texto livre, ex.: "segunda, quarta e sexta".
        dias = value.strip()
        if not dias:
            raise serializers.ValidationError("Informe os dias da semana do treino.")
        return dias

    def validate_instrutor(self, value):
        mudou = self.instance is None or self.instance.instrutor_id != value.pk
        if mudou and not value.ativo:
            raise serializers.ValidationError(
                "Este instrutor está inativo e não pode receber novos treinos."
            )
        return value


# ---------------------------------------------------------------------------
# Aluno
# ---------------------------------------------------------------------------
class AlunoSerializer(serializers.ModelSerializer):
    plano = serializers.PrimaryKeyRelatedField(
        queryset=Plano.objects.all(), error_messages=mensagens_fk("plano")
    )
    plano_nome = serializers.CharField(source="plano.nome", read_only=True)

    class Meta:
        model = Aluno
        fields = [
            "id",
            "nome",
            "cpf",
            "data_nascimento",
            "plano",
            "plano_nome",
            "valor_mensalidade",
            "ativo",
            "data_matricula",
        ]
        read_only_fields = ["id", "data_matricula"]
        extra_kwargs = {
            # A unicidade do CPF é verificada em validate_cpf, com mensagem própria.
            "cpf": {
                "validators": [],
                "max_length": 14,  # aceita CPF formatado (000.000.000-00)
                "error_messages": {
                    "required": "O CPF é obrigatório.",
                    "blank": "O CPF não pode ficar em branco.",
                    "max_length": "O CPF deve ter no máximo 14 caracteres.",
                },
            },
            "nome": {
                "error_messages": {
                    "required": "O nome é obrigatório.",
                    "blank": "O nome não pode ficar em branco.",
                    "max_length": "O nome deve ter no máximo 100 caracteres.",
                }
            },
            "data_nascimento": {
                "error_messages": {
                    "required": "A data de nascimento é obrigatória.",
                    "invalid": "Data de nascimento inválida. Use o formato AAAA-MM-DD.",
                }
            },
            "valor_mensalidade": {
                # Opcional: pode ser omitido ou enviado como null; se informado, é validado.
                "required": False,
                "allow_null": True,
                "error_messages": {
                    "invalid": "Informe um número válido para o valor da mensalidade.",
                    "max_digits": "O valor da mensalidade deve ter no máximo 8 dígitos.",
                    "max_decimal_places": "O valor da mensalidade deve ter no máximo 2 casas decimais.",
                    "max_whole_digits": "O valor da mensalidade deve ter no máximo 6 dígitos antes da vírgula.",
                }
            },
        }

    def validate_nome(self, value):
        nome = value.strip()
        if len(nome) < 3:
            raise serializers.ValidationError("O nome deve ter pelo menos 3 caracteres.")
        return nome

    def validate_cpf(self, value):
        # Aceita apenas "00000000000" ou "000.000.000-00" (sem letras ou outros símbolos).
        if not FORMATO_CPF.fullmatch(value.strip()):
            raise serializers.ValidationError(
                "CPF em formato inválido. Use 11 dígitos ou o formato 000.000.000-00."
            )
        cpf = re.sub(r"\D", "", value)
        if not cpf_valido(cpf):
            raise serializers.ValidationError("CPF inválido. Verifique os dígitos informados.")

        duplicados = Aluno.objects.filter(cpf=cpf)
        if self.instance is not None:
            duplicados = duplicados.exclude(pk=self.instance.pk)
        if duplicados.exists():
            raise serializers.ValidationError("Já existe um aluno cadastrado com este CPF.")
        return cpf

    def validate_plano(self, value):
        mudou = self.instance is None or self.instance.plano_id != value.pk
        if mudou and not value.ativo:
            raise serializers.ValidationError(
                "Este plano está inativo e não aceita novos alunos."
            )
        return value

    def validate_valor_mensalidade(self, value):
        if value is None:
            return value
        if value <= 0:
            raise serializers.ValidationError(
                "O valor da mensalidade deve ser maior que zero."
            )
        return value

    def validate_data_nascimento(self, value):
        hoje = timezone.localdate()
        if value > hoje:
            raise serializers.ValidationError("A data de nascimento não pode estar no futuro.")
        if calcular_idade(value, hoje) < IDADE_MINIMA:
            raise serializers.ValidationError(
                f"O aluno deve ter pelo menos {IDADE_MINIMA} anos."
            )
        return value
