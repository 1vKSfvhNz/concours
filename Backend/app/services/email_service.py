"""
Service d'envoi d'emails SMTP asynchrone
Utilise asyncio.to_thread pour déléguer les opérations SMTP synchrones
"""

import asyncio
import smtplib
import ssl
import re
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
import mimetypes

from core.config import settings
from core.logger import get_logger

logger = get_logger(__name__)

# Configuration Jinja2 pour les templates
TEMPLATES_DIR = Path("templates")
TEMPLATES_DIR.mkdir(exist_ok=True)

env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "xml"])
)


class EmailService:
    """Service d'envoi d'emails SMTP – version asynchrone"""

    def __init__(self):
        self.smtp_server = settings.SMTP_SERVER
        self.smtp_port = settings.SMTP_PORT
        self.smtp_username = settings.SMTP_USERNAME
        self.smtp_password = settings.SMTP_PASSWORD
        self.email_from = settings.EMAIL_FROM
        self.email_from_name = settings.EMAIL_FROM_NAME
        self.use_tls = getattr(settings, 'SMTP_USE_TLS', True)

        self._check_config()
        logger.info(f"Service email SMTP initialisé (From: {self.email_from})")

    # ------------------------------------------------------------------
    # Méthodes synchrones internes (inchangées)
    # ------------------------------------------------------------------
    def _check_config(self) -> None:
        required_config = ['SMTP_SERVER', 'SMTP_PORT', 'EMAIL_FROM']
        for config in required_config:
            if not getattr(settings, config, None):
                logger.warning(f"{config} non configuré, les emails ne seront pas envoyés")
        if self.smtp_username and not self.smtp_password:
            logger.warning("SMTP_USERNAME configuré mais SMTP_PASSWORD manquant")

    def _normalize_recipients(self, recipients: Union[str, List[str]]) -> List[str]:
        if isinstance(recipients, str):
            return [email.strip() for email in re.split(r'[,;]', recipients) if email.strip()]
        return recipients

    def create_email_message(
        self,
        to_email: Union[str, List[str]],
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None,
        cc: Optional[Union[str, List[str]]] = None,
        bcc: Optional[Union[str, List[str]]] = None,
        reply_to: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> MIMEMultipart:
        to_email_list = self._normalize_recipients(to_email)
        if not to_email_list:
            raise ValueError("Au moins un destinataire est requis")

        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"{self.email_from_name} <{self.email_from}>" if self.email_from_name else self.email_from
        msg['To'] = ', '.join(to_email_list)

        if cc:
            cc_list = self._normalize_recipients(cc)
            msg['Cc'] = ', '.join(cc_list)
            to_email_list.extend(cc_list)
        if bcc:
            bcc_list = self._normalize_recipients(bcc)
            to_email_list.extend(bcc_list)
        if reply_to:
            msg['Reply-To'] = reply_to
        if headers:
            for key, value in headers.items():
                msg[key] = value

        if text_content:
            msg.attach(MIMEText(text_content, 'plain', 'utf-8'))
        else:
            text_content = self._html_to_text(html_content)
            msg.attach(MIMEText(text_content, 'plain', 'utf-8'))

        msg.attach(MIMEText(html_content, 'html', 'utf-8'))

        if attachments:
            for attachment in attachments:
                self._attach_file(msg, attachment)

        return msg

    def _html_to_text(self, html_content: str) -> str:
        html_content = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL)
        html_content = re.sub(r'<style[^>]*>.*?</style>', '', html_content, flags=re.DOTALL)
        html_content = re.sub(r'</p>', '\n\n', html_content)
        html_content = re.sub(r'<br\s*/?>', '\n', html_content, flags=re.IGNORECASE)
        html_content = re.sub(r'</h[1-6]>', '\n\n', html_content)
        html_content = re.sub(r'<[^>]+>', '', html_content)
        import html
        html_content = html.unescape(html_content)
        html_content = re.sub(r'\s+', ' ', html_content)
        html_content = re.sub(r'\n\s*\n\s*\n+', '\n\n', html_content)
        return html_content.strip()

    def _attach_file(self, msg: MIMEMultipart, attachment: Dict[str, Any]) -> None:
        file_path = attachment.get('file_path')
        file_content = attachment.get('file_content')
        file_name = attachment.get('file_name', 'attachment')
        content_type = attachment.get('content_type')

        if file_path and Path(file_path).exists():
            if not file_name:
                file_name = Path(file_path).name
            if not content_type:
                content_type, _ = mimetypes.guess_type(file_path)
            with open(file_path, 'rb') as f:
                file_content = f.read()
        elif not file_content:
            logger.warning(f"Fichier introuvable ou contenu manquant pour: {file_name}")
            return

        if not content_type:
            content_type = 'application/octet-stream'

        part = MIMEApplication(file_content, Name=file_name)
        part['Content-Disposition'] = f'attachment; filename="{file_name}"'
        part['Content-Type'] = f'{content_type}; name="{file_name}"'
        part.add_header('Content-Description', file_name)
        msg.attach(part)

    def _connect_smtp_server(self) -> smtplib.SMTP:
        context = ssl.create_default_context()
        if self.smtp_port == 465:
            logger.debug(f"Connexion SMTP SSL à {self.smtp_server}:{self.smtp_port}")
            server = smtplib.SMTP_SSL(self.smtp_server, self.smtp_port, context=context)
        else:
            logger.debug(f"Connexion SMTP à {self.smtp_server}:{self.smtp_port}")
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            if self.use_tls:
                server.starttls(context=context)
                logger.debug("STARTTLS activé")
        return server

    def _send_email_smtp_sync(
        self,
        to_email: Union[str, List[str]],
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None,
        cc: Optional[Union[str, List[str]]] = None,
        bcc: Optional[Union[str, List[str]]] = None,
        reply_to: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        if not self.smtp_server:
            error_msg = "SMTP non configuré, impossible d'envoyer l'email"
            logger.error(error_msg)
            return {"success": False, "message": error_msg, "error": "SMTP_SERVER non configuré"}

        try:
            msg = self.create_email_message(
                to_email=to_email,
                subject=subject,
                html_content=html_content,
                text_content=text_content,
                attachments=attachments,
                cc=cc,
                bcc=bcc,
                reply_to=reply_to,
                headers=headers
            )

            recipients = []
            if msg['To']:
                recipients.extend(self._normalize_recipients(msg['To']))
            if cc:
                recipients.extend(self._normalize_recipients(cc))
            if bcc:
                recipients.extend(self._normalize_recipients(bcc))
            recipients = list(set(recipients))

            logger.info(f"Envoi d'email à {len(recipients)} destinataire(s)...")
            server = self._connect_smtp_server()
            if self.smtp_username and self.smtp_password:
                server.login(self.smtp_username, self.smtp_password)
            server.send_message(msg, from_addr=self.email_from, to_addrs=recipients)
            server.quit()

            logger.info(f"Email envoyé avec succès: {subject}")
            return {
                "success": True,
                "message": f"Email envoyé à {len(recipients)} destinataire(s)",
                "recipients": recipients,
                "subject": subject,
                "attachments_count": len(attachments) if attachments else 0
            }
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi d'email: {str(e)}")
            return {"success": False, "message": "Erreur d'envoi", "error": str(e)}

    def _send_template_sync(
        self,
        to_email: Union[str, List[str]],
        template_name: str,
        context: Dict[str, Any],
        subject: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None,
        cc: Optional[Union[str, List[str]]] = None,
        bcc: Optional[Union[str, List[str]]] = None,
        reply_to: Optional[str] = None,
        text_template_name: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        try:
            template_path = TEMPLATES_DIR / template_name
            if not template_path.exists():
                logger.error(f"Template HTML introuvable: {template_path}")
                return {"success": False, "message": f"Template {template_name} introuvable"}

            template = env.get_template(template_name)
            html_content = template.render(**context)

            text_content = None
            if text_template_name:
                text_template_path = TEMPLATES_DIR / text_template_name
                if text_template_path.exists():
                    text_template = env.get_template(text_template_name)
                    text_content = text_template.render(**context)
                else:
                    logger.warning(f"Template texte introuvable: {text_template_name}")

            if subject is None:
                match = re.search(r'<!--\s*SUBJECT:\s*(.*?)\s*-->', html_content)
                if match:
                    subject = match.group(1).strip()
                    for key, value in context.items():
                        subject = subject.replace(f"{{{key}}}", str(value))
                else:
                    subject = f"Message de {self.email_from_name}"

            return self._send_email_smtp_sync(
                to_email=to_email,
                subject=subject,
                html_content=html_content,
                text_content=text_content,
                attachments=attachments,
                cc=cc,
                bcc=bcc,
                reply_to=reply_to,
                headers=headers
            )
        except Exception as e:
            logger.error(f"Erreur template {template_name}: {str(e)}")
            return {"success": False, "message": f"Erreur template {template_name}", "error": str(e)}

    # ------------------------------------------------------------------
    # Méthodes asynchrones publiques
    # ------------------------------------------------------------------
    async def send_email_smtp(
        self,
        to_email: Union[str, List[str]],
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None,
        cc: Optional[Union[str, List[str]]] = None,
        bcc: Optional[Union[str, List[str]]] = None,
        reply_to: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Version asynchrone de send_email_smtp (exécute le SMTP synchrone dans un thread)"""
        return await asyncio.to_thread(
            self._send_email_smtp_sync,
            to_email, subject, html_content, text_content,
            attachments, cc, bcc, reply_to, headers
        )

    async def send_template(
        self,
        to_email: Union[str, List[str]],
        template_name: str,
        context: Dict[str, Any],
        subject: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None,
        cc: Optional[Union[str, List[str]]] = None,
        bcc: Optional[Union[str, List[str]]] = None,
        reply_to: Optional[str] = None,
        text_template_name: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Version asynchrone de send_template"""
        return await asyncio.to_thread(
            self._send_template_sync,
            to_email, template_name, context, subject,
            attachments, cc, bcc, reply_to, text_template_name, headers
        )

    async def send_welcome_email(
        self,
        to_email: str,
        username: str,
        activation_link: Optional[str] = None
    ) -> Dict[str, Any]:
        context = {
            "username": username,
            "activation_link": activation_link,
            "site_name": getattr(settings, "SITE_NAME", "Notre Plateforme"),
            "support_email": getattr(settings, "SUPPORT_EMAIL", self.email_from)
        }
        return await self.send_template(
            to_email=to_email,
            template_name="welcome.html",
            context=context,
            subject=f"Bienvenue sur {context['site_name']}, {username}!"
        )

    async def send_password_reset(
        self,
        to_email: str,
        username: str,
        reset_link: str,
        expiration_hours: int = 24
    ) -> Dict[str, Any]:
        context = {
            "username": username,
            "reset_link": reset_link,
            "expiration_hours": expiration_hours,
            "site_name": getattr(settings, "SITE_NAME", "Notre Plateforme"),
            "support_email": getattr(settings, "SUPPORT_EMAIL", self.email_from)
        }
        return await self.send_template(
            to_email=to_email,
            template_name="password_reset.html",
            context=context,
            subject=f"Réinitialisation de votre mot de passe {context['site_name']}"
        )

    async def test_connection(self) -> Dict[str, Any]:
        """Test asynchrone de la connexion SMTP"""
        def _test():
            try:
                server = self._connect_smtp_server()
                if self.smtp_username and self.smtp_password:
                    server.login(self.smtp_username, self.smtp_password)
                server.quit()
                return {
                    "success": True,
                    "message": "Connexion SMTP réussie",
                    "server": self.smtp_server,
                    "port": self.smtp_port
                }
            except Exception as e:
                return {
                    "success": False,
                    "message": f"Échec de connexion SMTP: {str(e)}",
                    "error": str(e)
                }
        return await asyncio.to_thread(_test)


# Instance globale
email_service = EmailService()