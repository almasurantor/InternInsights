import unittest
from unittest.mock import Mock, patch
import json
from gmail_service import GmailNotificationService

class TestGmailNotificationService(unittest.TestCase):
    
    def setUp(self):
        self.gmail_service = GmailNotificationService()
        self.test_internships = [
            {'company': 'Google', 'position': 'Software Engineer Intern', 'link': 'https://google.com/jobs/123'}
        ]
    
    def test_init(self):
        self.assertEqual(self.gmail_service.recipient_email, "stclairevin@gmail.com")
        self.assertIsNone(self.gmail_service.service)
    
    def test_create_email_message(self):
        message = self.gmail_service.create_email_message("Test Subject", "Test body")
        self.assertIn('raw', message)
        self.assertIsInstance(message['raw'], str)
    
    @patch.object(GmailNotificationService, 'authenticate')
    def test_send_internship_notification_success(self, mock_authenticate):
        mock_service = Mock()
        mock_authenticate.return_value = mock_service
        self.gmail_service.service = mock_service
        mock_service.users().messages().send().execute.return_value = {'id': 'message123'}
        
        result = self.gmail_service.send_internship_notification(self.test_internships)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['message_id'], 'message123')

class TestFlaskRoutes(unittest.TestCase):
    
    def setUp(self):
        import master
        self.app = master.app.test_client()
        self.app.testing = True
    
    @patch('master.get_all_internships')
    @patch('master.gmail_service.send_internship_notification')
    def test_send_notification_route_success(self, mock_send_notification, mock_get_internships):
        mock_get_internships.return_value = [(1, 'Google', 'Software Engineer Intern', 'https://google.com/jobs/123')]
        mock_send_notification.return_value = {'success': True, 'message_id': 'msg123', 'message': 'Sent'}
        
        response = self.app.post('/send-notification')
        data = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(data['success'])
        self.assertEqual(data['internships_sent'], 1)
    
    @patch('master.gmail_service.send_test_notification')
    def test_send_test_notification_route(self, mock_send_test):
        mock_send_test.return_value = {'success': True, 'message_id': 'test123', 'message': 'Test sent'}
        
        response = self.app.post('/send-test-notification')
        data = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(data['success'])

if __name__ == '__main__':
    unittest.main()
