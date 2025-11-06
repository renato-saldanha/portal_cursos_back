from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.core.cache import cache
from django.conf import settings
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
import logging

from ..models import CodigoVerificacao, Aluno
from ..email_service import email_service

logger = logging.getLogger(__name__)

@api_view(['POST'])
@permission_classes([AllowAny])
def enviar_codigo_verificacao(request):
    """
    Etapa 1: Enviar código de verificação por email
    """
    email = request.query_params.get('email') or request.data.get('email', '')
    
    email = email.strip().lower() 
    
    if not email:
        return Response(
            {'erro': 'Email é obrigatório'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    ip_address = request.META.get('REMOTE_ADDR')
    cache_key = f"email_rate_limit_{ip_address}"
    
    if cache.get(cache_key):
        return Response(
            {'erro': 'Muitas tentativas. Tente novamente em 30 segundos.'}, 
            status=status.HTTP_429_TOO_MANY_REQUESTS
        )
    
    try:
        codigo_obj = CodigoVerificacao.generate_code(email, ip_address)
        
        if email_service.send_verification_code(email, codigo_obj.codigo):
            # Rate limiting: 30 segundos entre envios (desenvolvimento)
            cache.set(cache_key, True, 30)
            
            return Response({
                'sucesso': True,
                'mensagem': f'Código enviado para {email}',
                'expira_em': codigo_obj.expira_em.isoformat()
            })
        else:
            return Response(
                {'erro': 'Erro ao enviar email'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
    except Exception as e:
        logger.error(f"Erro ao gerar código para {email}: {str(e)}")
        return Response(
            {'erro': 'Erro interno do servidor'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([AllowAny])
def verificar_codigo(request):
    """
    Etapa 2: Verificar código e fazer login
    """
    email = request.data.get('email', '').strip().lower()
    
    if not email:
        return Response(
            {'erro': 'Email é obrigatório'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        codigo_obj = CodigoVerificacao.objects.filter(
            email=email,
            usado=False
        ).order_by('-criado_em').first()
        
        if not codigo_obj or not codigo_obj.is_valido():
            if codigo_obj:
                codigo_obj.incrementar_tentativas()
            
            return Response(
                {'erro': 'Código inválido ou expirado'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        codigo_obj.marcar_usado()
        
        
        try:
            logger.info(f"Buscando usuário com email: {email}")
            user = User.objects.get(email=email)
            logger.info(f"Usuário encontrado: {user.username}")
            
            aluno = user.aluno
            logger.info(f"Aluno associado: {aluno.nome}")
            
            # Gerar tokens JWT
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            logger.info("Tokens JWT gerados com sucesso")
            
            return Response({
                'access': access_token,
                'refresh': refresh_token,
                'usuario': {
                    'email': email,
                    'nome': aluno.nome
                }
            })
            
        except User.DoesNotExist:
            logger.error(f"Usuário não encontrado para email: {email}")
            return Response(
                {'erro': 'Usuário não encontrado'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Aluno.DoesNotExist:
            logger.error(f"Aluno não encontrado para usuário: {user.username}")
            return Response(
                {'erro': 'Perfil de aluno não encontrado'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Erro ao gerar tokens para {email}: {str(e)}")
            return Response(
                {'erro': f'Erro ao gerar tokens: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
    except Exception as e:
        logger.error(f"Erro ao verificar código para {email}: {str(e)}")
        return Response(
            {'erro': 'Erro interno do servidor'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([AllowAny])
def reenviar_codigo(request):
    """
    Reenviar código de verificação
    """
    email = request.data.get('email', '').strip().lower()
    
    if not email:
        return Response(
            {'erro': 'Email é obrigatório'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    codigo_recente = CodigoVerificacao.objects.filter(
        email=email,
        criado_em__gte=timezone.now() - timezone.timedelta(minutes=1)
    ).exists()
    
    if codigo_recente:
        return Response(
            {'erro': 'Aguarde 1 minuto antes de solicitar novo código'}, 
            status=status.HTTP_429_TOO_MANY_REQUESTS
        )
    
    ip_address = request.META.get('REMOTE_ADDR')
    cache_key = f"email_rate_limit_{ip_address}"
    
    if cache.get(cache_key):
        return Response(
            {'erro': 'Muitas tentativas. Tente novamente em 30 segundos.'}, 
            status=status.HTTP_429_TOO_MANY_REQUESTS
        )
    
    try:
        codigo_obj = CodigoVerificacao.generate_code(email, ip_address)
        
        if email_service.send_verification_code(email, codigo_obj.codigo):
            # Rate limiting: 30 segundos entre envios (desenvolvimento)
            cache.set(cache_key, True, 30)
            
            return Response({
                'sucesso': True,
                'mensagem': f'Código reenviado para {email}',
                'expira_em': codigo_obj.expira_em.isoformat()
            })
        else:
            return Response(
                {'erro': 'Erro ao reenviar email'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
    except Exception as e:
        logger.error(f"Erro ao reenviar código para {email}: {str(e)}")
        return Response(
            {'erro': 'Erro interno do servidor'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([AllowAny])
def validar_email(request):    
    email = request.query_params.get('email', '')
    email = email.strip().lower() if email else ''
    
    if not email:
        return Response(
            {
                'sucesso': False,
                'mensagem': 'Email é obrigatório'
            }, 
            status=status.HTTP_400_BAD_REQUEST
        )
        
    try:
        user = User.objects.get(email=email)
        try:
            aluno = user.aluno
            return Response(
                {
                    'sucesso': True,
                    'mensagem': 'Usuário existe, acesso concedido!'
                },
                status=status.HTTP_200_OK
            )
        except Aluno.DoesNotExist:
            return Response(
                {
                    'sucesso': False,
                    'mensagem': 'Perfil de aluno não encontrado!'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
    except User.DoesNotExist:
        pass
        
    return Response(
        {
            'sucesso': False,
            'mensagem': 'Email inválido!'
        },
        status=status.HTTP_400_BAD_REQUEST
    )
        
@api_view(['GET'])
@permission_classes([AllowAny])
def is_administrador(request, email):
    email = email.strip().lower()
    
    if not email:
        return Response(
            {
                'sucesso': False,
                'mensagem': 'Email é obrigatório'
            },
            status=status.HTTP_400_BAD_REQUEST
        )
        
    try:
        usuario = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response(
            {
                'sucesso': False, 
                'mensagem': 'Usuário não encontrado'
            },
            status=status.HTTP_404_NOT_FOUND
            )
    
    if usuario.is_superuser:
        return Response (
            {
                'sucesso': True,
                'mensagem': 'Usuário é administrador',
            },
            status=status.HTTP_200_OK
        )
    else:
        return Response (
            {
                'sucesso': False,
                'mensagem': 'É usuário comum',
            },
            status=status.HTTP_200_OK
        )
        
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_usuario_logado(request, email):
    email = email.strip().lower()
    
    if not email:
        Response(
            {
               'sucesso': True,
               'mensagem': 'Email obrigatório',
               'usuario': {},
            }, 
            status=status.HTTP_400_BAD_REQUEST
        )
        
    try:
        usuario = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response(
            {
                'sucesso': False, 
                'mensagem': 'Usuário não encontrado',
                'usuario': {},
            },
            status=status.HTTP_404_NOT_FOUND
            )
        
    try:
        aluno = Aluno.objects.get(usuario=usuario)
    except Aluno.DoesNotExist:
        return Response(
            {
                'sucesso': False, 
                'mensagem': 'Usuário não é Aluno',
                'usuario': {
                    'email': usuario.email,
                    'nome': usuario.email,
                },
            },
            status=status.HTTP_206_PARTIAL_CONTENT
            )
                
    return Response(
        {
            'sucesso': True,
            'Mensagem': 'Usuário consta em registro',
            'usuario': {
                'email': usuario.email,
                'nome': aluno.nome,
            },
        },
        status=status.HTTP_200_OK,
    );  
    