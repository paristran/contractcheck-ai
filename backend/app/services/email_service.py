"""
Email service using Resend
"""
from typing import Optional, Dict, Any
import resend
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

resend.api_key = settings.RESEND_API_KEY


class EmailService:
    """Service for sending emails via Resend"""
    
    def __init__(self):
        self.from_email = "ContractCheck AI <noreply@contractcheck.ai>"
    
    async def send_analysis_ready_email(
        self,
        to_email: str,
        contract_id: str,
    ) -> Dict[str, Any]:
        """
        Send simple notification when analysis is complete.
        Email text: "Your contract analysis is ready."
        """
        try:
            report_url = f"{settings.FRONTEND_URL}/report/{contract_id}"
            
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: 'Inter', Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ text-align: center; margin-bottom: 30px; }}
                    .logo {{ font-size: 24px; font-weight: bold; color: #3b82f6; }}
                    .content {{ background: #f9fafb; border-radius: 12px; padding: 30px; text-align: center; }}
                    .message {{ font-size: 24px; font-weight: 600; color: #1f2937; margin: 20px 0; }}
                    .button {{ display: inline-block; background: #3b82f6; color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; margin-top: 20px; font-weight: 500; }}
                    .footer {{ text-align: center; margin-top: 30px; color: #9ca3af; font-size: 12px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="logo">ContractCheck AI</div>
                    </div>
                    <div class="content">
                        <p class="message">Your contract analysis is ready.</p>
                        <a href="{report_url}" class="button">View Report</a>
                    </div>
                    <div class="footer">
                        <p>© 2026 ContractCheck AI. All rights reserved.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            response = resend.Emails.send(
                from_email=self.from_email,
                to=to_email,
                subject="Your contract analysis is ready.",
                html=html,
            )
            
            logger.info(
                "analysis_ready_email_sent",
                to=to_email,
                email_id=response.get("id"),
            )
            
            return response
            
        except Exception as e:
            logger.error("analysis_ready_email_failed", error=str(e), to=to_email)
            raise
    
    async def send_analysis_complete_email(
        self,
        to_email: str,
        report_url: str,
        property_address: str,
        risk_score: int,
    ) -> Dict[str, Any]:
        """
        Send email notification when analysis is complete
        """
        try:
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: 'Inter', Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ text-align: center; margin-bottom: 30px; }}
                    .logo {{ font-size: 24px; font-weight: bold; color: #3b82f6; }}
                    .content {{ background: #f9fafb; border-radius: 12px; padding: 30px; }}
                    .score {{ font-size: 48px; font-weight: bold; color: {'#22c55e' if risk_score <= 30 else '#f59e0b' if risk_score <= 60 else '#ef4444'}; }}
                    .button {{ display: inline-block; background: #3b82f6; color: white; padding: 12px 24px; border-radius: 8px; text-decoration: none; margin-top: 20px; }}
                    .footer {{ text-align: center; margin-top: 30px; color: #9ca3af; font-size: 12px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="logo">ContractCheck AI</div>
                    </div>
                    <div class="content">
                        <h1>Your Contract Analysis is Ready!</h1>
                        <p>We've completed the analysis of your property contract.</p>
                        
                        <p><strong>Property:</strong> {property_address}</p>
                        <p><strong>Risk Score:</strong> <span class="score">{risk_score}</span>/100</p>
                        
                        <p>View your complete report with detailed risk analysis and recommendations.</p>
                        
                        <a href="{report_url}" class="button">View Report</a>
                    </div>
                    <div class="footer">
                        <p>© 2026 ContractCheck AI. All rights reserved.</p>
                        <p>This email was sent to {to_email}</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            response = resend.Emails.send(
                from_email=self.from_email,
                to=to_email,
                subject=f"Your Contract Analysis is Ready - Risk Score: {risk_score}",
                html=html,
            )
            
            logger.info(
                "analysis_email_sent",
                to=to_email,
                email_id=response["id"],
            )
            
            return response
            
        except Exception as e:
            logger.error("email_send_failed", error=str(e), to=to_email)
            raise
    
    async def send_welcome_email(
        self,
        to_email: str,
        user_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Send welcome email to new users
        """
        try:
            name = user_name or "there"
            
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: 'Inter', Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ text-align: center; margin-bottom: 30px; }}
                    .logo {{ font-size: 24px; font-weight: bold; color: #3b82f6; }}
                    .content {{ background: #f9fafb; border-radius: 12px; padding: 30px; }}
                    .button {{ display: inline-block; background: #3b82f6; color: white; padding: 12px 24px; border-radius: 8px; text-decoration: none; margin-top: 20px; }}
                    .footer {{ text-align: center; margin-top: 30px; color: #9ca3af; font-size: 12px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="logo">ContractCheck AI</div>
                    </div>
                    <div class="content">
                        <h1>Welcome to ContractCheck AI!</h1>
                        <p>Hi {name},</p>
                        <p>Thanks for signing up! You're now ready to analyze property contracts with AI-powered insights.</p>
                        
                        <h3>What you can do:</h3>
                        <ul>
                            <li>Upload your Contract of Sale</li>
                            <li>Get instant risk analysis</li>
                            <li>Review detailed recommendations</li>
                            <li>Share reports with family or advisors</li>
                        </ul>
                        
                        <a href="https://contractcheck.ai/upload" class="button">Upload Your First Contract</a>
                    </div>
                    <div class="footer">
                        <p>© 2026 ContractCheck AI. All rights reserved.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            response = resend.Emails.send(
                from_email=self.from_email,
                to=to_email,
                subject="Welcome to ContractCheck AI!",
                html=html,
            )
            
            logger.info("welcome_email_sent", to=to_email)
            return response
            
        except Exception as e:
            logger.error("welcome_email_failed", error=str(e))
            # Don't raise - welcome email failure shouldn't block signup
            return {}


# Singleton instance
email_service = EmailService()
