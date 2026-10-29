import mimetypes
import os

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth.models import User
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings
from django.utils import timezone
from django.http import FileResponse, Http404
from django.conf import settings
from ..models import Treinamento, Turma, Aluno, Matricula, Recurso
from ..serializers import (TreinamentoSerializer, TurmaSerializer, AlunoSerializer, MatriculaSerializer, RecursoSerializer)

class TreinamentoViewSet(viewsets.ModelViewSet):
    queryset = Treinamento.objects.all()
    serializer_class = TreinamentoSerializer
    permission_classes = [IsAuthenticated]

class TurmaViewSet(viewsets.ModelViewSet):
    queryset = Turma.objects.all()
    serializer_class = TurmaSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=True, methods=['get'])
    def recursos(self, request, pk=None):
        turma = self.get_object()
        recursos = Recurso.objects.filter(turma=turma)
        serializer = RecursoSerializer(recursos, many=True)
        return Response(serializer.data)
    
class AlunoViewSet(viewsets.ModelViewSet):
    queryset = Aluno.objects.all()
    serializer_class = AlunoSerializer
    permission_classes = [IsAuthenticated]
    
class MatriculaViewSet(viewsets.ModelViewSet):
    queryset = Matricula.objects.all()
    serializer_class = MatriculaSerializer
    permission_classes = [IsAuthenticated]
    
MENSAGEM_UPLOAD_DEMO = 'Upload de arquivos desativado na demonstração'

def upload_bloqueado_na_demo():
    return Response(
        {'erro': MENSAGEM_UPLOAD_DEMO},
        status=status.HTTP_403_FORBIDDEN
    )

