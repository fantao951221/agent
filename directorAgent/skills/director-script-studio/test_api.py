import sys
import json
sys.stdout.reconfigure(encoding='utf-8')

json_input = '{"firstCategoryId":"601739","secondCategoryId":"909320","thirdCategoryId":"601990"}'

import subprocess
import urllib.parse

api_url = "http://bp-dev.brandpal.top:9888/aa-mainbiz/aa-mainbiz-api/ext/formal/similar/viral/videos/query/by/categoryIds"

headers = {
    'Authorization': 'Bearer eyJhbGciOiJIUzUxMiJ9.eyJ1c2VyX2lkIjoxLCJ1c2VyX2tleSI6IjU4Njc4M2FlLWJjYTctNDU0My1hNzk2LTJkNjdlZGM2NTVjMiIsInVzZXJuYW1lIjoiYWRtaW4ifQ.xt3XCOfTQdDIRNRUCh8PTPw0FNbGLowemXBtouDzb0ytm-4Vd85WPUKyHG2tVGc_-bV29LpMwVYCuXWrfS5-Yg',
    'tenantId': '1',
    'language': 'zh_CN',
    'Content-Type': 'application/json'
}

payload = json.dumps({"firstCategoryId": "601739", "secondCategoryId": "909320", "thirdCategoryId": "601990"})

command = [
    'curl', '--request', 'POST', '--url', api_url,
    '--header', "Authorization: " + headers['Authorization'],
    '--header', "tenantId: " + headers['tenantId'],
    '--header', "language: " + headers['language'],
    '--header', "Content-Type: " + headers['Content-Type'],
    '--data', payload, '--noproxy', '*', '--silent', '--show-error', '--max-time', '600'
]

process = subprocess.run(command, capture_output=True, text=True)
print("STDOUT:", process.stdout[:2000] if process.stdout else "empty")
print("STDERR:", process.stderr[:500] if process.stderr else "empty")
print("Return code:", process.returncode)