
with open('render.yaml', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('pip install -r requirements.txt', 'pip install -r backend/requirements.txt')

with open('render.yaml', 'w', encoding='utf-8') as f:
    f.write(content)
