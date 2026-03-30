resource "aws_iam_role_policy" "ai_translate_access" {
  name = "ai_translate_access_policy"
  role = aws_iam_role.lambda_exec.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = ["translate:TranslateText"]
      Resource = "*"
    }]
  })
}
