import json
import boto3
import os
import time
from datetime import datetime
from decimal import Decimal

TABLE_NAME = os.environ.get("TABLE_NAME")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

def handler(event, context):
    try:
        http_method = event["requestContext"]["http"]["method"]
        path_params = event.get("pathParameters", {})
        base_currency = path_params.get("base", "USD").upper()

        if http_method == "GET":
            # 1. Перевірка кешу
            response = table.get_item(Key={'id': base_currency})
            item = response.get('Item')
            
            now = int(time.time())
            if item and (now - int(item.get('timestamp', 0)) < 600):
                rates = {k: float(v) for k, v in item['rates'].items()}
                return {
                    "statusCode": 200,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "base": base_currency,
                        "rates": rates,
                        "cached": True
                    })
                }

            # 2. Оновлення даних (Варіант 5 - Курси валют)
            mock_rates = {
                "EUR": Decimal("0.92"), 
                "UAH": Decimal("41.5"), 
                "GBP": Decimal("0.78")
            }
            
            table.put_item(Item={
                'id': base_currency,
                'rates': mock_rates,
                'timestamp': now,
                'updated_at': datetime.now().isoformat()
            })

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "base": base_currency,
                    "rates": {"EUR": 0.92, "UAH": 41.5, "GBP": 0.78},
                    "cached": False
                })
            }

    except Exception as e:
        return {"statusCode": 500, "body": json.dumps({"error": str(e)})}
