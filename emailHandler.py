import smtplib, ssl
from constants import *


def testEmailLogin(sender_email, password, port, receiver_email) -> bool:
    # Create a secure SSL context
    context = ssl._create_unverified_context()
    try:
        with smtplib.SMTP_SSL("sslout.df.eu", port, context=context) as server:
            server.login(sender_email, password)
        return True
    except:
        return False
 

def sendEmail(sender_email, password, port, receiver_email , message) -> bool:
    # Create a secure SSL context
    context = ssl._create_unverified_context()
    try:
        with smtplib.SMTP_SSL("sslout.df.eu", port, context=context) as server:
            server.login(sender_email, password)
            server.sendmail(sender_email, receiver_email, message)
            print(f'Email: send to {receiver_email} from {sender_email}. Message: {message}')
        return True
    except Exception as e:
        print(f'Email: error while sending: {e} \nsender: {sender_email} \nReceiver: {receiver_email} \nPort: {port} \nPassword: {password}')
        return False
    
if __name__ == "__main__":
    DEFAULT_EMAIL_RECEIVER = 'noahholthaus99@gmail.com'
    mailInformation = (DEFAULT_EMAIL_SENDER, DEFAULT_EMAIL_PASSWORD, DEFAULT_EMAIL_PORT, DEFAULT_EMAIL_RECEIVER)
    sendEmail(*mailInformation, 'test')





