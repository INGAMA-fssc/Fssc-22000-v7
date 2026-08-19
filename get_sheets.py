import urllib.request
import re

url = 'https://docs.google.com/spreadsheets/d/17lPUooYA6L2-QUCLXqgF9r0L9N04M5MQZOXOIIQobb0/edit'
html = urllib.request.urlopen(url).read().decode('utf-8')
sheets = set(re.findall(r'"name":"(.*?)"', html))
print("Sheets found:", sheets)
