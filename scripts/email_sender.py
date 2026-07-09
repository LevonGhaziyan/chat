import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

sender_email = "no.reply.chat.server@gmail.com"
password = ""  # Use an App Password, not your login password
receiver_email = "gaziyanlevon800@gmail.com"

message = MIMEMultipart()
message["From"] = sender_email
message["To"] = receiver_email
message["Subject"] = "Automated Email from Python"

body = "This is a test email sent using Python's smtplib library."
message.attach(MIMEText(body, "plain"))

try:
    # Connect to the server
    # For Gmail, use smtp.gmail.com and port 587
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()  # Upgrade the connection to secure

    # Login and send
    server.login(sender_email, password)
    server.sendmail(sender_email, receiver_email, message.as_string())
    print("Email sent successfully!")

except Exception as e:
    print(f"Error: {e}")

finally:
    server.quit()