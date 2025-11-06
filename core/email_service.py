# Novo arquivo: email_service.py

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
import logging

logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        self.smtp_server = getattr(settings, 'EMAIL_HOST', 'smtp.gmail.com')
        self.smtp_port = getattr(settings, 'EMAIL_PORT', 587)
        self.email_user = getattr(settings, 'EMAIL_HOST_USER', '')
        self.email_password = getattr(settings, 'EMAIL_HOST_PASSWORD', '')
        self.email_backend = getattr(settings, 'EMAIL_BACKEND', '')
        self.use_django_mail = True  # Sempre usar Django mail
    
    def send_verification_code(self, email, codigo):
        try:
            # Template HTML do email
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>Código de Verificação</title>
                <style>
                    body {{ font-family: Arial, sans-serif; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: #F24D0D; color: white; padding: 20px; text-align: center; }}
                    .content {{ padding: 30px; background: #f9f9f9; }}
                    .code {{ font-size: 32px; font-weight: bold; color: #F24D0D; text-align: center; margin: 20px 0; }}
                    .footer {{ text-align: center; color: #666; font-size: 12px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Código de Verificação</h1>
                    </div>
                    <div class="content">
                        <p>Olá!</p>
                        <p>Você solicitou acesso ao sistema. Use o código abaixo para continuar:</p>
                        <div class="code">{codigo}</div>
                        <p><strong>Este código expira em 10 minutos.</strong></p>
                        <p>Se você não solicitou este código, ignore este email.</p>
                    </div>
                    <div class="footer">
                        <p>© 2025 Sec Course</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Versão texto simples
            text_content = f"""
            Código de Verificação - Sec Course
            
            Olá!
            
            Você solicitou acesso ao sistema. Use o código abaixo para continuar:
            
            CÓDIGO: {codigo}
            
            Este código expira em 10 minutos.
            
            Se você não solicitou este código, ignore este email.
            
            © 2025 Sec Course
            """
            
            # Usar Django mail (funciona com qualquer backend)
            from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'webmaster@localhost')
            
            send_mail(
                subject="Codigo de Verificacao - Sec Course",
                message=text_content,
                from_email=from_email,
                recipient_list=[email],
                html_message=html_content,
                fail_silently=False,
            )
            
            logger.info(f"Código de verificação enviado para {email}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao enviar email para {email}: {str(e)}")
            return False

email_service = EmailService()