import json
import boto3
import os
import time
from datetime import datetime
from decimal import Decimal

TABLE_NAME = os.environ.get("TABLE_NAME")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)
translate = boto3.client('translate')

def handler(event, context):
    try:
        http_method = event["requestContext"]["http"]["method"]
        path_params = event.get("pathParameters", {})
        query_params = event.get("queryStringParameters", {}) or {}
        
        base_currency = path_params.get("base", "USD").upper()
        target_lang = query_params.get("lang", "en")

        if http_method == "GET":
            text_to_translate = f"Current exchange rates for {base_currency}"
            
            ai_response = translate.translate_text(
                Text=text_to_translate,
                SourceLanguageCode="en",
                TargetLanguageCode=target_lang
            )
            message = ai_response.get('TranslatedText')

            response = table.get_item(Key={'id': base_currency})
            item = response.get('Item')
            now = int(time.time())

            if item and (now - int(item.get('timestamp', 0)) < 600):
                return {
                    "statusCode": 200,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "message": message,
                        "base": base_currency,
                        "rates": {k: float(v) for k, v in item['rates'].items()},
                        "cached": True
                    }, ensure_ascii=False)
                }

            mock_rates = {"EUR": Decimal("0.92"), "UAH": Decimal("41.5"), "GBP": Decimal("0.78")}
            table.put_item(Item={'id': base_currency, 'rates': mock_rates, 'timestamp': now})

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "message": message,
                    "base": base_currency,
                    "rates": {"EUR": 0.92, "UAH": 41.5, "GBP": 0.78},
                    "cached": False
                }, ensure_ascii=False)
            }
    except Exception as e:
        return {"statusCode": 500, "body": json.dumps({"error": str(e)})}
