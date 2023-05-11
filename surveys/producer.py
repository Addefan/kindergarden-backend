import json
import pika


connection = pika.BlockingConnection(pika.ConnectionParameters('localhost', heartbeat=600, blocked_connection_timeout=300))
channel = connection.channel()


def publish(body):
    print(body)
    data = {"theme": "Уведомление о регистрации",
            "text": f"{body['username']}, поздравляем с успешной регистрацией на нашем сервисе!",
            "users": [body['email']]}
    channel.basic_publish(exchange='', routing_key='notification', body=json.dumps(data))