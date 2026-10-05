import os
import json
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.errors import HttpError

# If modifying the scope, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def authenticate_gmail():
    """Authenticate to Gmail API and return service."""
    creds = None
    # Check if token.json exists to load stored credentials.
    if os.path.exists('token.json'):
        with open('token.json', 'r') as token:
            creds_data = json.load(token)
            creds = Credentials.from_authorized_user_info(info=creds_data, scopes=SCOPES)

    # If there are no valid credentials, let the user log in again.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'client_secret_#####.apps.googleusercontent.com.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials to token.json for the next run.
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    # Build the Gmail service with the valid credentials.
    service = build('gmail', 'v1', credentials=creds)
    return service

def fetch_emails(max_results=5):
    """Fetch a list of emails from the user's inbox."""
    try:
        service = authenticate_gmail()
        results = service.users().messages().list(userId='me', labelIds=['INBOX'], maxResults=max_results).execute()
        messages = results.get('messages', [])

        if not messages:
            print('No new messages.')
            return []

        emails = []
        for message in messages:
            msg = service.users().messages().get(userId='me', id=message['id'], format='full').execute()
            payload = msg['payload']
            headers = payload.get('headers', [])

            email_data = {
                'sender': 'Unknown Sender',
                'subject': 'No Subject',
                'body': 'No Body'
            }

            # Extract sender and subject
            for header in headers:
                if header['name'] == 'From':
                    email_data['sender'] = header['value']
                if header['name'] == 'Subject':
                    email_data['subject'] = header['value']

            # Extract body (simple text)
            parts = payload.get('parts')
            if parts:
                for part in parts:
                    if part['mimeType'] == 'text/plain':
                        data = part['body'].get('data')
                        if data:
                            body = base64.urlsafe_b64decode(data).decode('utf-8')
                            email_data['body'] = body
                            break
            else:
                # Sometimes body is directly in payload
                data = payload['body'].get('data')
                if data:
                    body = base64.urlsafe_b64decode(data).decode('utf-8')
                    email_data['body'] = body

            emails.append(email_data)
        return emails

    except HttpError as error:
        print(f'An error occurred: {error}')
        return []
