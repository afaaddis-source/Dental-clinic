import os
from google.oauth2.credentials import Credentials
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime

def get_calendar_service():
    """Get Google Calendar service using service account or OAuth credentials"""
    try:
        # Try service account first (simpler for server-to-server)
        service_account_file = os.environ.get('GOOGLE_SERVICE_ACCOUNT_FILE')
        if service_account_file:
            credentials = service_account.Credentials.from_service_account_file(
                service_account_file,
                scopes=['https://www.googleapis.com/auth/calendar']
            )
        else:
            # Fallback to OAuth (would need implementation for token refresh)
            client_id = os.environ.get('GOOGLE_CLIENT_ID')
            client_secret = os.environ.get('GOOGLE_CLIENT_SECRET')
            refresh_token = os.environ.get('GOOGLE_REFRESH_TOKEN')
            
            if not all([client_id, client_secret, refresh_token]):
                return None
                
            credentials = Credentials(
                token=None,
                refresh_token=refresh_token,
                client_id=client_id,
                client_secret=client_secret,
                token_uri='https://oauth2.googleapis.com/token'
            )
        
        service = build('calendar', 'v3', credentials=credentials)
        return service
    except Exception as e:
        print(f"Error setting up Calendar service: {e}")
        return None

def create_calendar_event(summary, start_time, end_time, description=""):
    """Create a Google Calendar event"""
    service = get_calendar_service()
    if not service:
        return None
    
    calendar_id = os.environ.get('GOOGLE_CALENDAR_ID', 'primary')
    
    event = {
        'summary': summary,
        'description': description,
        'start': {
            'dateTime': start_time.isoformat(),
            'timeZone': 'UTC',
        },
        'end': {
            'dateTime': end_time.isoformat(),
            'timeZone': 'UTC',
        },
    }
    
    try:
        event = service.events().insert(calendarId=calendar_id, body=event).execute()
        return event.get('id')
    except HttpError as error:
        print(f'An error occurred creating calendar event: {error}')
        return None

def delete_calendar_event(event_id):
    """Delete a Google Calendar event"""
    service = get_calendar_service()
    if not service or not event_id:
        return False
    
    calendar_id = os.environ.get('GOOGLE_CALENDAR_ID', 'primary')
    
    try:
        service.events().delete(calendarId=calendar_id, eventId=event_id).execute()
        return True
    except HttpError as error:
        print(f'An error occurred deleting calendar event: {error}')
        return False

def update_calendar_event(event_id, summary, start_time, end_time, description=""):
    """Update a Google Calendar event"""
    service = get_calendar_service()
    if not service or not event_id:
        return False
    
    calendar_id = os.environ.get('GOOGLE_CALENDAR_ID', 'primary')
    
    event = {
        'summary': summary,
        'description': description,
        'start': {
            'dateTime': start_time.isoformat(),
            'timeZone': 'UTC',
        },
        'end': {
            'dateTime': end_time.isoformat(),
            'timeZone': 'UTC',
        },
    }
    
    try:
        updated_event = service.events().update(
            calendarId=calendar_id, 
            eventId=event_id, 
            body=event
        ).execute()
        return True
    except HttpError as error:
        print(f'An error occurred updating calendar event: {error}')
        return False
