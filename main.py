from elasticsearch import Elasticsearch, exceptions
from datetime import datetime
import random
import string
import time
from faker import Faker


def connect_es():
    es = Elasticsearch(
        hosts=["http://localhost:9200"],
        # basic_auth=("elastic", "your_password_here"),
        request_timeout=30,
    )

    try:
        if es.ping():
            print("Connected to Elasticsearch")
        else:
            print("Failed to connect")
            exit(1)
    except Exception as e:
        print("Error pinging Elasticsearch:", e)
        exit(1)

    return es


def create_index(es, index_name):
    mapping = {
        "mappings": {
            "properties": {
                "billing_type": {"type": "text"},
                "datetime_expired": {"type": "date", "format": "yyyy-MM-dd HH:mm:ss"},
                "datetime_payment": {"type": "date", "format": "yyyy-MM-dd HH:mm:ss"},
                "description": {"type": "text"},
                "id_user": {"type": "keyword"},
                "id_va": {"type": "keyword"},
                "mitra": {"type": "keyword"},
                "name": {"type": "text"},
                "no_rrn": {"type": "text"},
                "payment_amount": {"type": "long"},
                "phone": {"type": "text"},
                "status_core": {"type": "integer"},
                "tagihan": {"type": "long"},
                "va": {"type": "keyword"},
                "va_status": {"type": "integer"},
                "@timestamp": {"type": "date", "format": "yyyy-MM-dd HH:mm:ss"}
            }
        }
    }

    try:
        if not es.indices.exists(index=index_name):
            es.indices.create(index=index_name, body=mapping)
            print(f"Index '{index_name}' created.")
        else:
            print(f"Index '{index_name}' already exists.")
    except exceptions.ElasticsearchException as e:
        print("Index creation error:", e)


def insert_doc(es, index_name, doc_id, body):
    try:
        result = es.index(index=index_name, id=doc_id, document=body)
        print("Inserted:", result)
    except exceptions.ElasticsearchException as e:
        print("Insert error:", e)


if __name__ == "__main__":
    fake = Faker()
    es = connect_es()
    chars = string.ascii_letters + string.digits
    current_date = datetime.today().strftime("%d-%m-%Y")

    # create elasticsearch index
    index = "training_{}".format(current_date)
    create_index(es, index)

    for i in range(1000):
        payment_amount = fake.random_number(digits=5, fix_len=False)
        insert_doc(es, index, doc_id="{}".format(i),
                   body={
                       "billing_type": "c" if random.randint(0, 1) == 0 else "o",
                       "datetime_expired": fake.date_time_between(start_date='-3h', end_date='now').strftime(
                           "%Y-%m-%d %H:%M:%S"),
                       "datetime_payment": fake.date_time_between(start_date='-4h', end_date='now').strftime(
                           "%Y-%m-%d %H:%M:%S"),
                       "description": "testing",
                       "id_user": "{}".format(random.randint(100, 1000)),
                       "id_va": "{}".format(fake.random_number(digits=6, fix_len=False)),
                       "mitra": fake.name(),
                       "name": fake.name(),
                       "no_rrn": "".join(random.choice(chars) for _ in range(10)),
                       "payment_amount": payment_amount,
                       "phone": fake.phone_number(),
                       "status_core": "{}".format(random.randint(0, 100)),
                       "tagihan": payment_amount,
                       "va": "".join(random.choice(chars) for _ in range(8)),
                       "va_status": random.randint(0, 1),
                       "@timestamp": datetime.today().strftime("%Y-%m-%d %H:%M:%S")
                   }
                   )
