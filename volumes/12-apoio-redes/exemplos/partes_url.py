from urllib.parse import parse_qs, urlsplit

url = "http://localhost:8011/atividades?pavilhao=Sul&hora=14h#lista"
partes = urlsplit(url)
print(partes.scheme, partes.hostname, partes.port)
print(partes.path)
print(partes.query)
print(partes.fragment)
print(parse_qs(partes.query))
