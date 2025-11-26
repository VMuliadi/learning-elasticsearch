from elasticsearch import Elasticsearch, exceptions
from datetime import datetime
import time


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
                "@timestamp": {"type": "date"}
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
    es = connect_es()
    current_date = datetime.today().strftime("%d-%m-%Y")
    index = "training_{}".format(current_date)
    create_index(es, index)
    insert_doc(es, index, doc_id="1",
               body={
                   "title": "",
                   "tags": "",
                   "timestamp": ""
               }
               )
