variable "table_name" {
  description = "The unique name of the DynamoDB table"
  type        = string
}

resource "aws_dynamodb_table" "main" {
  name         = var.table_name
  billing_mode = "PAY_PER_REQUEST" # 
  hash_key     = "id" # [cite: 305, 309]

  attribute {
    name = "id" # [cite: 307]
    type = "S"  # String [cite: 308]
  }

  tags = {
    Name        = var.table_name
    Environment = "dev"
  }
}

output "table_name" {
  value = aws_dynamodb_table.main.name # [cite: 311]
}

output "table_arn" {
  value = aws_dynamodb_table.main.arn # [cite: 314]
}
