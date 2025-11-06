from rest_framework import serializers
from .models import Treinamento, Turma, Aluno, Matricula, Recurso

class TreinamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Treinamento
        fields = '__all__'

class TurmaSerializer(serializers.ModelSerializer):
    treinamento_nome = serializers.CharField(source='treinamento.nome', read_only=True)

    class Meta: 
        model = Turma
        fields = '__all__'

class AlunoSerializer(serializers.ModelSerializer):
    email = serializers.CharField(source='usuario.email', read_only=True)
    
    class Meta:
        model = Aluno
        fields = ['id', 'usuario', 'nome', 'email', 'telefone', 'data_criacao', 'data_atualizacao']

class MatriculaSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    turma_nome = serializers.CharField(source='turma.nome', read_only=True)

    class Meta:
        model = Matricula
        fields = '__all__'

class RecursoSerializer(serializers.ModelSerializer):
    turma_nome = serializers.CharField(source='turma.nome', read_only=True)

    class Meta:
        model = Recurso
        fields = '__all__'