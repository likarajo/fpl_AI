from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import fileinput
import variables
import smtplib, ssl
import os
import json
from i18n import t


with open(f'data/gameweeks.json', 'r') as f:
    gameweeks = json.load(f)


def get_cron_date(date):
    '''
    Converts to the given date to cron job format.
    '''

    day = date.day
    month = date.month
    hour = date.hour
    minute = date.minute
    cron = f'{minute} {hour} {day} {month} *'

    return cron


def get_deadline(gameweeks=gameweeks):
    '''
    Get's the next gameweek's deadline and time to notify.
    '''

    now = datetime.utcnow()
    for gameweek in gameweeks:
        next_deadline_date = datetime.strptime(gameweek['deadline_time'], '%Y-%m-%dT%H:%M:%SZ')
        if next_deadline_date > now:
            break

    # parse the deadline date into string for email notification
    next_deadline_date = next_deadline_date + timedelta(hours=5, minutes=30)
    next_deadline_date = next_deadline_date.strftime('%d %b, %Y %H:%M')

    return next_deadline_date


def get_gameweek(gameweeks=gameweeks):
    '''
    Get's the next gameweek's ID.
    '''

    now = datetime.utcnow()
    for gameweek in gameweeks:
        next_deadline_date = datetime.strptime(gameweek['deadline_time'], '%Y-%m-%dT%H:%M:%SZ')
        if next_deadline_date > now:
            break

    return gameweek['id']


def html_response(transfers):
    '''
    Creates a HTML response to be sent through email.
    '''

    style = '''
        <style>
            body {
                font-family: arial, sans-serif;
            }
            table {
                border-collapse: collapse;
                width: 100%;
            }
            .header {
                background: #37003c88;
                color: #ffffff;
            }
            td, th {
                border: 1px solid #dddddd;
                text-align: left;
                padding: 8px;
            }
            tr:nth-child(even) {
                background: #eeeeee;
            }
            .btn {
                font-family: Arial, sans-serif;
                background: #37003c;
                border: none;
                color: #ffffff;
                padding: 8px 16px;
                text-decoration: none;
                display: inline-block;
                cursor: pointer;
                border-radius: 4px;
            }
        </style>
    '''

    html = ''
    for transfer in transfers:
        html += f'''
            <tr>
                <td>{transfer['out']['name'].title()}<small>[£{transfer['out']['cost']}]</small></td>
                <td>{transfer['in']['name'].title()}<small>[£{transfer['in']['cost']}]</small></td>
                <td>{transfer['points']}</td>
                <td>{transfer['g/l']}</td>
            </tr>
        '''
    
    gameweek = get_gameweek()
    response = f'''
        <!DOCTYPE html>
        <html>
        <head>
            {style}
        </head>
        <body>
            <p>{t('email.greeting')}</p>
            <p>{t('email.intro', gameweek=gameweek)}</p>
            <h3>{t('email.potential_transfers')}</h3>
            <table>
                <tr>
                    <th>{t('email.col_out')}</th>
                    <th>{t('email.col_in')}</th>
                    <th>{t('email.col_points')}</th>
                    <th>{t('email.col_gain_loss')}</th>
                </tr>
                {html}
            </table>
            <br>
            <h3>{t('email.important_stats')}</h3>
            <p>{t('email.next_deadline', deadline=get_deadline())}</p>
            <p>{t('email.team_value', budget=variables.BUDGET)}</p>
            <p>{t('email.bank', bank=variables.BANK)}</p>
            <p>{t('email.rank', rank=variables.RANK)}</p>
            <p>{t('email.current_points', points=variables.CURRENT_POINTS)}</p>
            <br>
            <a href="https://fantasy.premierleague.com/entry/{variables.TEAM_ID}/event/{gameweek-1}" class="btn">{t('email.manage_team')}</a>
        </body>
        </html>
    '''

    return response


def send_email(content):
    '''
    Sends an email to the user.
    '''

    sender_email = variables.SENDER_EMAIL
    receiver_email = variables.RECEIVER_EMAIL
    password = variables.PASSWORD

    message = MIMEMultipart('alternative')
    message['Subject'] = t('email.subject', gameweek=get_gameweek())
    message['From'] = sender_email
    message['To'] = receiver_email
    
    # turn these into html MIMEText objects
    part = MIMEText(content, 'html')

    # add HTML part to MIMEMultipart message
    message.attach(part)

    # create secure connection with server and send email
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as server:
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, message.as_string())


if __name__ == '__main__':
    print(get_gameweek())
