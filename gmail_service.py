import os
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import json

SCOPES = ['https://www.googleapis.com/auth/gmail.send']

class GmailNotificationService:
    def __init__(self):
        self.service = None
        self.recipient_email = "stclairevin@gmail.com"
        
    def authenticate(self):
        creds = None
        
        try:
            if os.path.exists('token.json'):
                creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        except Exception as e:
            print(f"Error reading token.json: {e}")
            if os.path.exists('token.json'):
                os.remove('token.json')
            
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)
                
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
                
        self.service = build('gmail', 'v1', credentials=creds)
        return self.service
    
    def create_email_message(self, subject, body_text, body_html=None):
        message = MIMEMultipart('alternative')
        message['to'] = self.recipient_email
        message['subject'] = subject
        
        text_part = MIMEText(body_text, 'plain')
        message.attach(text_part)
        
        if body_html:
            html_part = MIMEText(body_html, 'html')
            message.attach(html_part)
            
        return {'raw': base64.urlsafe_b64encode(message.as_bytes()).decode()}
    
    def send_internship_notification(self, internships):
        try:
            if not self.service:
                self.authenticate()
            
            total = len(internships)
            subject = f"New Internship Opportunities - {total} Listings Found"
            
            body_text = f"Hello!\n\nWe found {total} new internship opportunities for you. Here are the top 3:\n\n"
            for i, internship in enumerate(internships[:3], 1):
                body_text += f"{i}. {internship.get('company', 'Unknown Company')}\n"
                body_text += f"   Position: {internship.get('position', 'Unknown Position')}\n"
                body_text += f"   Link: {internship.get('link', 'No link available')}\n\n"
            if total > 3:
                body_text += f"...and {total - 3} more.\n\n"
            body_text += "Best of luck with your applications!\n\nRegards,\nInternship Scraper Bot"
            
            body_html = f"""
            <html>
              <body>
                <h2>New Internship Opportunities</h2>
                <p>Hello!</p>
                <p>We found <strong>{total}</strong> new internship opportunities for you. Here are the top 3:</p>
                <ul>
            """
            for internship in internships[:3]:
                company = internship.get('company', 'Unknown Company')
                position = internship.get('position', 'Unknown Position')
                link = internship.get('link', '#')
                body_html += f"""
                    <li>
                        <strong>{company}</strong><br>
                        Position: {position}<br>
                        <a href=\"{link}\" target=\"_blank\">View Application</a>
                    </li><br>
                """
            if total > 3:
                body_html += f"<li>...and {total - 3} more.</li>"
            body_html += """
                </ul>
                <p>Best of luck with your applications!</p>
                <p>Regards,<br>Internship Scraper Bot</p>
              </body>
            </html>
            """
            message = self.create_email_message(subject, body_text, body_html)
            result = self.service.users().messages().send(
                userId='me', 
                body=message
            ).execute()
            return {
                'success': True,
                'message_id': result['id'],
                'message': f'Notification sent successfully to {self.recipient_email}'
            }
        except HttpError as error:
            return {
                'success': False,
                'error': f'Gmail API error: {error}'
            }
        except Exception as error:
            return {
                'success': False,
                'error': f'Unexpected error: {error}'
            }
    
    def send_test_notification(self):
        test_internships = [
            {
                'company': 'Test Company A',
                'position': 'Software Engineering Intern',
                'link': 'https://example.com/job1'
            },
            {
                'company': 'Test Company B', 
                'position': 'Data Science Intern',
                'link': 'https://example.com/job2'
            }
        ]
        
        return self.send_internship_notification(test_internships)
