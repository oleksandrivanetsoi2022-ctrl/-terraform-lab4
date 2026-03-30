provider "aws" {
  region = "eu-central-1"
}

locals {
  prefix = "ivanets-oleksandr-05"
}

# 1. Створюємо базу даних
module "database" {
  source     = "../../modules/dynamodb"
  table_name = "${local.prefix}-table"
}

# 2. Створюємо Lambda та передаємо їй дані бази
module "backend" {
  source              = "../../modules/lambda"
  function_name       = "${local.prefix}-api-handler"
  source_file         = "../../src/app.py"
  dynamodb_table_arn  = module.database.table_arn
  dynamodb_table_name = module.database.table_name
}

# 3. Створюємо API Gateway та з'єднуємо з Lambda
module "api" {
  source                = "../../modules/api_gateway"
  api_name              = "${local.prefix}-http-api"
  lambda_invoke_arn     = module.backend.invoke_arn
  lambda_function_name  = module.backend.function_name
}

# Виводимо URL нашого API в консоль
output "api_url" {
  value = module.api.api_endpoint
}
