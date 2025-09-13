from flask import Flask, jsonify, render_template, request, flash, redirect, url_for
from scraper import get_scraped_html, parse_internships
from models import create_table, insert_internships, get_all_internships
from file_upload import save_uploaded_files
from ocrspaceapi import extract_resume_text
from geminiapi import get_resume_feedback
from gmail_service import GmailNotificationService


app = Flask(__name__, template_folder='pages')
app.secret_key = 'your-secret-key-here'

gmail_service = GmailNotificationService()


@app.route('/')
def index():
    rows = get_all_internships()
    internships = [{
        'id': row[0],
        'company': row[1],
        'position': row[2],
        'link': row[3]
    } for row in rows]
    return render_template('index.html', internships=internships)

@app.route('/internships')
def internships_page():
    rows = get_all_internships()
    internships = [{
        'id': row[0],
        'company': row[1],
        'position': row[2],
        'link': row[3]
    } for row in rows]
    return render_template('internships.html', internships=internships)

@app.route('/upload')
def form():
    return render_template('upload.html')

@app.route('/scrape')
def scrape():
    url = "https://github.com/SimplifyJobs/Summer2026-Internships"
    html = get_scraped_html(url)
    data = parse_internships(html)
    insert_internships(data)
    return jsonify({'message': f'{len(data)} internships scraped and saved.'})

@app.route('/api/internships')
def internships_api():
    rows = get_all_internships()
    internships = [{
        'id': row[0],
        'company': row[1],
        'position': row[2],
        'link': row[3]
    } for row in rows]
    return jsonify(internships)

@app.route('/upload', methods=['POST'])
def upload():
    resume = request.files.get('resume_file')
    job_link = request.form.get('job_link')
    if not resume or not job_link:
        return jsonify({'error': 'Missing resume or job link'}), 400

    # Fetch job posting text from the provided link
    import requests
    try:
        job_response = requests.get(job_link)
        job_response.raise_for_status()
        job_text = job_response.text
    except Exception as e:
        return jsonify({'error': f'Failed to fetch job posting: {str(e)}'}), 400

    # Instead of OCR I'm going to use Gemini directly to get the feedback
    feedback = get_resume_feedback(job_text, resume)

    return jsonify({
        "message": "File processed successfully",
        "gemini_feedback": feedback
    })

@app.route('/send-notification', methods=['POST'])
def send_notification():
    """Send email notification with current internship listings"""
    try:
        rows = get_all_internships()
        
        if not rows:
            return jsonify({
                'success': False,
                'message': 'No internships found in database. Please scrape internships first.'
            }), 400
        
        internships = [{
            'company': row[1],
            'position': row[2],
            'link': row[3]
        } for row in rows]
        
        # Send notification
        result = gmail_service.send_internship_notification(internships)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'internships_sent': len(internships),
                'message_id': result['message_id']
            })
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to send notification: {str(e)}'
        }), 500

@app.route('/send-test-notification', methods=['POST'])
def send_test_notification():
    """Send a test email notification"""
    try:
        result = gmail_service.send_test_notification()
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'message_id': result['message_id']
            })
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to send test notification: {str(e)}'
        }), 500

@app.route('/scrape-and-notify', methods=['POST'])
def scrape_and_notify():
    """Scrape internships and automatically send notification"""
    try:
        url = "https://github.com/SimplifyJobs/Summer2026-Internships"
        html = get_scraped_html(url)
        data = parse_internships(html)
        insert_internships(data)
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No internships found during scraping.'
            }), 400
        
        internships = [{
            'company': item[0],
            'position': item[1], 
            'link': item[2]
        } for item in data]
        
        # Send notification
        result = gmail_service.send_internship_notification(internships)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': f'Scraped {len(data)} internships and sent notification successfully',
                'internships_scraped': len(data),
                'notification_result': result['message'],
                'message_id': result['message_id']
            })
        else:
            return jsonify({
                'success': True,  
                'scraping_message': f'Scraped {len(data)} internships successfully',
                'internships_scraped': len(data),
                'notification_error': result['error']
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to scrape and notify: {str(e)}'
        }), 500

@app.route('/send-notification-with-email', methods=['POST'])
def send_notification_with_email():
    """Send email notification with current internship listings to a user-supplied email address"""
    try:
        email = request.form.get('email')
        if not email:
            return jsonify({'success': False, 'message': 'No email provided.'}), 400
        rows = get_all_internships()
        if not rows:
            return jsonify({
                'success': False,
                'message': 'No internships found in database. Please scrape internships first.'
            }), 400
        internships = [{
            'company': row[1],
            'position': row[2],
            'link': row[3]
        } for row in rows]
        # Set the recipient email dynamically
        gmail_service.recipient_email = email
        result = gmail_service.send_internship_notification(internships)
        if result['success']:
            return render_template('index.html', internships=internships, notify_message=result['message'])
        else:
            return render_template('index.html', internships=internships, notify_error=result['error'])
    except Exception as e:
        return render_template('index.html', internships=[], notify_error=f'Failed to send notification: {str(e)}')

@app.route('/resume-helper')
def resume_helper():
    link = request.args.get('link')
    return render_template('resume-helper.html', link=link)


if __name__ == '__main__':
    create_table()
    app.run(debug=True, port=8080)