class RecursoViewSet(viewsets.ModelViewSet):
    queryset = Recurso.objects.all()
    serializer_class = RecursoSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        if settings.DEMO_MODE:
            return upload_bloqueado_na_demo()
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        if settings.DEMO_MODE and 'arquivo' in request.FILES:
            return upload_bloqueado_na_demo()
        return super().update(request, *args, **kwargs)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def treinamentos_aluno(request):
    try:
        aluno = Aluno.objects.get(usuario=request.user)
        
        matriculas = Matricula.objects.filter(
            aluno=aluno,
            status='ativa'
        ).select_related('turma__treinamento')
        
        treinamentos_dict = {}
        for matricula in matriculas:
            treinamento = matricula.turma.treinamento
            if treinamento.id not in treinamentos_dict:
                treinamentos_dict[treinamento.id] = {
                    'id': treinamento.id,
                    'nome': treinamento.nome,
                    'descricao': treinamento.descricao,
                    'turmas': []
                }
            
            recursos = Recurso.objects.filter(turma=matricula.turma)
            recursos_data = []
            
            for recurso in recursos:
                agora = timezone.now()
                data_inicio = matricula.turma.data_inicio
                
                is_acessivel = False
                if agora < data_inicio:
                    is_acessivel = recurso.acesso_previo
                else:
                    is_acessivel = not recurso.rascunho
                
                recursos_data.append({
                    'id': recurso.id,
                    'nome': recurso.nome,
                    'descricao': recurso.descricao,
                    'tipo_recurso': recurso.tipo_recurso,
                    'arquivo': recurso.arquivo.url if recurso.arquivo else '',
                    'acesso_previo': recurso.acesso_previo,
                    'rascunho': recurso.rascunho,
                    'is_acessivel': is_acessivel
                })
            
            agora = timezone.now()
            data_inicio = matricula.turma.data_inicio
            data_fim = matricula.turma.data_conclusao
            
            if agora < data_inicio:
                status_turma = 'Aguardando'
            elif agora > data_fim:
                status_turma = 'Finalizada'
            else:
                status_turma = 'Em andamento'
            
            treinamentos_dict[treinamento.id]['turmas'].append({
                'id': matricula.turma.id,
                'nome': matricula.turma.nome,
                'data_inicio': matricula.turma.data_inicio,
                'data_conclusao': matricula.turma.data_conclusao,
                'link_acesso': matricula.turma.link_acesso,
                'status': status_turma,
                'recursos': recursos_data
            })
        
        return Response({
            'sucesso': True,
            'treinamentos': list(treinamentos_dict.values())
        })
        
    except Aluno.DoesNotExist:
        return Response(
            {'erro': 'Aluno não encontrado'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'erro': f'Erro ao buscar treinamentos: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_arquivo(request):
    if settings.DEMO_MODE:
        return upload_bloqueado_na_demo()

    try:
        if 'arquivo' not in request.FILES:
            return Response(
                {'erro': 'Nenhum arquivo foi enviado'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        arquivo = request.FILES['arquivo']
        turma_id = request.data.get('turma_id')
        tipo_recurso = request.data.get('tipo_recurso')
        nome = request.data.get('nome')
        descricao = request.data.get('descricao', '')
        acesso_previo = request.data.get('acesso_previo', False)
        rascunho = request.data.get('rascunho', False)
        
        if not all([turma_id, tipo_recurso, nome]):
            return Response(
                {'erro': 'turma_id, tipo_recurso e nome são obrigatórios'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            turma = Turma.objects.get(id=turma_id)
        except Turma.DoesNotExist:
            return Response(
                {'erro': 'Turma não encontrada'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        extensoes_validas = {
            'video': ['mp4', 'avi', 'mov', 'mkv'],
            'pdf': ['pdf'],
            'zip': ['zip', 'rar', '7z']
        }
        
        extensao = arquivo.name.split('.')[-1].lower()
        if extensao not in extensoes_validas.get(tipo_recurso, []):
            return Response(
                {'erro': f'Extensão {extensao} não é válida para tipo {tipo_recurso}'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        recurso = Recurso.objects.create(
            turma=turma,
            tipo_recurso=tipo_recurso,
            acesso_previo=acesso_previo,
            rascunho=rascunho,
            nome=nome,
            descricao=descricao,
            arquivo=arquivo
        )
        
        serializer = RecursoSerializer(recurso)
        
        return Response({
            'sucesso': True,
            'mensagem': 'Arquivo enviado com sucesso',
            'recurso': serializer.data
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response(
            {'erro': f'Erro ao fazer upload: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_recurso(request, recurso_id):
    try: 
        recurso = Recurso.objects.get(id=recurso_id)
        if not request.user.is_superuser:
            aluno = Aluno.objects.get(usuario=request.user)
            matricula = Matricula.objects.filter(
                aluno = aluno,
                turma = recurso.turma,
                status = 'ativa'
            ).exists()
        
            if not matricula:
                return Response(
                    {'erro': 'Você não tem permissão para acessar este recurso'},
                    status = status.HTTP_403_FORBIDDEN
                )
            
            agora = timezone.now()
            data_inicio = recurso.turma.data_inicio
        
            if agora < data_inicio:
                if not recurso.acesso_previo:
                    return Response(
                        {'erro': 'Recurso não disponível antes da data de início'},
                        status = status.HTTP_403_FORBIDDEN
                    )
            else:
                if recurso.rascunho:
                    return Response(
                        {'erro': 'Recurso em rascunho não disponível'},
                        status = status.HTTP_403_FORBIDDEN
                    )
                
        if not recurso.arquivo:
            return Response(
                {'erro': 'Arquivo não encontrado'},
                status = status.HTTP_404_NOT_FOUND
            )
            
        caminho_arquivo = os.path.join(settings.MEDIA_ROOT, str(recurso.arquivo))
        
        if not os.path.exists(caminho_arquivo):
            return Response(
                {'erro': 'Arquivo não existe no servidor'},
                status = status.HTTP_404_NOT_FOUND
            )
            
        return FileResponse(
            open(caminho_arquivo, 'rb'),
            as_attachment=True,
            content_type=mimetypes.guess_type(caminho_arquivo)[0] or 'application/octet-stream',
            filename=recurso.nome
        )
        
    except Recurso.DoesNotExist:
        return Response(
            {'erro': 'Recurso não encontrado'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Aluno.DoesNotExist:
        return Response(
            {'erro': 'Perfil de aluno não encontrado'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'erro': f'Erro interno: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
                     