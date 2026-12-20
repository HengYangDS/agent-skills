import smtplib, requests

def notify(user, kind, msg):
    if kind == 'email':
        s = smtplib.SMTP('localhost')
        s.sendmail('noreply@example.com', user['email'], msg)
    elif kind == 'slack':
        requests.post(user['slack_webhook'], json={'text': msg})
    elif kind == 'sms':
        requests.post('https://sms.example/send', data={'to': user['phone'], 'text': msg})
