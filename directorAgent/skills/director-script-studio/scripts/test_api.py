import subprocess, json, sys, os

os.chdir(r"C:\Users\Administrator\.openclaw\workspace\skills\director-script-studio")
sys.stdout.reconfigure(encoding='utf-8')

command = [
    'curl', '--request', 'POST', '--url',
    'http://bp-dev.brandpal.top:9888/aa-mainbiz/aa-mainbiz-api/ext/formal/similar/viral/videos/query/by/categoryIds',
    '--header',
    'Authorization: Bearer eyJhbGciOiJIUzUxMiJ9.eyJ1c2VyX2lkIjoxLCJ1c2VyX2tleSI6IjU4Njc4M2FlLWJjYTctNDU0My1hNzk2LTJkNjdlZGM2NTVjMiIsInVzZXJuYW1lIjoiYWRtaW4ifQ.xt3XCOfTQdDIRNRUCh8PTPw0FNbGLowemXBtouDzb0ytm-4Vd85WPUKyHG2tVGc_-bV29LpMwVYCuXWrfS5-Yg',
    '--header', 'tenantId: 1',
    '--header', 'language: zh_CN',
    '--header', 'Content-Type: application/json',
    '--data', '{"firstCategoryId":"601450","secondCategoryId":"848648","thirdCategoryId":"601534"}',
    '--noproxy', '*', '--silent', '--show-error', '--max-time', '60',
]

result = subprocess.run(command, capture_output=True, timeout=90)
print('RC:', result.returncode)
print('STDOUT:', result.stdout[:3000] if result.stdout else 'empty')
print('STDERR:', result.stderr[:1000] if result.stderr else 'empty')
